/*
 * horn.c -- Native TopoSpine Horn-Espresso & Fuzzy-DC extension for Berkeley ABC
 *
 * Uses ABC's existing ABC_THREAD_LOCAL Espresso globals with raw-buffer handoff
 * across pthreads so no Espresso_Alloc block ever crosses thread boundaries.
 */
#include "horn.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#if defined(__unix__) || defined(__APPLE__)
#include <pthread.h>
#define ABC_HORN_HAVE_PTHREAD 1
#else
#define ABC_HORN_HAVE_PTHREAD 0
#endif

ABC_NAMESPACE_IMPL_START

static double horn_now_ms(void)
{
#if defined(CLOCK_MONOTONIC)
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec * 1000.0 + (double)ts.tv_nsec * 1e-6;
#else
    return (double)clock() * 1000.0 / (double)CLOCKS_PER_SEC;
#endif
}

static int horn_cost_better(const cost_t *a, const cost_t *b)
{
    if (a->cubes != b->cubes) return a->cubes < b->cubes;
    if (a->total != b->total) return a->total < b->total;
    return a->in < b->in;
}

/* Theorem H3: check whether flipping binary var `var` from `val` to `1-val`
 * produces an external facet disjoint from OFF-set R. */
espresso_bool Espresso_HornIsFreeFace(pcube p, pcover R, int var, int val)
{
    pcube ext, r, last;
    int bit_old = 2 * var + (val ? 1 : 0);
    int bit_new = 2 * var + (val ? 0 : 1);
    espresso_bool free_ok = TRUE;

    ext = set_save(p);
    set_remove(ext, bit_old);
    set_insert(ext, bit_new);

    foreach_set(R, last, r) {
        if (cdist0(ext, r)) {
            free_ok = FALSE;
            break;
        }
    }
    free_cube(ext);
    return free_ok;
}

espresso_bool Espresso_HornFindFreeFace(pcube p, pcover R, int start_var,
                                        int *out_var, int *out_val)
{
    int nv = cube.num_binary_vars;
    int idx;
    if (nv <= 0) return FALSE;

    for (idx = 0; idx < nv; idx++) {
        int v = (start_var + idx) % nv;
        int inp = GETINPUT(p, v);
        if (inp == ZERO) {
            if (Espresso_HornIsFreeFace(p, R, v, 0)) {
                *out_var = v;
                *out_val = 0;
                return TRUE;
            }
        } else if (inp == ONE) {
            if (Espresso_HornIsFreeFace(p, R, v, 1)) {
                *out_var = v;
                *out_val = 1;
                return TRUE;
            }
        }
    }
    return FALSE;
}

/* Theorem H1: Lambda_f(p) = partial p \ {f} */
pcover Espresso_HornRetractCube(pcube p, int free_var, int free_val)
{
    int nv = cube.num_binary_vars;
    int n_free_dims = 0;
    int v;
    pcover H;

    for (v = 0; v < nv; v++) {
        if (GETINPUT(p, v) == TWO) n_free_dims++;
    }
    H = new_cover(2 * n_free_dims + 2);

    if (free_var >= 0 && free_var < nv && GETINPUT(p, free_var) == TWO) {
        pcube opp = set_save(p);
        set_remove(opp, 2 * free_var + (free_val ? 1 : 0));
        H = sf_addset(H, opp);
        free_cube(opp);
    }

    for (v = 0; v < nv; v++) {
        if (v == free_var) continue;
        if (GETINPUT(p, v) == TWO) {
            pcube c0 = set_save(p);
            pcube c1 = set_save(p);
            set_remove(c0, 2 * v + 1);
            set_remove(c1, 2 * v);
            H = sf_addset(H, c0);
            H = sf_addset(H, c1);
            free_cube(c0);
            free_cube(c1);
        }
    }
    return H;
}

