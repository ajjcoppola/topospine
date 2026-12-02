/*
 *  Module: horn.h
 *  Purpose: Native C Horn retraction (H1/H3/H4), parallel Horn chains,
 *           parallel make_sparse, and fuzzy/epsilon-DC Horn minimization
 *           for TopoSpine / Berkeley Espresso.
 */

#ifndef ESPRESSO_HORN_H
#define ESPRESSO_HORN_H

#include "espresso.h"

typedef struct horn_config_struct {
    int nthreads;           /* worker threads (-j, default 1) */
    int chains;             /* H4 probabilistic chains (-K, default 1) */
    int max_horn_probes;    /* max locked cubes probed per horn_gasp (default 8) */
    int max_pool_cubes;     /* max locked cubes injected in pooled horn_gasp (default 16) */
    double mincov_gap;      /* relative optimality gap for -Dhorn_exact (-g, default 0.0) */
    double fuzzy_eps;       /* fuzzy DC budget ratio (-E, default 0.0 = exact) */
    const char *cert_path;  /* optional JSON certificate output path (-C) */
    int sparse_mode;        /* enable Horn-aware parallel make_sparse */
} horn_config_t;

typedef struct horn_stats_struct {
    int cubes_before;
    int cubes_after;
    int lits_before;
    int lits_after;
    int sccc_locked_total;
    int free_faces_found;
    int horn_splits_tried;
    int horn_escapes_accepted;
    int chains_run;
    int nthreads_used;
    int mincov_lower_bound;
    int mincov_upper_bound;
    int mincov_nodes;
    int mincov_components;
    int mincov_gap_stopped;
    double fuzzy_eps_requested;
    int fuzzy_cubes_promoted;
    double fuzzy_distortion_upper_bound;
    int verified_ok;
    double wall_ms;
    const char *contract;
} horn_stats_t;

extern horn_config_t horn_cfg;
extern horn_stats_t horn_last_stats;

/* Core H3 / H1 bit-packed primitives */
extern int horn_binary_dim(pcube p);
extern bool horn_is_free_face(pcube p, int free_var, int free_val, pcover R, int *blocked_out, int *fixed_out);
extern bool horn_find_free_face(pcube p, pcover R, int *out_var, int *out_val, bool allow_best_boundary);
extern pcover horn_retract_cube(pcube p, int free_var, int free_val);

/* Horn-GASP stall escape & full Horn-Espresso */
extern pcover horn_gasp(pcover F, pcover D, pcover R, cost_t *cost, const horn_config_t *cfg, horn_stats_t *st, unsigned long long *rng);
extern pcover espresso_horn(pcover F, pcover D1, pcover R, const horn_config_t *cfg, horn_stats_t *st);

/* Exact / bounded-gap Horn-mincov entry point */
extern pcover minimize_exact_horn(pcover F, pcover D, pcover R, const horn_config_t *cfg, horn_stats_t *st);

/* Fuzzy-DC Horn entry point (ApproxCoverFuzzyDC) */
extern pcover espresso_horn_fuzzy(pcover F, pcover D1, pcover R, const horn_config_t *cfg, horn_stats_t *st);

/* Parallel make_sparse / mv_reduce */
extern pcover mv_reduce_parallel(pcover F, pcover D, int nthreads);
extern pcover make_sparse_parallel(pcover F, pcover D, pcover R, int nthreads);

/* JSON certificate emitter */
extern void horn_write_cert_json(const char *path, const char *mode_name, const char *pla_name, const horn_stats_t *st);

#endif /* ESPRESSO_HORN_H */
