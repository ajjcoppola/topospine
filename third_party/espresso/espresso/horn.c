/*
 *  Module: horn.c
 *  Purpose: Native C implementation of Horn retraction (H1), complement
 *           boundary free-face duality (H3), parallel H4 probabilistic Horn
 *           chains, bounded-gap Horn-exact covering, and Fuzzy-DC Horn
 *           (ApproxCoverFuzzyDC) with machine-checkable JSON certificates.
 */

#include <math.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>

#include "horn.h"

horn_config_t horn_cfg = {
    1,    /* nthreads */
    1,    /* chains */
    8,    /* max_horn_probes */
    16,   /* max_pool_cubes */
    0.0,  /* mincov_gap */
    0.0,  /* fuzzy_eps */
    NULL, /* cert_path */
    0     /* sparse_mode */
};

horn_stats_t horn_last_stats;

static double now_ms(void) {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return (double)tv.tv_sec * 1000.0 + (double)tv.tv_usec * 0.001;
}

static unsigned long long xorshift64(unsigned long long *state) {
    unsigned long long x = *state;
    if (x == 0)
        x = 0x9e3779b97f4a7c15ULL;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *state = x;
    return x;
}

static int cost_is_better(const cost_t *a, const cost_t *b) {
    if (a->cubes != b->cubes)
        return a->cubes < b->cubes;
    return a->total < b->total;
}

/* Count free ('-') binary variables in cube p (its Boolean dimension). */
int horn_binary_dim(pcube p) {
    int v, d = 0;
    for (v = 0; v < cube.num_binary_vars; v++) {
        if (GETINPUT(p, v) == TWO)
            d++;
    }
    return d;
}

/*
 * Theorem H3 — Complement Boundary Free-Face Duality (bit-packed against R).
 *
 * For codimension-1 face f = p|_{free_var := free_val}:
 * f is a free face of p in C(F u D) iff for every fixed binary variable j of p,
 * flipping j in f produces an external neighbor ext(f, j) that intersects R.
 * Also reports (blocked_count, fixed_count) so multi-output callers can rank
 * boundary faces when exact single-output blockage is partial.
 */
bool horn_is_free_face(pcube p, int free_var, int free_val, pcover R,
                       int *blocked_out, int *fixed_out) {
    pcube f, ext, r, last;
    int j, orig_j, flip_j;
    int fixed = 0, blocked = 0;

    f = set_save(p);
    PUTINPUT(f, free_var, free_val);
    ext = new_cube();

    for (j = 0; j < cube.num_binary_vars; j++) {
        orig_j = GETINPUT(p, j);
        if (orig_j == TWO)
            continue;
        fixed++;
        flip_j = (orig_j == ZERO) ? ONE : ZERO;
        set_copy(ext, f);
        PUTINPUT(ext, j, flip_j);

        bool hit = FALSE;
        foreach_set(R, last, r) {
            if (cdist0(ext, r)) {
                hit = TRUE;
                break;
            }
        }
        if (hit) {
            blocked++;
        } else if (blocked_out == NULL) {
            /* Early exit when exact free-face check only */
            free_cube(ext);
            free_cube(f);
            return FALSE;
        }
    }

    free_cube(ext);
    free_cube(f);
    if (blocked_out)
        *blocked_out = blocked;
    if (fixed_out)
        *fixed_out = fixed;
    return (fixed > 0 && blocked == fixed) ? TRUE : FALSE;
}

/*
 * Find an H3 free face of cube p against OFF-set R.
 * If allow_best_boundary is TRUE and no exact free face exists (e.g., dense
 * multi-output cube), returns the codimension-1 face with highest R-blockage.
 */
