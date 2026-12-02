/*
    module: sparse.c

    make_sparse is a last-step cleanup to reduce the total number
    of literals in the cover.

    This is done by reducing the "sparse" variables (using a modified
    version of irredundant rather than reduce), followed by expanding
    the "dense" variables (using modified version of expand).
*/

#include "espresso.h"

pcover make_sparse(pcover F, pcover D, pcover R)
{
    cost_t cost, best_cost;

    cover_cost(F, &best_cost);

    do {
        EXECUTE(F = mv_reduce(F, D), MV_REDUCE_TIME, F, cost);
        if (cost.total == best_cost.total)
            break;
        copy_cost(&cost, &best_cost);

        EXECUTE(F = expand(F, R, TRUE), RAISE_IN_TIME, F, cost);
        if (cost.total == best_cost.total)
            break;
        copy_cost(&cost, &best_cost);
    } while (force_irredundant);

    return F;
}

/*
    mv_reduce -- perform an "optimal" reduction of the variables which
    we desire to be sparse

    This could be done using "reduce" and then saving just the desired
    part of the reduction.  Instead, this version uses IRRED to find
    which cubes of an output are redundant.  Note that this gets around
    the cube-ordering problem.

    In normal use, it is expected that the cover is irredundant and
    hence no cubes will be reduced to the empty cube (however, this is
    checked for and such cubes will be deleted)
*/

pcover mv_reduce(pcover F, pcover D)
{
    register int i, var;
    register pcube p, p1, last;
    int index;
    pcover F1, D1;
    pcube *F_cube_table;

    /* loop for each multiple-valued variable */
    for (var = 0; var < cube.num_vars; var++) {
        if (cube.sparse[var]) {
            /* loop for each part of the variable */
            for (i = cube.first_part[var]; i <= cube.last_part[var]; i++) {
                /* remember mapping of F1 cubes back to F cubes */
                F_cube_table = ALLOC(pcube, F->count);

                /* 'cofactor' against part #i of variable #var */
                F1 = new_cover(F->count);
                foreach_set(F, last, p) {
                    if (is_in_set(p, i)) {
                        F_cube_table[F1->count] = p;
                        p1 = GETSET(F1, F1->count++);
                        (void)set_diff(p1, p, cube.var_mask[var]);
                        set_insert(p1, i);
                    }
                }

                /* 'cofactor' against part #i of variable #var */
                /* not really necessary -- just more efficient ? */
                D1 = new_cover(D->count);
                foreach_set(D, last, p) {
                    if (is_in_set(p, i)) {
                        p1 = GETSET(D1, D1->count++);
                        (void)set_diff(p1, p, cube.var_mask[var]);
                        set_insert(p1, i);
                    }
                }

                mark_irredundant(F1, D1);

                /* now remove part i from cubes which are redundant */
                index = 0;
                foreach_set(F1, last, p1) {
                    if (!TESTP(p1, ACTIVE)) {
                        p = F_cube_table[index];

                        /*   don't reduce a variable which is full
                         *   (unless it is the output variable)
                         */
                        if (var == cube.num_vars - 1 ||
                            !setp_implies(cube.var_mask[var], p)) {
                            set_remove(p, i);
                        }
                        RESET(p, PRIME);
                    }
                    index++;
                }

                free_cover(F1);
                free_cover(D1);
                FREE(F_cube_table);
            }
        }
    }

    /* Check if any cubes disappeared */
    (void)sf_active(F);
    for (var = 0; var < cube.num_vars; var++) {
        if (cube.sparse[var]) {
            foreach_active_set(F, last, p) {
                if (setp_disjoint(p, cube.var_mask[var])) {
                    RESET(p, ACTIVE);
                    F->active_count--;
                }
            }
        }
    }

    if (F->count != F->active_count) {
        F = sf_inactive(F);
    }
    return F;
}

/* -------------------------------------------------------------------------
 * Parallel make_sparse / mv_reduce (Sparse-Espresso, bit-identical to serial)
 *
 * Each sparse output part i builds (F1, D1) from a read-only snapshot of F
 * and runs mark_irredundant(F1, D1) independently in its own TLS context.
 * The main thread then applies set_remove(p, i) sequentially in deterministic
 * part order i = first_part .. last_part.
 * ------------------------------------------------------------------------- */
#include <pthread.h>
#include "horn.h"

typedef struct {
    const struct cube_struct *cube_src;
    pcover F_snap;
    pcover D_snap;
    int var;
    int first_part;
    int n_parts;
    int nthreads;
    int worker_id;
    unsigned char **kill_masks; /* kill_masks[part_offset][cube_idx] */
} mv_reduce_job_t;

static void *mv_reduce_worker(void *arg) {
    mv_reduce_job_t *job = (mv_reduce_job_t *)arg;
    esp_tls_clone_cube_from(job->cube_src);

    int var = job->var;
    int fcount = job->F_snap->count;
    int p_off;
    for (p_off = job->worker_id; p_off < job->n_parts; p_off += job->nthreads) {
        int i = job->first_part + p_off;
        int *idx_map = ALLOC(int, fcount > 0 ? fcount : 1);
        pcover F1 = new_cover(fcount);
        pcube p, p1, last;
        int cidx = 0;

        foreach_set(job->F_snap, last, p) {
            if (is_in_set(p, i)) {
                idx_map[F1->count] = cidx;
                p1 = GETSET(F1, F1->count++);
                (void)set_diff(p1, p, cube.var_mask[var]);
                set_insert(p1, i);
            }
            cidx++;
        }

        if (F1->count > 0) {
            pcover D1 = new_cover(job->D_snap->count);
            foreach_set(job->D_snap, last, p) {
                if (is_in_set(p, i)) {
                    p1 = GETSET(D1, D1->count++);
                    (void)set_diff(p1, p, cube.var_mask[var]);
                    set_insert(p1, i);
                }
            }

            mark_irredundant(F1, D1);

            unsigned char *km = job->kill_masks[p_off];
            int k = 0;
            foreach_set(F1, last, p1) {
                if (!TESTP(p1, ACTIVE)) {
                    km[idx_map[k]] = 1;
                }
                k++;
            }
            free_cover(D1);
        }
        free_cover(F1);
        FREE(idx_map);
    }

    esp_tls_free_worker_cube();
    return NULL;
}