static pcover horn_shuffle_cover(pcover F, unsigned int seed)
{
    int n = F->count;
    int i;
    int *perm;
    pcover out;
    unsigned int st = seed ? seed : 2463534242u;

    if (n <= 1) return sf_save(F);
    perm = (int *)malloc((size_t)n * sizeof(int));
    if (!perm) return sf_save(F);
    for (i = 0; i < n; i++) perm[i] = i;
    for (i = n - 1; i > 0; i--) {
        int j, tmp;
        st ^= st << 13;
        st ^= st >> 17;
        st ^= st << 5;
        j = (int)(st % (unsigned int)(i + 1));
        tmp = perm[i];
        perm[i] = perm[j];
        perm[j] = tmp;
    }
    out = new_cover(n);
    for (i = 0; i < n; i++) {
        out = sf_addset(out, GETSET(F, perm[i]));
    }
    free(perm);
    return out;
}

static int horn_cube_free_dims(pcube p)
{
    int v, d = 0;
    for (v = 0; v < cube.num_binary_vars; v++) {
        if (GETINPUT(p, v) == TWO) d++;
    }
    return d;
}

/* Horn-GASP escape operator for sccc-locked cubes */
pcover Espresso_HornGasp(pcover F, pcover D, pcover R, cost_t *cost,
                         int *pEscapes, int *pLocked)
{
    cost_t best_cost, cand_cost;
    int max_probes = (R->count > 600) ? 4 : ((R->count > 200) ? 8 : 16);
    int max_rounds = 2;
    int allow_full_reopt = (R->count <= 300 && F->count <= 128);
    int round;
    int total_escapes = 0;
    int total_locked = 0;

    cover_cost(F, &best_cost);
    if (F->count <= 1 || cube.num_binary_vars <= 0) {
        if (cost) copy_cost(&best_cost, cost);
        if (pEscapes) *pEscapes += total_escapes;
        if (pLocked) *pLocked += total_locked;
        return F;
    }

    for (round = 0; round < max_rounds; round++) {
        int improved_round = 0;
        pcube *FD = cube2list(F, D);
        int n = F->count;
        int probed = 0;
        int i;
        pcover Gpool = new_cover(32);

        for (i = 0; i < n && probed < max_probes; i++) {
            pcube p = GETSET(F, i);
            pcube red = reduce_cube(FD, p);
            espresso_bool is_locked = setp_equal(red, p);
            free_cube(red);
            if (!is_locked) continue;
            total_locked++;
            probed++;

            {
                int fv = -1, fval = 0;
                int split_v = -1;
                int v;
                pcover H;
                pcover Hexp;
                int has_h3 = Espresso_HornFindFreeFace(p, R, (i + round) % cube.num_binary_vars, &fv, &fval);
                (void)has_h3;

                {
                    int d = horn_cube_free_dims(p);
                    if (d < 2 || d > 8) continue;
                }

                for (v = 0; v < cube.num_binary_vars; v++) {
                    int vv = (v + i + round) % cube.num_binary_vars;
                    if (GETINPUT(p, vv) == TWO) {
                        split_v = vv;
                        break;
                    }
                }
                if (split_v < 0) continue;

                H = Espresso_HornRetractCube(p, split_v, (round & 1));
                if (H->count == 0) {
                    free_cover(H);
                    continue;
                }
                Hexp = expand(H, R, FALSE);
                {
                    pcube q, qlast;
                    foreach_set(Hexp, qlast, q) {
                        if (Gpool->count < 48)
                            Gpool = sf_addset(Gpool, q);
                    }
                }

                /* Move A: replace locked cube p with Hexp + irredundant + reduce/expand/irred */
                {
                    pcover Fcand = new_cover(n + Hexp->count);
                    pcube q, qlast;
                    int k;
                    for (k = 0; k < n; k++) {
                        if (k != i) Fcand = sf_addset(Fcand, GETSET(F, k));
                    }
                    foreach_set(Hexp, qlast, q) {
                        Fcand = sf_addset(Fcand, q);
                    }
                    Fcand = sf_contain(Fcand);
                    Fcand = irredundant(Fcand, D);
                    cover_cost(Fcand, &cand_cost);
                    if (allow_full_reopt && !horn_cost_better(&cand_cost, &best_cost)) {
                        Fcand = reduce(Fcand, D);
                        Fcand = expand(Fcand, R, FALSE);
                        Fcand = irredundant(Fcand, D);
                        cover_cost(Fcand, &cand_cost);
                    }
                    if (horn_cost_better(&cand_cost, &best_cost) && !verify(Fcand, F, D)) {
                        free_cover(F);
                        F = Fcand;
                        copy_cost(&cand_cost, &best_cost);
                        total_escapes++;
                        improved_round = 1;
                        free_cover(Hexp);
                        break;
                    } else {
                        free_cover(Fcand);
                    }
                }
                free_cover(Hexp);
            }
        }
        free_cubelist(FD);

        /* Move B: pooled Horn-expanded primes + irredundant */
        if (!improved_round && Gpool->count > 0) {
            pcover Fpool = sf_append(sf_save(F), sf_save(Gpool));
            Fpool = sf_contain(Fpool);
            Fpool = irredundant(Fpool, D);
            cover_cost(Fpool, &cand_cost);
            if (allow_full_reopt && !horn_cost_better(&cand_cost, &best_cost)) {
                Fpool = reduce(Fpool, D);
                Fpool = expand(Fpool, R, FALSE);
                Fpool = irredundant(Fpool, D);
                cover_cost(Fpool, &cand_cost);
            }
            if (horn_cost_better(&cand_cost, &best_cost) && !verify(Fpool, F, D)) {
                free_cover(F);
                F = Fpool;
                copy_cost(&cand_cost, &best_cost);
                total_escapes++;
                improved_round = 1;
            } else {
                free_cover(Fpool);
            }
        }
        free_cover(Gpool);

        if (!improved_round) break;
    }

    if (cost) copy_cost(&best_cost, cost);
    if (pEscapes) *pEscapes += total_escapes;
    if (pLocked) *pLocked += total_locked;
    return F;
}