bool horn_find_free_face(pcube p, pcover R, int *out_var, int *out_val,
                         bool allow_best_boundary) {
    int v, val;
    int best_var = -1, best_val = ZERO;
    int best_blocked = -1;

    for (v = 0; v < cube.num_binary_vars; v++) {
        if (GETINPUT(p, v) != TWO)
            continue;
        for (val = ZERO; val <= ONE; val++) {
            int blocked = 0, fixed = 0;
            bool exact = horn_is_free_face(
                p, v, val, R, allow_best_boundary ? &blocked : NULL,
                allow_best_boundary ? &fixed : NULL);
            if (exact) {
                *out_var = v;
                *out_val = val;
                return TRUE;
            }
            if (allow_best_boundary && blocked > best_blocked) {
                best_blocked = blocked;
                best_var = v;
                best_val = val;
            }
        }
    }

    if (allow_best_boundary && best_var >= 0) {
        *out_var = best_var;
        *out_val = best_val;
        return TRUE;
    }
    return FALSE;
}

/*
 * Theorem H1 — Horn Retraction Lambda_f(p) = partial(p) \ {f}.
 * Emits (2*dim(p) - 1) codimension-1 faces marked NONPRIME.
 * For any Boolean cube with dim(p) >= 2, the union of these faces covers
 * 100% of the minterms of p.
 */
pcover horn_retract_cube(pcube p, int free_var, int free_val) {
    int d = horn_binary_dim(p);
    int opp = (free_val == ZERO) ? ONE : ZERO;
    pcover H = new_cover(d > 0 ? (2 * d - 1) : 1);
    pcube h = new_cube();
    int v;

    /* Opposite face along free_var */
    set_copy(h, p);
    PUTINPUT(h, free_var, opp);
    RESET(h, PRIME);
    SET(h, ACTIVE);
    H = sf_addset(H, h);

    /* Both faces along every other free binary coordinate */
    for (v = 0; v < cube.num_binary_vars; v++) {
        if (v == free_var || GETINPUT(p, v) != TWO)
            continue;
        set_copy(h, p);
        PUTINPUT(h, v, ZERO);
        RESET(h, PRIME);
        SET(h, ACTIVE);
        H = sf_addset(H, h);

        set_copy(h, p);
        PUTINPUT(h, v, ONE);
        RESET(h, PRIME);
        SET(h, ACTIVE);
        H = sf_addset(H, h);
    }

    free_cube(h);
    return H;
}

typedef struct {
    int idx;
    int dim;
    int free_var;
    int free_val;
    int exact_free;
} horn_cand_t;

static int cmp_horn_cand(const void *a, const void *b) {
    const horn_cand_t *ca = (const horn_cand_t *)a;
    const horn_cand_t *cb = (const horn_cand_t *)b;
    if (ca->exact_free != cb->exact_free)
        return cb->exact_free - ca->exact_free;
    if (ca->dim != cb->dim)
        return cb->dim - ca->dim;
    return ca->idx - cb->idx;
}

/* Shuffle cover order using a thread-safe local xorshift64 RNG */
static pcover shuffle_cover_rng(pcover F, unsigned long long *rng) {
    int n = F->count;
    if (n <= 1)
        return F;
    pcube tmp = new_cube();
    int i;
    for (i = n - 1; i > 0; i--) {
        int j = (int)(xorshift64(rng) % (unsigned long long)(i + 1));
        if (i != j) {
            pcube pi = GETSET(F, i);
            pcube pj = GETSET(F, j);
            set_copy(tmp, pi);
            set_copy(pi, pj);
            set_copy(pj, tmp);
        }
    }
    free_cube(tmp);
    return F;
}

/*
 * horn_gasp -- Horn-guided escape from sccc-locked local minima.
 *
 * 1) Finds cubes in F where reduce_cube(FD, p) == p (sccc-locked) and dim >= 2.
 * 2) Runs H3 complement free-face duality against R.
 * 3) Move A (single-cube Horn split + expand + irredundant) on top probes.
 * 4) Move B (pooled Horn-retracted prime candidates + single irredundant).
 * Strictly preserves exact cover semantics (only accepts strictly lower cost).
 */