pcover mv_reduce_parallel(pcover F, pcover D, int nthreads)
{
    int var, p_off, i, cidx;
    pcube p, last;

    if (nthreads <= 1) {
        return mv_reduce(F, D);
    }

    struct cube_struct cube_snapshot = cube;
    for (var = 0; var < cube.num_vars; var++) {
        if (!cube.sparse[var])
            continue;
        int first_p = cube.first_part[var];
        int last_p = cube.last_part[var];
        int n_parts = last_p - first_p + 1;
        if (F->count == 0) {
            continue;
        }
        if (n_parts < 2) {
            /* Single-part sparse variable: run inline */
            int i_only = first_p;
            pcube *F_cube_table = ALLOC(pcube, F->count);
            pcover F1 = new_cover(F->count);
            pcube p1;
            foreach_set(F, last, p) {
                if (is_in_set(p, i_only)) {
                    F_cube_table[F1->count] = p;
                    p1 = GETSET(F1, F1->count++);
                    (void)set_diff(p1, p, cube.var_mask[var]);
                    set_insert(p1, i_only);
                }
            }
            pcover D1 = new_cover(D->count);
            foreach_set(D, last, p) {
                if (is_in_set(p, i_only)) {
                    p1 = GETSET(D1, D1->count++);
                    (void)set_diff(p1, p, cube.var_mask[var]);
                    set_insert(p1, i_only);
                }
            }
            mark_irredundant(F1, D1);
            int idx_s = 0;
            foreach_set(F1, last, p1) {
                if (!TESTP(p1, ACTIVE)) {
                    p = F_cube_table[idx_s];
                    if (var == cube.num_vars - 1 || !setp_implies(cube.var_mask[var], p))
                        set_remove(p, i_only);
                    RESET(p, PRIME);
                }
                idx_s++;
            }
            free_cover(F1);
            free_cover(D1);
            FREE(F_cube_table);
            continue;
        }
        int nw = nthreads < n_parts ? nthreads : n_parts;
        unsigned char **kill_masks = ALLOC(unsigned char *, n_parts);
        for (p_off = 0; p_off < n_parts; p_off++) {
            kill_masks[p_off] = ALLOC(unsigned char, F->count);
            memset(kill_masks[p_off], 0, (size_t)F->count);
        }

        mv_reduce_job_t *jobs = ALLOC(mv_reduce_job_t, nw);
        pthread_t *tids = ALLOC(pthread_t, nw);
        int w;
        for (w = 0; w < nw; w++) {
            jobs[w].cube_src = &cube_snapshot;
            jobs[w].F_snap = F;
            jobs[w].D_snap = D;
            jobs[w].var = var;
            jobs[w].first_part = first_p;
            jobs[w].n_parts = n_parts;
            jobs[w].nthreads = nw;
            jobs[w].worker_id = w;
            jobs[w].kill_masks = kill_masks;
            pthread_create(&tids[w], NULL, mv_reduce_worker, &jobs[w]);
        }
        for (w = 0; w < nw; w++) {
            pthread_join(tids[w], NULL);
        }
        FREE(tids);
        FREE(jobs);

        /* Deterministic merge in exact part order */
        for (p_off = 0; p_off < n_parts; p_off++) {
            i = first_p + p_off;
            unsigned char *km = kill_masks[p_off];
            for (cidx = 0; cidx < F->count; cidx++) {
                if (km[cidx]) {
                    p = GETSET(F, cidx);
                    if (var == cube.num_vars - 1 ||
                        !setp_implies(cube.var_mask[var], p)) {
                        set_remove(p, i);
                    }
                    RESET(p, PRIME);
                }
            }
            FREE(km);
        }
        FREE(kill_masks);
    }

    (void)sf_active(F);
    for (var = 0; var < cube.num_vars; var++) {
        if (cube.sparse[var]) {
            foreach_active_set(F, last, p) {
                if (setp_disjoint(p, cube.var_mask[var])) {
                    RESET(p, ACTIVE);
                    F->active_count--;
                }
            }
        }
    }
    if (F->count != F->active_count) {
        F = sf_inactive(F);
    }
    return F;
}

pcover make_sparse_parallel(pcover F, pcover D, pcover R, int nthreads)
{
    cost_t cost, best_cost;

    if (nthreads <= 1) {
        return make_sparse(F, D, R);
    }

    cover_cost(F, &best_cost);
    do {
        EXECUTE(F = mv_reduce_parallel(F, D, nthreads), MV_REDUCE_TIME, F, cost);
        if (cost.total == best_cost.total)
            break;
        copy_cost(&cost, &best_cost);

        EXECUTE(F = expand(F, R, TRUE), RAISE_IN_TIME, F, cost);
        if (cost.total == best_cost.total)
            break;
        copy_cost(&cost, &best_cost);
    } while (force_irredundant);

    return F;
}