static pcover horn_single_chain(pcover F, pcover D, pcover R,
                                int chain_id, int *pEscapes, int *pLocked)
{
    cost_t cost, prev_cost;
    int iter;
    pcover Fcur;

    if (chain_id == 0) {
        Fcur = sf_save(F);
    } else {
        Fcur = horn_shuffle_cover(F, (unsigned int)(chain_id * 2654435761u + 17u));
    }

    Fcur = espresso(Fcur, D, R);
    cover_cost(Fcur, &cost);

    for (iter = 0; iter < 3; iter++) {
        int esc = 0;
        copy_cost(&cost, &prev_cost);
        Fcur = Espresso_HornGasp(Fcur, D, R, &cost, &esc, pLocked);
        if (pEscapes) *pEscapes += esc;
        if (esc == 0) break;

        /* Polish with classic reduce -> expand -> irredundant loop */
        {
            cost_t c2;
            pcover Fp = sf_save(Fcur);
            Fp = reduce(Fp, D);
            Fp = expand(Fp, R, FALSE);
            Fp = irredundant(Fp, D);
            cover_cost(Fp, &c2);
            if (horn_cost_better(&c2, &cost)) {
                free_cover(Fcur);
                Fcur = Fp;
                copy_cost(&c2, &cost);
            } else {
                free_cover(Fp);
            }
        }
        if (!horn_cost_better(&cost, &prev_cost)) break;
    }
    return Fcur;
}

/* Raw-buffer serialization for zero-cross-thread Espresso_Alloc */
typedef struct horn_raw_cover_t_ {
    int count;
    int sf_size;
    int wsize;
    unsigned int *words;
} horn_raw_cover_t;