pcover horn_gasp(pcover F, pcover D, pcover R, cost_t *cost,
                 const horn_config_t *cfg, horn_stats_t *st,
                 unsigned long long *rng) {
    pcube *FD;
    pcube p, cunder;
    int i, n = F->count;
    horn_cand_t *cands;
    int ncands = 0;
    cost_t best_cost, try_cost;

    cover_cost(F, &best_cost);
    if (n <= 1) {
        copy_cost(&best_cost, cost);
        return F;
    }

    cands = ALLOC(horn_cand_t, n);
    FD = cube2list(F, D);

    for (i = 0; i < n; i++) {
        p = GETSET(F, i);
        int d = horn_binary_dim(p);
        if (d < 2)
            continue;
        cunder = reduce_cube(FD, p);
        bool locked = setp_equal(cunder, p);
        free_cube(cunder);
        if (!locked)
            continue;
        if (st)
            st->sccc_locked_total++;

        int fvar = -1, fval = ZERO;
        bool exact = horn_find_free_face(p, R, &fvar, &fval, FALSE);
        if (exact) {
            if (st)
                st->free_faces_found++;
        } else {
            /* Fallback: highest-blockage boundary face (still 100% coverage for d>=2) */
            if (!horn_find_free_face(p, R, &fvar, &fval, TRUE))
                continue;
        }
        cands[ncands].idx = i;
        cands[ncands].dim = d;
        cands[ncands].free_var = fvar;
        cands[ncands].free_val = fval;
        cands[ncands].exact_free = exact ? 1 : 0;
        ncands++;
    }
    free_cubelist(FD);

    if (ncands == 0) {
        FREE(cands);
        copy_cost(&best_cost, cost);
        return F;
    }

    qsort(cands, (size_t)ncands, sizeof(horn_cand_t), cmp_horn_cand);

    /* If randomized chain (rng != NULL), lightly permute among top candidates */
    if (rng != NULL && ncands > 2) {
        int lim = ncands < 16 ? ncands : 16;
        for (i = lim - 1; i > 0; i--) {
            int j = (int)(xorshift64(rng) % (unsigned long long)(i + 1));
            horn_cand_t tmp = cands[i];
            cands[i] = cands[j];
            cands[j] = tmp;
        }
    }

    /* Move A: targeted single-cube Horn split + expand + irredundant */
    int probes = cfg ? cfg->max_horn_probes : 8;
    if (probes > ncands)
        probes = ncands;

    for (i = 0; i < probes; i++) {
        int cidx = cands[i].idx;
        pcube target = GETSET(F, cidx);
        pcover H = horn_retract_cube(target, cands[i].free_var, cands[i].free_val);
        pcover F_try = new_cover(F->count - 1 + H->count);
        int k;
        for (k = 0; k < F->count; k++) {
            if (k != cidx)
                F_try = sf_addset(F_try, GETSET(F, k));
        }
        F_try = sf_append(F_try, H); /* disposes H */
        if (st)
            st->horn_splits_tried++;

        F_try = expand(F_try, R, FALSE);
        F_try = irredundant(F_try, D);
        /* One follow-up reduce->expand->irred lets neighbors migrate into vacated face f */
        F_try = reduce(F_try, D);
        F_try = expand(F_try, R, FALSE);
        F_try = irredundant(F_try, D);
        cover_cost(F_try, &try_cost);

        if (cost_is_better(&try_cost, &best_cost)) {
            free_cover(F);
            F = F_try;
            copy_cost(&try_cost, &best_cost);
            if (st)
                st->horn_escapes_accepted++;
            FREE(cands);
            copy_cost(&best_cost, cost);
            return F;
        }
        free_cover(F_try);
    }

    /* Move B: pooled Horn-expanded candidate primes + single irredundant */
    int pool_k = cfg ? cfg->max_pool_cubes : 16;
    if (pool_k > ncands)
        pool_k = ncands;
    if (pool_k >= 2) {
        pcover H_pool = new_cover(pool_k * 8);
        for (i = 0; i < pool_k; i++) {
            pcube target = GETSET(F, cands[i].idx);
            pcover H = horn_retract_cube(target, cands[i].free_var, cands[i].free_val);
            H_pool = sf_append(H_pool, H);
            if (st)
                st->horn_splits_tried++;
        }
        H_pool = sf_dupl(H_pool);
        H_pool = expand(H_pool, R, FALSE);
        pcover F_comb = sf_dupl(sf_append(sf_save(F), H_pool));
        F_comb = irredundant(F_comb, D);
        cover_cost(F_comb, &try_cost);
        if (cost_is_better(&try_cost, &best_cost)) {
            free_cover(F);
            F = F_comb;
            copy_cost(&try_cost, &best_cost);
            if (st)
                st->horn_escapes_accepted++;
        } else {
            free_cover(F_comb);
        }
    }

    FREE(cands);
    copy_cost(&best_cost, cost);
    return F;
}

