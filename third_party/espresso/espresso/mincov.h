#ifndef ESPRESSO_MINCOV_H
#define ESPRESSO_MINCOV_H

/* exported */
typedef struct mincov_cert_struct {
    int lower_bound;
    int upper_bound;
    int nodes;
    int components;
    int gap_stopped;
} mincov_cert_t;

extern sm_row *sm_minimum_cover(sm_matrix *A, int *weight, int heuristic, int debug_level);
extern sm_row *sm_minimum_cover_ex(sm_matrix *A, int *weight, int heuristic,
                                   int debug_level, double rel_gap, int nthreads,
                                   mincov_cert_t *cert);

#endif /* ESPRESSO_MINCOV_H */