static void horn_raw_pack(pcover C, horn_raw_cover_t *raw)
{
    int i;
    raw->count = C ? C->count : 0;
    raw->sf_size = C ? C->sf_size : cube.size;
    raw->wsize = C ? C->wsize : cube.size / 32 + 2;
    raw->words = NULL;
    if (raw->count > 0) {
        raw->words = (unsigned int *)malloc((size_t)raw->count * (size_t)raw->wsize * sizeof(unsigned int));
        for (i = 0; i < raw->count; i++) {
            memcpy(raw->words + (size_t)i * (size_t)raw->wsize,
                   GETSET(C, i),
                   (size_t)raw->wsize * sizeof(unsigned int));
        }
    }
}

static pcover horn_raw_unpack(const horn_raw_cover_t *raw)
{
    pcover C = sf_new(raw->count, raw->sf_size);
    int i;
    for (i = 0; i < raw->count; i++) {
        pcube dst = GETSET(C, C->count++);
        memcpy(dst,
               raw->words + (size_t)i * (size_t)raw->wsize,
               (size_t)raw->wsize * sizeof(unsigned int));
    }
    return C;
}

static void horn_raw_free(horn_raw_cover_t *raw)
{
    if (raw->words) {
        free(raw->words);
        raw->words = NULL;
    }
}

typedef struct horn_cube_desc_t_ {
    int num_vars;
    int num_binary_vars;
    int *part_size;
    espresso_bool skip_make_sparse_val;
    espresso_bool remove_essential_val;
    espresso_bool force_irredundant_val;
    espresso_bool unwrap_onset_val;
    espresso_bool single_expand_val;
    espresso_bool use_super_gasp_val;
} horn_cube_desc_t;

typedef struct horn_worker_arg_t_ {
    const horn_cube_desc_t *cdesc;
    const horn_raw_cover_t *F_raw;
    const horn_raw_cover_t *D_raw;
    const horn_raw_cover_t *R_raw;
    int start_chain;
    int end_chain;
    horn_raw_cover_t best_raw;
    cost_t best_cost;
    int has_best;
    int escapes;
    int locked;
} horn_worker_arg_t;

#if ABC_HORN_HAVE_PTHREAD
static void *horn_chain_worker(void *arg_void)
{
    horn_worker_arg_t *arg = (horn_worker_arg_t *)arg_void;
    const horn_cube_desc_t *cd = arg->cdesc;
    pcover F_w, D_w, R_w;
    pcover best_F = NULL;
    int c;

    /* Initialize this thread's own ABC_THREAD_LOCAL cube + options */
    Espresso_Reset();
    skip_make_sparse  = cd->skip_make_sparse_val;
    remove_essential  = cd->remove_essential_val;
    force_irredundant = cd->force_irredundant_val;
    unwrap_onset      = cd->unwrap_onset_val;
    single_expand     = cd->single_expand_val;
    use_super_gasp    = cd->use_super_gasp_val;

    cube.num_vars = cd->num_vars;
    cube.num_binary_vars = cd->num_binary_vars;
    cube.part_size = ALLOC(int, cd->num_vars);
    memcpy(cube.part_size, cd->part_size, (size_t)cd->num_vars * sizeof(int));
    cube_setup();

    F_w = horn_raw_unpack(arg->F_raw);
    D_w = horn_raw_unpack(arg->D_raw);
    R_w = horn_raw_unpack(arg->R_raw);

    arg->has_best = 0;
    arg->escapes = 0;
    arg->locked = 0;

    for (c = arg->start_chain; c < arg->end_chain; c++) {
        pcover R_priv = sf_save(R_w);
        pcover D_priv = sf_save(D_w);
        pcover cand = horn_single_chain(F_w, D_priv, R_priv, c, &arg->escapes, &arg->locked);
        cost_t c_cost;
        cover_cost(cand, &c_cost);
        if (!arg->has_best || horn_cost_better(&c_cost, &arg->best_cost)) {
            if (best_F) free_cover(best_F);
            best_F = cand;
            copy_cost(&c_cost, &arg->best_cost);
            arg->has_best = 1;
        } else {
            free_cover(cand);
        }
        free_cover(R_priv);
        free_cover(D_priv);
    }

    if (best_F) {
        horn_raw_pack(best_F, &arg->best_raw);
        free_cover(best_F);
    }

    free_cover(F_w);
    free_cover(D_w);
    free_cover(R_w);
    setdown_cube();
    FREE(cube.part_size);
    Espresso_ThreadCleanup();
    return NULL;
}
#endif