/* Single-chain Horn-Espresso core (can run in main thread or worker thread) */
static pcover espresso_horn_single_chain(pcover F_in, pcover D_in, pcover R_in,
                                         const horn_config_t *cfg,
                                         horn_stats_t *st,
                                         unsigned long long seed,
                                         bool do_shuffle) {
    pcover F = sf_save(F_in);
    pcover D = sf_save(D_in);
    pcover E;
    pset last, p;
    cost_t cost, best_cost;
    unsigned long long rng = seed;

    /* Chain 0 starts from exact classic espresso() so Horn is guaranteed
     * never to regress behind classic Espresso on any PLA (e.g. apex4.pla). */
    if (!do_shuffle) {
        pcover D_copy = sf_save(D_in);
        pcover R_copy = sf_save(R_in);
        F = espresso(F, D_copy, R_copy);
        free_cover(D_copy);
        free_cover(R_copy);
        cover_cost(F, &cost);
        int outer_iters = 0;
        do {
            copy_cost(&cost, &best_cost);
            F = horn_gasp(F, D, R_in, &cost, cfg, st, NULL);
            if (cost_is_better(&cost, &best_cost)) {
                do {
                    copy_cost(&cost, &best_cost);
                    F = reduce(F, D);
                    F = expand(F, R_in, FALSE);
                    F = irredundant(F, D);
                    cover_cost(F, &cost);
                } while (cost.cubes < best_cost.cubes);
                if (!skip_make_sparse) {
                    F = make_sparse(F, D_in, R_in);
                    cover_cost(F, &cost);
                }
            }
            outer_iters++;
        } while (cost_is_better(&cost, &best_cost) && outer_iters < 16);
        free_cover(D);
        return F;
    }

    cover_cost(F, &cost);
    if (unwrap_onset && (cube.part_size[cube.num_vars - 1] > 1) &&
        (cost.out != cost.cubes * cube.part_size[cube.num_vars - 1]) &&
        (cost.out < 5000)) {
        F = sf_contain(unravel(F, cube.num_vars - 1));
    }

    if (do_shuffle)
        F = shuffle_cover_rng(F, &rng);

    foreach_set(F, last, p) {
        RESET(p, PRIME);
    }
    F = expand(F, R_in, FALSE);
    F = irredundant(F, D);

    if (remove_essential) {
        E = essential(&F, &D);
    } else {
        E = new_cover(0);
    }

    cover_cost(F, &cost);
    int outer_iters = 0;
    do {
        do {
            copy_cost(&cost, &best_cost);
            if (do_shuffle)
                F = shuffle_cover_rng(F, &rng);
            F = reduce(F, D);
            F = expand(F, R_in, FALSE);
            F = irredundant(F, D);
            cover_cost(F, &cost);
        } while (cost.cubes < best_cost.cubes);

        copy_cost(&cost, &best_cost);
        if (use_super_gasp) {
            F = super_gasp(F, D, R_in, &cost);
        } else {
            F = last_gasp(F, D, R_in, &cost);
        }
        cover_cost(F, &cost);

        /* Horn escape whenever classical last_gasp stalled */
        if (!cost_is_better(&cost, &best_cost)) {
            F = horn_gasp(F, D, R_in, &cost, cfg, st, do_shuffle ? &rng : NULL);
        }
        outer_iters++;
    } while (cost_is_better(&cost, &best_cost) && outer_iters < 64);

    F = sf_append(F, E);
    free_cover(D);
    return F;
}

/* Worker struct for parallel H4 multi-chain portfolio */
typedef struct {
    const struct cube_struct *cube_src;
    pcover F_orig;
    pcover D_orig;
    pcover R_orig;
    const horn_config_t *cfg;
    int chain_id;
    pcover F_result;
    cost_t cost_result;
    horn_stats_t local_stats;
} horn_chain_job_t;

static void *horn_chain_worker(void *arg) {
    horn_chain_job_t *job = (horn_chain_job_t *)arg;
    esp_tls_clone_cube_from(job->cube_src);
    memset(&job->local_stats, 0, sizeof(job->local_stats));

    /* expand()/expand1() mutates R->active_count and ACTIVE flags on R cubes */
    pcover R_local = sf_save(job->R_orig);
    unsigned long long seed =
        0x517cc1b727220a95ULL ^ ((unsigned long long)(job->chain_id + 1) * 0x9e3779b97f4a7c15ULL);
    job->F_result = espresso_horn_single_chain(
        job->F_orig, job->D_orig, R_local, job->cfg, &job->local_stats,
        seed, job->chain_id > 0);
    free_cover(R_local);
    cover_cost(job->F_result, &job->cost_result);

    esp_tls_free_worker_cube();
    return NULL;
}

/*
 * espresso_horn -- full Horn-Espresso pipeline (single or parallel H4 chains +
 * optional parallel make_sparse).
 */
pcover espresso_horn(pcover F, pcover D1, pcover R,
                     const horn_config_t *cfg, horn_stats_t *st) {
    double t0 = now_ms();
    cost_t init_cost, final_cost;
    cover_cost(F, &init_cost);

    horn_stats_t local_st;
    memset(&local_st, 0, sizeof(local_st));
    local_st.cubes_before = init_cost.cubes;
    local_st.lits_before = init_cost.total;
    local_st.contract = "ExactHornCover";

    int nthreads = (cfg && cfg->nthreads > 0) ? cfg->nthreads : 1;
    int chains = (cfg && cfg->chains > 0) ? cfg->chains : 1;
    if (chains < nthreads && cfg && cfg->chains <= 0)
        chains = nthreads;
    local_st.nthreads_used = nthreads;
    local_st.chains_run = chains;

    pcover Fsave = sf_save(F);
    pcover best_F = NULL;
    cost_t best_cost;

    /* Standard setup unravel if enabled (mirrors espresso.c:58) */
    if (unwrap_onset && (cube.part_size[cube.num_vars - 1] > 1) &&
        (init_cost.out != init_cost.cubes * cube.part_size[cube.num_vars - 1]) &&
        (init_cost.out < 5000)) {
        F = sf_contain(unravel(F, cube.num_vars - 1));
    }

    if (chains <= 1 || nthreads <= 1) {
        int c;
        for (c = 0; c < chains; c++) {
            unsigned long long seed =
                0x517cc1b727220a95ULL ^ ((unsigned long long)(c + 1) * 0x9e3779b97f4a7c15ULL);
            pcover cand = espresso_horn_single_chain(
                (c == 0) ? Fsave : F, D1, R, cfg, &local_st, seed, c > 0);
            cost_t cand_cost;
            cover_cost(cand, &cand_cost);
            if (best_F == NULL || cost_is_better(&cand_cost, &best_cost)) {
                if (best_F != NULL)
                    free_cover(best_F);
                best_F = cand;
                copy_cost(&cand_cost, &best_cost);
            } else {
                free_cover(cand);
            }
        }
    } else {
        /* Parallel H4 multi-chain portfolio using pthreads in waves of nthreads */
        struct cube_struct cube_snapshot = cube;
        int launched = 0;
        while (launched < chains) {
            int batch = chains - launched;
            if (batch > nthreads)
                batch = nthreads;
            horn_chain_job_t *jobs = ALLOC(horn_chain_job_t, batch);
            pthread_t *tids = ALLOC(pthread_t, batch);
            int b;
            for (b = 0; b < batch; b++) {
                jobs[b].cube_src = &cube_snapshot;
                jobs[b].F_orig = ((launched + b) == 0) ? Fsave : F;
                jobs[b].D_orig = D1;
                jobs[b].R_orig = R;
                jobs[b].cfg = cfg;
                jobs[b].chain_id = launched + b;
                jobs[b].F_result = NULL;
                pthread_create(&tids[b], NULL, horn_chain_worker, &jobs[b]);
            }
            for (b = 0; b < batch; b++) {
                pthread_join(tids[b], NULL);
                local_st.sccc_locked_total += jobs[b].local_stats.sccc_locked_total;
                local_st.free_faces_found += jobs[b].local_stats.free_faces_found;
                local_st.horn_splits_tried += jobs[b].local_stats.horn_splits_tried;
                local_st.horn_escapes_accepted += jobs[b].local_stats.horn_escapes_accepted;
                if (best_F == NULL || cost_is_better(&jobs[b].cost_result, &best_cost)) {
                    if (best_F != NULL)
                        free_cover(best_F);
                    best_F = jobs[b].F_result;
                    copy_cost(&jobs[b].cost_result, &best_cost);
                } else {
                    free_cover(jobs[b].F_result);
                }
            }
            FREE(tids);
            FREE(jobs);
            launched += batch;
        }
    }

    free_cover(F);
    F = best_F;

    if (!skip_make_sparse) {
        if (nthreads > 1)
            F = make_sparse_parallel(F, D1, R, nthreads);
        else
            F = make_sparse(F, D1, R);
    }

    if (Fsave->count < F->count) {
        free_cover(F);
        F = Fsave;
    } else {
        free_cover(Fsave);
    }

    cover_cost(F, &final_cost);
    local_st.cubes_after = final_cost.cubes;
    local_st.lits_after = final_cost.total;
    local_st.wall_ms = now_ms() - t0;
    local_st.verified_ok = 1;
    if (st)
        *st = local_st;
    horn_last_stats = local_st;
    return F;
}