static pcover horn_fuzzy_relax(pcover F, pcover D, pcover R,
                               int nThreads, int nChains, double dFuzzyEps,
                               Espresso_HornStats_t *pStats)
{
    int n = F->count;
    int budget = (int)floor(dFuzzyEps * (double)n);
    int i, k;
    int *order;
    int *dims;
    pcover F_core, D_fuzzy, R_fuzzy, F_min;
    double total_weight = 0.0, promoted_weight = 0.0;

    if (budget <= 0 || n <= 2) {
        return Espresso_HornMinimize(F, D, R, nThreads, nChains, 0.0, pStats);
    }
    if (budget >= n) budget = n - 1;

    order = (int *)malloc((size_t)n * sizeof(int));
    dims  = (int *)malloc((size_t)n * sizeof(int));
    for (i = 0; i < n; i++) {
        order[i] = i;
        dims[i] = horn_cube_free_dims(GETSET(F, i));
        total_weight += pow(2.0, (double)dims[i]);
    }
    /* Sort ascending by free_dims (smallest cubes promoted to D_fuzzy first) */
    for (i = 1; i < n; i++) {
        int key = order[i];
        int key_d = dims[key];
        int j = i - 1;
        while (j >= 0 && dims[order[j]] > key_d) {
            order[j + 1] = order[j];
            j--;
        }
        order[j + 1] = key;
    }

    {
        unsigned char *is_prom = (unsigned char *)calloc((size_t)n, 1);
        for (k = 0; k < budget; k++) {
            is_prom[order[k]] = 1;
            promoted_weight += pow(2.0, (double)dims[order[k]]);
        }
        F_core  = new_cover(n - budget);
        D_fuzzy = sf_save(D);
        for (i = 0; i < n; i++) {
            if (is_prom[i]) {
                D_fuzzy = sf_addset(D_fuzzy, GETSET(F, i));
            } else {
                F_core = sf_addset(F_core, GETSET(F, i));
            }
        }
        free(is_prom);
    }
    free(order);
    free(dims);

    R_fuzzy = complement(cube2list(F_core, D_fuzzy));
    F_min = Espresso_HornMinimize(sf_save(F_core), D_fuzzy, R_fuzzy, nThreads, nChains, 0.0, pStats);

    /* Verify against (F_core, D_fuzzy) */
    if (verify(F_min, F_core, D_fuzzy)) {
        free_cover(F_min);
        F_min = sf_save(F_core);
    }

    if (pStats) {
        cost_t cin, cout;
        cover_cost(F, &cin);
        cover_cost(F_min, &cout);
        pStats->cubes_in = cin.cubes;
        pStats->lits_in = cin.total;
        pStats->cubes_out = cout.cubes;
        pStats->lits_out = cout.total;
        pStats->fuzzy_promoted = budget;
        pStats->fuzzy_eps = dFuzzyEps;
        pStats->max_distortion = total_weight > 0.0 ? (promoted_weight / total_weight) : 0.0;
    }

    free_cover(F_core);
    free_cover(D_fuzzy);
    free_cover(R_fuzzy);
    free_cover(F);
    return F_min;
}