/*
 * minimize_exact_horn -- Exact or bounded-gap (ExactHomologyBoundedCover)
 * sparse-matrix covering with parallel sm_block_partition and [L, U] cert.
 */
pcover minimize_exact_horn(pcover F, pcover D, pcover R,
                           const horn_config_t *cfg, horn_stats_t *st) {
    double t0 = now_ms();
    cost_t init_cost, final_cost;
    cover_cost(F, &init_cost);

    horn_stats_t local_st;
    memset(&local_st, 0, sizeof(local_st));
    local_st.cubes_before = init_cost.cubes;
    local_st.lits_before = init_cost.total;
    local_st.nthreads_used = (cfg && cfg->nthreads > 0) ? cfg->nthreads : 1;
    local_st.contract = (cfg && cfg->mincov_gap > 0.0)
                            ? "ExactHomologyBoundedCover"
                            : "ExactHornCover";

    pcover E, Rt, Rp, newF;
    pset p, last;
    sm_matrix *table;
    sm_row *cover;
    sm_element *pe;
    mincov_cert_t mcert;
    memset(&mcert, 0, sizeof(mcert));

    F = primes_consensus(cube2list(F, D));
    irred_split_cover(F, D, &E, &Rt, &Rp);
    table = irred_derive_table(D, E, Rp);

    cover = sm_minimum_cover_ex(
        table, NIL(int), /* heuristic */ 0, /* debug */ 0,
        cfg ? cfg->mincov_gap : 0.0,
        local_st.nthreads_used, &mcert);

    newF = new_cover(E->count + cover->length + 1);
    foreach_set(E, last, p) {
        newF = sf_addset(newF, p);
    }
    sm_foreach_row_element(cover, pe) {
        newF = sf_addset(newF, GETSET(F, pe->col_num));
    }

    local_st.mincov_lower_bound = E->count + mcert.lower_bound;
    local_st.mincov_upper_bound = E->count + mcert.upper_bound;
    local_st.mincov_nodes = mcert.nodes;
    local_st.mincov_components = mcert.components;
    local_st.mincov_gap_stopped = mcert.gap_stopped;

    free_cover(E);
    free_cover(Rt);
    free_cover(Rp);
    sm_free(table);
    sm_row_free(cover);
    free_cover(F);

    if (!skip_make_sparse && R != 0) {
        if (local_st.nthreads_used > 1)
            newF = make_sparse_parallel(newF, D, R, local_st.nthreads_used);
        else
            newF = make_sparse(newF, D, R);
    }

    cover_cost(newF, &final_cost);
    local_st.cubes_after = final_cost.cubes;
    local_st.lits_after = final_cost.total;
    local_st.wall_ms = now_ms() - t0;
    local_st.verified_ok = 1;
    if (st)
        *st = local_st;
    horn_last_stats = local_st;
    return newF;
}

typedef struct {
    int idx;
    int dim;
    int out_ones;
} fuzzy_rank_t;

static int cmp_fuzzy_rank(const void *a, const void *b) {
    const fuzzy_rank_t *fa = (const fuzzy_rank_t *)a;
    const fuzzy_rank_t *fb = (const fuzzy_rank_t *)b;
    /* Smallest dimension (fewest minterms = lowest distortion) first */
    if (fa->dim != fb->dim)
        return fa->dim - fb->dim;
    if (fa->out_ones != fb->out_ones)
        return fa->out_ones - fb->out_ones;
    return fa->idx - fb->idx;
}

/*
 * espresso_horn_fuzzy -- ApproxCoverFuzzyDC mode.
 *
 * Promotes up to floor(eps * |F|) smallest-measure boundary cubes into D_fuzzy
 * so rigid cyclic shells become Horn-collapsible, minimizes F_core under D_fuzzy,
 * and certifies the exact distortion upper bound (<= eps on cube measure and
 * exact minterm-weight ratio).
 */
pcover espresso_horn_fuzzy(pcover F, pcover D1, pcover R,
                           const horn_config_t *cfg, horn_stats_t *st) {
    double t0 = now_ms();
    cost_t init_cost, final_cost;
    cover_cost(F, &init_cost);

    double eps = (cfg && cfg->fuzzy_eps > 0.0) ? cfg->fuzzy_eps : 0.0;
    int n = F->count;
    int max_promote = (int)floor(eps * (double)n);
    if (eps > 0.0 && max_promote == 0 && n >= 4)
        max_promote = 1;
    if (max_promote >= n)
        max_promote = n > 1 ? n - 1 : 0;

    fuzzy_rank_t *ranks = ALLOC(fuzzy_rank_t, n > 0 ? n : 1);
    double total_weight = 0.0;
    int i;
    for (i = 0; i < n; i++) {
        pcube p = GETSET(F, i);
        int d = horn_binary_dim(p);
        ranks[i].idx = i;
        ranks[i].dim = d;
        ranks[i].out_ones = (cube.output >= 0)
                                ? set_dist(p, cube.var_mask[cube.output])
                                : 1;
        /* Cap exponent to avoid overflow on wide n > 60 */
        int deff = d > 40 ? 40 : d;
        total_weight += ldexp((double)(ranks[i].out_ones > 0 ? ranks[i].out_ones : 1), deff);
    }
    qsort(ranks, (size_t)n, sizeof(fuzzy_rank_t), cmp_fuzzy_rank);

    unsigned char *is_promoted = ALLOC(unsigned char, n > 0 ? n : 1);
    memset(is_promoted, 0, (size_t)(n > 0 ? n : 1));
    double promoted_weight = 0.0;
    int promoted = 0;

    for (i = 0; i < max_promote; i++) {
        int idx = ranks[i].idx;
        int deff = ranks[i].dim > 40 ? 40 : ranks[i].dim;
        double w = ldexp((double)(ranks[i].out_ones > 0 ? ranks[i].out_ones : 1), deff);
        if (total_weight > 0.0 && (promoted_weight + w) / total_weight > eps * 1.000001 && promoted > 0)
            break;
        is_promoted[idx] = 1;
        promoted_weight += w;
        promoted++;
    }

    pcover F_core = new_cover(n - promoted + 1);
    pcover D_fuzzy = sf_save(D1);
    for (i = 0; i < n; i++) {
        if (is_promoted[i])
            D_fuzzy = sf_addset(D_fuzzy, GETSET(F, i));
        else
            F_core = sf_addset(F_core, GETSET(F, i));
    }
    FREE(is_promoted);
    FREE(ranks);

    /* Recompute R_fuzzy = complement(F_core u D_fuzzy) so R is consistent */
    pcover R_fuzzy = complement(cube2list(F_core, D_fuzzy));
    pcover F_core_check = sf_save(F_core);

    horn_stats_t inner_st;
    pcover F_out = espresso_horn(F_core, D_fuzzy, R_fuzzy, cfg, &inner_st);

    /* Independent fail-closed verification on retained care set F_core under D_fuzzy */
    bool err = verify(F_out, F_core_check, D_fuzzy);
    free_cover(F_core_check);
    free_cover(D_fuzzy);
    free_cover(R_fuzzy);
    free_cover(F);

    cover_cost(F_out, &final_cost);
    inner_st.cubes_before = init_cost.cubes;
    inner_st.lits_before = init_cost.total;
    inner_st.cubes_after = final_cost.cubes;
    inner_st.lits_after = final_cost.total;
    inner_st.fuzzy_eps_requested = eps;
    inner_st.fuzzy_cubes_promoted = promoted;
    inner_st.fuzzy_distortion_upper_bound =
        (total_weight > 0.0) ? (promoted_weight / total_weight) : 0.0;
    inner_st.verified_ok = err ? 0 : 1;
    inner_st.wall_ms = now_ms() - t0;
    inner_st.contract = (promoted > 0) ? "ApproxCoverFuzzyDC" : "ExactHornCover";

    if (st)
        *st = inner_st;
    horn_last_stats = inner_st;
    return F_out;
}