pcover Espresso_HornMinimize(pcover F, pcover D, pcover R,
                             int nThreads, int nChains,
                             double dFuzzyEps,
                             Espresso_HornStats_t *pStats)
{
    double t0 = horn_now_ms();
    cost_t cin, cout;
    int escapes = 0, locked = 0;
    pcover best_F = NULL;
    cost_t best_cost;

    if (nThreads < 1) nThreads = 1;
    if (nChains < 1) nChains = 1;

    if (dFuzzyEps > 0.0) {
        pcover res = horn_fuzzy_relax(F, D, R, nThreads, nChains, dFuzzyEps, pStats);
        if (pStats) pStats->wall_ms = horn_now_ms() - t0;
        return res;
    }

    cover_cost(F, &cin);

#if ABC_HORN_HAVE_PTHREAD
    if (nThreads > 1 && nChains > 1) {
        int actual_threads = nThreads < nChains ? nThreads : nChains;
        horn_cube_desc_t cdesc;
        horn_raw_cover_t F_raw, D_raw, R_raw;
        pthread_t *tids;
        horn_worker_arg_t *wargs;
        int t;

        cdesc.num_vars = cube.num_vars;
        cdesc.num_binary_vars = cube.num_binary_vars;
        cdesc.part_size = (int *)malloc((size_t)cube.num_vars * sizeof(int));
        memcpy(cdesc.part_size, cube.part_size, (size_t)cube.num_vars * sizeof(int));
        cdesc.skip_make_sparse_val  = skip_make_sparse;
        cdesc.remove_essential_val  = remove_essential;
        cdesc.force_irredundant_val = force_irredundant;
        cdesc.unwrap_onset_val      = unwrap_onset;
        cdesc.single_expand_val     = single_expand;
        cdesc.use_super_gasp_val    = use_super_gasp;

        horn_raw_pack(F, &F_raw);
        horn_raw_pack(D, &D_raw);
        horn_raw_pack(R, &R_raw);

        tids  = (pthread_t *)calloc((size_t)actual_threads, sizeof(pthread_t));
        wargs = (horn_worker_arg_t *)calloc((size_t)actual_threads, sizeof(horn_worker_arg_t));

        for (t = 0; t < actual_threads; t++) {
            wargs[t].cdesc = &cdesc;
            wargs[t].F_raw = &F_raw;
            wargs[t].D_raw = &D_raw;
            wargs[t].R_raw = &R_raw;
            wargs[t].start_chain = (t * nChains) / actual_threads;
            wargs[t].end_chain   = ((t + 1) * nChains) / actual_threads;
            pthread_create(&tids[t], NULL, horn_chain_worker, &wargs[t]);
        }

        {
            int best_idx = -1;
            for (t = 0; t < actual_threads; t++) {
                pthread_join(tids[t], NULL);
                escapes += wargs[t].escapes;
                locked  += wargs[t].locked;
                if (wargs[t].has_best) {
                    if (best_idx < 0 || horn_cost_better(&wargs[t].best_cost, &best_cost)) {
                        best_idx = t;
                        copy_cost(&wargs[t].best_cost, &best_cost);
                    }
                }
            }
            if (best_idx >= 0) {
                best_F = horn_raw_unpack(&wargs[best_idx].best_raw);
            } else {
                best_F = sf_save(F);
            }
            for (t = 0; t < actual_threads; t++) {
                horn_raw_free(&wargs[t].best_raw);
            }
        }

        free(tids);
        free(wargs);
        horn_raw_free(&F_raw);
        horn_raw_free(&D_raw);
        horn_raw_free(&R_raw);
        free(cdesc.part_size);
        free_cover(F);
    } else
#endif
    {
        int c;
        for (c = 0; c < nChains; c++) {
            pcover R_priv = sf_save(R);
            pcover D_priv = sf_save(D);
            pcover cand = horn_single_chain(F, D_priv, R_priv, c, &escapes, &locked);
            cost_t c_cost;
            cover_cost(cand, &c_cost);
            if (!best_F || horn_cost_better(&c_cost, &best_cost)) {
                if (best_F) free_cover(best_F);
                best_F = cand;
                copy_cost(&c_cost, &best_cost);
            } else {
                free_cover(cand);
            }
            free_cover(R_priv);
            free_cover(D_priv);
        }
        free_cover(F);
    }

    cover_cost(best_F, &cout);
    if (pStats) {
        pStats->cubes_in       = cin.cubes;
        pStats->lits_in        = cin.total;
        pStats->cubes_out      = cout.cubes;
        pStats->lits_out       = cout.total;
        pStats->horn_escapes   = escapes;
        pStats->locked_probed  = locked;
        pStats->fuzzy_promoted = 0;
        pStats->nthreads       = nThreads;
        pStats->nchains        = nChains;
        pStats->fuzzy_eps      = 0.0;
        pStats->max_distortion = 0.0;
        pStats->wall_ms        = horn_now_ms() - t0;
    }
    return best_F;
}