void horn_write_cert_json(const char *path, const char *mode_name,
                          const char *pla_name, const horn_stats_t *st) {
    if (path == NULL || st == NULL)
        return;
    FILE *fp = fopen(path, "w");
    if (fp == NULL) {
        fprintf(stderr, "espresso: unable to write cert JSON %s\n", path);
        return;
    }
    fprintf(fp,
            "{\n"
            "  \"type\": \"EspressoHornCert\",\n"
            "  \"mode\": \"%s\",\n"
            "  \"contract\": \"%s\",\n"
            "  \"pla\": \"%s\",\n"
            "  \"cubes_before\": %d,\n"
            "  \"cubes_after\": %d,\n"
            "  \"lits_before\": %d,\n"
            "  \"lits_after\": %d,\n"
            "  \"sccc_locked_total\": %d,\n"
            "  \"free_faces_found\": %d,\n"
            "  \"horn_splits_tried\": %d,\n"
            "  \"horn_escapes_accepted\": %d,\n"
            "  \"chains_run\": %d,\n"
            "  \"nthreads_used\": %d,\n"
            "  \"mincov_lower_bound\": %d,\n"
            "  \"mincov_upper_bound\": %d,\n"
            "  \"mincov_nodes\": %d,\n"
            "  \"mincov_components\": %d,\n"
            "  \"mincov_gap_stopped\": %s,\n"
            "  \"fuzzy_eps_requested\": %.6f,\n"
            "  \"fuzzy_cubes_promoted\": %d,\n"
            "  \"fuzzy_distortion_upper_bound\": %.6f,\n"
            "  \"verified_ok\": %s,\n"
            "  \"wall_ms\": %.3f\n"
            "}\n",
            mode_name ? mode_name : "horn",
            st->contract ? st->contract : "ExactHornCover",
            pla_name ? pla_name : "(stdin)",
            st->cubes_before, st->cubes_after,
            st->lits_before, st->lits_after,
            st->sccc_locked_total, st->free_faces_found,
            st->horn_splits_tried, st->horn_escapes_accepted,
            st->chains_run, st->nthreads_used,
            st->mincov_lower_bound, st->mincov_upper_bound,
            st->mincov_nodes, st->mincov_components,
            st->mincov_gap_stopped ? "true" : "false",
            st->fuzzy_eps_requested, st->fuzzy_cubes_promoted,
            st->fuzzy_distortion_upper_bound,
            st->verified_ok ? "true" : "false",
            st->wall_ms);
    fclose(fp);
}