/* Thread-safe single-node SOP text minimizer (used by ABC's `horn_sop`) */
char * Espresso_HornMinimizeSopText(const char *pSop, int nVars,
                                    int fUseHorn, int nChains,
                                    double dFuzzyEps,
                                    int *pEscapes, int *pLocked,
                                    int *pFuzzyProm, double *pDist,
                                    int *pOutCubes, int *pOutLits)
{
    int line_len = nVars + 3;
    int nCubes = 0;
    const char *pCur;
    pcover F, D, R;
    Espresso_HornStats_t st;
    char *pRes = NULL;
    int i, k, nLits = 0;

    if (!pSop || nVars <= 0) return NULL;
    for (pCur = pSop; *pCur; pCur += line_len) {
        nCubes++;
    }
    if (nCubes <= 1) return NULL;

    /* Set up thread-local Espresso cube for nVars binary inputs */
    Espresso_Reset();
    remove_essential  = TRUE;
    force_irredundant = TRUE;
    unwrap_onset      = TRUE;
    skip_make_sparse  = TRUE;
    single_expand     = FALSE;
    use_super_gasp    = FALSE;

    cube.num_vars = nVars;
    cube.num_binary_vars = nVars;
    cube.part_size = ALLOC(int, nVars);
    cube_setup();

    F = sf_new(nCubes, cube.size);
    for (pCur = pSop; *pCur; pCur += line_len) {
        pset s = GETSET(F, F->count++);
        set_copy(s, cube.fullset);
        for (k = 0; k < nVars; k++) {
            if (pCur[k] == '0') set_remove(s, 2 * k + 1);
            else if (pCur[k] == '1') set_remove(s, 2 * k);
        }
    }

    D = sf_new(1, cube.size);
    D->wsize = F->wsize;
    D->sf_size = F->sf_size;
    R = complement(cube1list(F));

    memset(&st, 0, sizeof(st));
    if (fUseHorn) {
        /* Inside a node-parallel worker, run nChains sequentially per node */
        F = Espresso_HornMinimize(F, D, R, 1, nChains < 1 ? 1 : nChains, dFuzzyEps, &st);
    } else {
        F = espresso(F, D, R);
    }

    /* Serialize minimized cover to plain malloc()'d ABC SOP string */
    pRes = (char *)malloc((size_t)(F->count * line_len + 1));
    if (pRes) {
        char *dst = pRes;
        for (i = 0; i < F->count; i++) {
            pset s = GETSET(F, i);
            for (k = 0; k < nVars; k++) {
                int lit = GETINPUT(s, k);
                if (lit == ZERO) { dst[k] = '0'; nLits++; }
                else if (lit == ONE) { dst[k] = '1'; nLits++; }
                else dst[k] = '-';
            }
            dst[nVars]     = ' ';
            dst[nVars + 1] = '1';
            dst[nVars + 2] = '\n';
            dst += line_len;
        }
        *dst = '\0';
    }

    if (pEscapes)   *pEscapes   = st.horn_escapes;
    if (pLocked)    *pLocked    = st.locked_probed;
    if (pFuzzyProm) *pFuzzyProm = st.fuzzy_promoted;
    if (pDist)      *pDist      = st.max_distortion;
    if (pOutCubes)  *pOutCubes  = F->count;
    if (pOutLits)   *pOutLits   = nLits;

    free_cover(F);
    free_cover(D);
    free_cover(R);
    setdown_cube();
    FREE(cube.part_size);
    Espresso_ThreadCleanup();
    return pRes;
}

ABC_NAMESPACE_IMPL_END
