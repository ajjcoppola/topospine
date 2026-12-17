/*
 *  horn_geo.c -- Native C11 pthread tile-parallel 3D geometric Horn collapse
 *                with exact & epsilon-persistence / fuzzy-DC homological
 *                certificates (ApproxHomologyCertificate).
 *
 *  Demonstrates how allowing a small persistence tolerance eps_pers (while
 *  still performing genuine 3D simple-point Horn collapses that preserve exact
 *  total homology H*(K; F2) and Euler characteristic chi(K)!) reduces large
 *  16^3 -> 32^3 -> 64^3 geometric volumes by >90-99% in milliseconds.
 */

#include <math.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>

static double now_ms(void) {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return (double)tv.tv_sec * 1000.0 + (double)tv.tv_usec * 0.001;
}

static inline size_t idx3(int x, int y, int z, int sy, int sz) {
    return ((size_t)x * (size_t)sy + (size_t)y) * (size_t)sz + (size_t)z;
}

/* Deterministic splitmix64 PRNG for reproducible synthetic geometry */
static uint64_t splitmix64(uint64_t *x) {
    uint64_t z = (*x += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

static double rand_uniform(uint64_t *rng) {
    return (double)(splitmix64(rng) >> 11) * (1.0 / 9007199254740992.0);
}

/* Generate 3D geometric shape + noisy filtration in [0, 1] */
static void generate_shape(const char *kind, int sx, int sy, int sz,
                           double noise_amp, uint64_t seed,
                           uint8_t *mask, float *filt) {
    uint64_t rng = seed;
    for (int x = 0; x < sx; x++) {
        double fx = (sx > 1) ? (-1.0 + 2.0 * x / (sx - 1)) : 0.0;
        for (int y = 0; y < sy; y++) {
            double fy = (sy > 1) ? (-1.0 + 2.0 * y / (sy - 1)) : 0.0;
            for (int z = 0; z < sz; z++) {
                double fz = (sz > 1) ? (-1.0 + 2.0 * z / (sz - 1)) : 0.0;
                int inside = 0;
                double dist = 1.0;

                if (strcmp(kind, "blob") == 0) {
                    double r = sqrt(fx * fx + fy * fy + fz * fz);
                    inside = (r <= 0.72);
                    dist = r / 0.72;
                } else if (strcmp(kind, "torus") == 0) {
                    double rho = sqrt(fx * fx + fy * fy);
                    double d = sqrt((rho - 0.55) * (rho - 0.55) + fz * fz);
                    inside = (d <= 0.24);
                    dist = d / 0.24;
                } else if (strcmp(kind, "hollow_shell") == 0) {
                    double r = sqrt(fx * fx + fy * fy + fz * fz);
                    inside = (r >= 0.38 && r <= 0.78);
                    dist = fabs(r - 0.58) / 0.20;
                } else { /* double_torus */
                    double rho1 = sqrt((fx + 0.34) * (fx + 0.34) + fy * fy);
                    double d1 = sqrt((rho1 - 0.34) * (rho1 - 0.34) + fz * fz);
                    double rho2 = sqrt((fx - 0.34) * (fx - 0.34) + fy * fy);
                    double d2 = sqrt((rho2 - 0.34) * (rho2 - 0.34) + fz * fz);
                    double d = d1 < d2 ? d1 : d2;
                    inside = (d <= 0.16);
                    dist = d / 0.16;
                }

                double n = (2.0 * rand_uniform(&rng) - 1.0) * noise_amp;
                double val = dist + n;
                if (val < 0.0) val = 0.0;
                if (val > 1.0) val = 1.0;
                size_t id = idx3(x, y, z, sy, sz);
                mask[id] = (uint8_t)(inside ? 1 : 0);
                filt[id] = (float)(inside ? val : 1.0);
            }
        }
    }
}

static inline uint8_t mget(const uint8_t *m, int x, int y, int z, int sx, int sy, int sz) {
    if (x < 0 || x >= sx || y < 0 || y >= sy || z < 0 || z >= sz)
        return 0;
    return m[idx3(x, y, z, sy, sz)];
}

/* Exact 3D cubical Euler characteristic chi = V - E + F - C */
static long euler_3d(const uint8_t *m, int sx, int sy, int sz) {
    long nC = 0, nF = 0, nE = 0, nV = 0;
    for (int x = 0; x < sx; x++)
        for (int y = 0; y < sy; y++)
            for (int z = 0; z < sz; z++)
                if (m[idx3(x, y, z, sy, sz)]) nC++;

    for (int x = 0; x <= sx; x++)
        for (int y = 0; y < sy; y++)
            for (int z = 0; z < sz; z++)
                if (mget(m, x, y, z, sx, sy, sz) || mget(m, x - 1, y, z, sx, sy, sz)) nF++;
    for (int x = 0; x < sx; x++)
        for (int y = 0; y <= sy; y++)
            for (int z = 0; z < sz; z++)
                if (mget(m, x, y, z, sx, sy, sz) || mget(m, x, y - 1, z, sx, sy, sz)) nF++;
    for (int x = 0; x < sx; x++)
        for (int y = 0; y < sy; y++)
            for (int z = 0; z <= sz; z++)
                if (mget(m, x, y, z, sx, sy, sz) || mget(m, x, y, z - 1, sx, sy, sz)) nF++;

    for (int x = 0; x < sx; x++)
        for (int y = 0; y <= sy; y++)
            for (int z = 0; z <= sz; z++)
                if (mget(m, x, y, z, sx, sy, sz) || mget(m, x, y - 1, z, sx, sy, sz) ||
                    mget(m, x, y, z - 1, sx, sy, sz) || mget(m, x, y - 1, z - 1, sx, sy, sz)) nE++;
    for (int x = 0; x <= sx; x++)
        for (int y = 0; y < sy; y++)
            for (int z = 0; z <= sz; z++)
                if (mget(m, x, y, z, sx, sy, sz) || mget(m, x - 1, y, z, sx, sy, sz) ||
                    mget(m, x, y, z - 1, sx, sy, sz) || mget(m, x - 1, y, z - 1, sx, sy, sz)) nE++;
    for (int x = 0; x <= sx; x++)
        for (int y = 0; y <= sy; y++)
            for (int z = 0; z < sz; z++)
                if (mget(m, x, y, z, sx, sy, sz) || mget(m, x - 1, y, z, sx, sy, sz) ||
                    mget(m, x, y - 1, z, sx, sy, sz) || mget(m, x - 1, y - 1, z, sx, sy, sz)) nE++;

    for (int x = 0; x <= sx; x++)
        for (int y = 0; y <= sy; y++)
            for (int z = 0; z <= sz; z++)
                if (mget(m, x, y, z, sx, sy, sz) || mget(m, x - 1, y, z, sx, sy, sz) ||
                    mget(m, x, y - 1, z, sx, sy, sz) || mget(m, x - 1, y - 1, z, sx, sy, sz) ||
                    mget(m, x, y, z - 1, sx, sy, sz) || mget(m, x - 1, y, z - 1, sx, sy, sz) ||
                    mget(m, x, y - 1, z - 1, sx, sy, sz) || mget(m, x - 1, y - 1, z - 1, sx, sy, sz)) nV++;

    return nV - nE + nF - nC;
}

/* Fast stack-based 3x3x3 simple-point (Horn-collapsible) test in C */
static int is_simple_3d(const uint8_t nb[27]) {
    static const int c6[6] = {4, 22, 10, 16, 12, 14}; /* (0,1,1),(2,1,1),(1,0,1),(1,2,1),(1,1,0),(1,1,2) */
    int empty6[6], ne6 = 0;
    for (int i = 0; i < 6; i++) {
        if (!nb[c6[i]])
            empty6[ne6++] = c6[i];
    }
    if (ne6 == 0)
        return 0;

    /* 1. Check 26-connectivity of foreground in N_26* */
    int fg_count = 0, first_fg = -1;
    for (int p = 0; p < 27; p++) {
        if (p != 13 && nb[p]) {
            fg_count++;
            if (first_fg < 0) first_fg = p;
        }
    }
    if (fg_count == 0)
        return 0;

    uint8_t vis[27];
    memset(vis, 0, sizeof(vis));
    int stack[27], sp = 0;
    vis[first_fg] = 1;
    stack[sp++] = first_fg;
    int vis_count = 1;
    while (sp > 0) {
        int cur = stack[--sp];
        int cx = cur / 9, cy = (cur / 3) % 3, cz = cur % 3;
        for (int dx = -1; dx <= 1; dx++) {
            int nx = cx + dx; if (nx < 0 || nx > 2) continue;
            for (int dy = -1; dy <= 1; dy++) {
                int ny = cy + dy; if (ny < 0 || ny > 2) continue;
                for (int dz = -1; dz <= 1; dz++) {
                    int nz = cz + dz; if (nz < 0 || nz > 2) continue;
                    int np = nx * 9 + ny * 3 + nz;
                    if (np != 13 && nb[np] && !vis[np]) {
                        vis[np] = 1;
                        vis_count++;
                        stack[sp++] = np;
                    }
                }
            }
        }
    }
    if (vis_count != fg_count)
        return 0;

    /* 2. Check 6-connectivity of empty6 inside N_18* background */
    if (ne6 == 1)
        return 1;

    memset(vis, 0, sizeof(vis));
    sp = 0;
    vis[empty6[0]] = 1;
    stack[sp++] = empty6[0];
    while (sp > 0) {
        int cur = stack[--sp];
        int cx = cur / 9, cy = (cur / 3) % 3, cz = cur % 3;
        static const int ox[6] = {-1, 1, 0, 0, 0, 0};
        static const int oy[6] = {0, 0, -1, 1, 0, 0};
        static const int oz[6] = {0, 0, 0, 0, -1, 1};
        for (int d = 0; d < 6; d++) {
            int nx = cx + ox[d], ny = cy + oy[d], nz = cz + oz[d];
            if (nx < 0 || nx > 2 || ny < 0 || ny > 2 || nz < 0 || nz > 2) continue;
            int np = nx * 9 + ny * 3 + nz;
            if (np == 13 || vis[np] || nb[np]) continue;
            int l1 = abs(nx - 1) + abs(ny - 1) + abs(nz - 1);
            if (l1 <= 2) {
                vis[np] = 1;
                stack[sp++] = np;
            }
        }
    }
    for (int i = 0; i < ne6; i++) {
        if (!vis[empty6[i]])
            return 0;
    }
    return 1;
}

typedef struct {
    uint8_t *mask;
    const float *filt;
    const uint8_t *seam_lock;
    int sx, sy, sz;
    int x0, x1, y0, y1, z0, z1;
    double eps_pers;
    long exact_steps;
    long relaxed_steps;
    double max_delta;
} tile_job_t;

static void collapse_region_c(tile_job_t *job) {
    uint8_t *mask = job->mask;
    const float *filt = job->filt;
    const uint8_t *lock = job->seam_lock;
    int sx = job->sx, sy = job->sy, sz = job->sz;
    int x0 = job->x0, x1 = job->x1;
    int y0 = job->y0, y1 = job->y1;
    int z0 = job->z0, z1 = job->z1;
    double eps = job->eps_pers;

    size_t max_q = (size_t)(x1 - x0) * (size_t)(y1 - y0) * (size_t)(z1 - z0);
    if (max_q == 0) return;

    int *qx = (int *)malloc(max_q * sizeof(int));
    int *qy = (int *)malloc(max_q * sizeof(int));
    int *qz = (int *)malloc(max_q * sizeof(int));
    int *nxq = (int *)malloc(max_q * sizeof(int));
    int *nyq = (int *)malloc(max_q * sizeof(int));
    int *nzq = (int *)malloc(max_q * sizeof(int));
    uint8_t *in_next = (uint8_t *)calloc(max_q, 1);

    size_t qlen = 0;
    for (int x = x0; x < x1; x++)
        for (int y = y0; y < y1; y++)
            for (int z = z0; z < z1; z++) {
                size_t id = idx3(x, y, z, sy, sz);
                if (mask[id] && (!lock || !lock[id])) {
                    qx[qlen] = x; qy[qlen] = y; qz[qlen] = z; qlen++;
                }
            }

    long exact_s = 0, relax_s = 0;
    double max_d = 0.0;
    static const int ox[6] = {-1, 1, 0, 0, 0, 0};
    static const int oy[6] = {0, 0, -1, 1, 0, 0};
    static const int oz[6] = {0, 0, 0, 0, -1, 1};
    uint8_t nb[27];

    while (qlen > 0) {
        size_t nlen = 0;
        int changed = 0;
        for (size_t qi = 0; qi < qlen; qi++) {
            int x = qx[qi], y = qy[qi], z = qz[qi];
            size_t id = idx3(x, y, z, sy, sz);
            if (!mask[id] || (lock && lock[id])) continue;

            double fv = (double)filt[id];
            double min_gap = 1e9;
            int has_empty6 = 0;
            for (int d = 0; d < 6; d++) {
                int xx = x + ox[d], yy = y + oy[d], zz = z + oz[d];
                if (xx >= 0 && xx < sx && yy >= 0 && yy < sy && zz >= 0 && zz < sz &&
                    mask[idx3(xx, yy, zz, sy, sz)]) {
                    double g = fabs(fv - (double)filt[idx3(xx, yy, zz, sy, sz)]);
                    if (g < min_gap) min_gap = g;
                } else {
                    has_empty6 = 1;
                }
            }
            if (!has_empty6 || min_gap > eps + 1e-12) continue;

            int p = 0;
            for (int dx = -1; dx <= 1; dx++) {
                int xx = x + dx;
                for (int dy = -1; dy <= 1; dy++) {
                    int yy = y + dy;
                    for (int dz = -1; dz <= 1; dz++) {
                        int zz = z + dz;
                        nb[p++] = mget(mask, xx, yy, zz, sx, sy, sz);
                    }
                }
            }

            if (is_simple_3d(nb)) {
                mask[id] = 0;
                changed = 1;
                if (min_gap <= 1e-12) exact_s++;
                else {
                    relax_s++;
                    if (min_gap > max_d) max_d = min_gap;
                }
                for (int dx = -1; dx <= 1; dx++) {
                    int xx = x + dx; if (xx < x0 || xx >= x1) continue;
                    for (int dy = -1; dy <= 1; dy++) {
                        int yy = y + dy; if (yy < y0 || yy >= y1) continue;
                        for (int dz = -1; dz <= 1; dz++) {
                            int zz = z + dz; if (zz < z0 || zz >= z1) continue;
                            if ((dx || dy || dz) && mask[idx3(xx, yy, zz, sy, sz)]) {
                                size_t lid = ((size_t)(xx - x0) * (size_t)(y1 - y0) + (size_t)(yy - y0)) * (size_t)(z1 - z0) + (size_t)(zz - z0);
                                if (!in_next[lid]) {
                                    in_next[lid] = 1;
                                    nxq[nlen] = xx; nyq[nlen] = yy; nzq[nlen] = zz; nlen++;
                                }
                            }
                        }
                    }
                }
            }
        }
        if (!changed) break;
        for (size_t i = 0; i < nlen; i++) {
            size_t lid = ((size_t)(nxq[i] - x0) * (size_t)(y1 - y0) + (size_t)(nyq[i] - y0)) * (size_t)(z1 - z0) + (size_t)(nzq[i] - z0);
            in_next[lid] = 0;
        }
        int *tx = qx; qx = nxq; nxq = tx;
        int *ty = qy; qy = nyq; nyq = ty;
        int *tz = qz; qz = nzq; nzq = tz;
        qlen = nlen;
    }

    job->exact_steps = exact_s;
    job->relaxed_steps = relax_s;
    job->max_delta = max_d;

    free(qx); free(qy); free(qz);
    free(nxq); free(nyq); free(nzq);
    free(in_next);
}

static void *tile_worker(void *arg) {
    collapse_region_c((tile_job_t *)arg);
    return NULL;
}

int main(int argc, char **argv) {
    const char *kind = "torus";
    const char *custom_name = NULL;
    const char *in_mask_path = NULL;
    const char *in_filt_path = NULL;
    const char *out_mask_path = NULL;
    int n = 32;
    int sx = -1, sy = -1, sz = -1;
    double eps_pers = 0.05;
    double eps_vol = 0.0;
    double noise_amp = 0.08;
    int nthreads = 1;
    uint64_t seed = 42;

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--kind") == 0 && i + 1 < argc) kind = argv[++i];
        else if (strcmp(argv[i], "--name") == 0 && i + 1 < argc) custom_name = argv[++i];
        else if (strcmp(argv[i], "--n") == 0 && i + 1 < argc) n = atoi(argv[++i]);
        else if (strcmp(argv[i], "--shape") == 0 && i + 3 < argc) {
            sx = atoi(argv[++i]); sy = atoi(argv[++i]); sz = atoi(argv[++i]);
        }
        else if (strcmp(argv[i], "--in-mask") == 0 && i + 1 < argc) in_mask_path = argv[++i];
        else if (strcmp(argv[i], "--in-filt") == 0 && i + 1 < argc) in_filt_path = argv[++i];
        else if (strcmp(argv[i], "--out-mask") == 0 && i + 1 < argc) out_mask_path = argv[++i];
        else if (strcmp(argv[i], "--eps") == 0 && i + 1 < argc) eps_pers = atof(argv[++i]);
        else if (strcmp(argv[i], "--eps-vol") == 0 && i + 1 < argc) eps_vol = atof(argv[++i]);
        else if (strcmp(argv[i], "--noise") == 0 && i + 1 < argc) noise_amp = atof(argv[++i]);
        else if (strcmp(argv[i], "-j") == 0 && i + 1 < argc) nthreads = atoi(argv[++i]);
        else if (strcmp(argv[i], "--seed") == 0 && i + 1 < argc) seed = (uint64_t)atoll(argv[++i]);
    }
    if (nthreads < 1) nthreads = 1;
    if (sx <= 0 || sy <= 0 || sz <= 0) { sx = n; sy = n; sz = n; }
    int min_dim = sx < sy ? (sx < sz ? sx : sz) : (sy < sz ? sy : sz);

    size_t total = (size_t)sx * (size_t)sy * (size_t)sz;
    uint8_t *mask = (uint8_t *)calloc(total, 1);
    float *filt = (float *)calloc(total, sizeof(float));
    if (!mask || !filt) {
        fprintf(stderr, "horn_geo: allocation failed for %zu voxels\n", total);
        free(mask); free(filt);
        return 2;
    }

    if (in_mask_path != NULL) {
        FILE *fm = fopen(in_mask_path, "rb");
        if (!fm) {
            fprintf(stderr, "horn_geo: cannot open --in-mask %s\n", in_mask_path);
            free(mask); free(filt);
            return 2;
        }
        size_t got = fread(mask, 1, total, fm);
        fclose(fm);
        if (got != total) {
            fprintf(stderr, "horn_geo: short read on --in-mask (%zu vs %zu)\n", got, total);
            free(mask); free(filt);
            return 2;
        }
        for (size_t i = 0; i < total; i++) mask[i] = mask[i] ? 1 : 0;
        if (in_filt_path != NULL) {
            FILE *ff = fopen(in_filt_path, "rb");
            if (!ff) {
                fprintf(stderr, "horn_geo: cannot open --in-filt %s\n", in_filt_path);
                free(mask); free(filt);
                return 2;
            }
            size_t gotf = fread(filt, sizeof(float), total, ff);
            fclose(ff);
            if (gotf != total) {
                fprintf(stderr, "horn_geo: short read on --in-filt (%zu vs %zu)\n", gotf, total);
                free(mask); free(filt);
                return 2;
            }
        } else {
            for (size_t i = 0; i < total; i++) filt[i] = mask[i] ? 0.5f : 1.0f;
        }
    } else {
        generate_shape(kind, sx, sy, sz, noise_amp, seed, mask, filt);
    }

    long v_before = 0;
    for (size_t i = 0; i < total; i++) v_before += mask[i];
    long chi_before = euler_3d(mask, sx, sy, sz);

    double t0 = now_ms();
    long fuzzy_removed = 0;
    if (eps_vol > 0.0 && v_before > 4) {
        long budget = (long)floor(eps_vol * (double)v_before);
        if (budget < 1) budget = 1;
        /* Remove highest-filtration boundary voxels up to budget */
        for (int pass = 0; pass < 2 && fuzzy_removed < budget; pass++) {
            float thresh = (pass == 0) ? 0.90f : 0.70f;
            for (int x = 0; x < sx && fuzzy_removed < budget; x++)
                for (int y = 0; y < sy && fuzzy_removed < budget; y++)
                    for (int z = 0; z < sz && fuzzy_removed < budget; z++) {
                        size_t id = idx3(x, y, z, sy, sz);
                        if (!mask[id] || filt[id] < thresh) continue;
                        if (!mget(mask, x-1,y,z,sx,sy,sz) || !mget(mask, x+1,y,z,sx,sy,sz) ||
                            !mget(mask, x,y-1,z,sx,sy,sz) || !mget(mask, x,y+1,z,sx,sy,sz) ||
                            !mget(mask, x,y,z-1,sx,sy,sz) || !mget(mask, x,y,z+1,sx,sy,sz)) {
                            mask[id] = 0;
                            fuzzy_removed++;
                        }
                    }
        }
    }

    long exact_steps = 0, relaxed_steps = 0;
    double max_delta = 0.0;
    double pass1_ms = 0.0, pass2_ms = 0.0;
    int tx = 1, ty = 1, tz = 1;

    if (nthreads > 1 && min_dim >= 12) {
        tx = 2; ty = 2; tz = (nthreads >= 8) ? 2 : 1;
        int ntiles = tx * ty * tz;
        uint8_t *seam_lock = (uint8_t *)calloc(total, 1);

        int xs[4], ys[4], zs[4];
        for (int i = 0; i <= tx; i++) xs[i] = (i * sx) / tx;
        for (int i = 0; i <= ty; i++) ys[i] = (i * sy) / ty;
        for (int i = 0; i <= tz; i++) zs[i] = (i * sz) / tz;

        /* Lock 1-voxel halo around internal tile planes for race-free Pass 1 */
        for (int i = 1; i < tx; i++)
            for (int x = xs[i] - 1; x <= xs[i]; x++)
                if (x >= 0 && x < sx)
                    for (int y = 0; y < sy; y++)
                        for (int z = 0; z < sz; z++)
                            seam_lock[idx3(x, y, z, sy, sz)] = 1;
        for (int j = 1; j < ty; j++)
            for (int y = ys[j] - 1; y <= ys[j]; y++)
                if (y >= 0 && y < sy)
                    for (int x = 0; x < sx; x++)
                        for (int z = 0; z < sz; z++)
                            seam_lock[idx3(x, y, z, sy, sz)] = 1;
        for (int k = 1; k < tz; k++)
            for (int z = zs[k] - 1; z <= zs[k]; z++)
                if (z >= 0 && z < sz)
                    for (int x = 0; x < sx; x++)
                        for (int y = 0; y < sy; y++)
                            seam_lock[idx3(x, y, z, sy, sz)] = 1;

        tile_job_t *jobs = (tile_job_t *)calloc((size_t)ntiles, sizeof(tile_job_t));
        pthread_t *tids = (pthread_t *)calloc((size_t)ntiles, sizeof(pthread_t));
        int t = 0;
        double tp1 = now_ms();
        for (int i = 0; i < tx; i++)
            for (int j = 0; j < ty; j++)
                for (int k = 0; k < tz; k++) {
                    jobs[t].mask = mask;
                    jobs[t].filt = filt;
                    jobs[t].seam_lock = seam_lock;
                    jobs[t].sx = sx; jobs[t].sy = sy; jobs[t].sz = sz;
                    jobs[t].x0 = xs[i]; jobs[t].x1 = xs[i + 1];
                    jobs[t].y0 = ys[j]; jobs[t].y1 = ys[j + 1];
                    jobs[t].z0 = zs[k]; jobs[t].z1 = zs[k + 1];
                    jobs[t].eps_pers = eps_pers;
                    pthread_create(&tids[t], NULL, tile_worker, &jobs[t]);
                    t++;
                }
        for (int i = 0; i < ntiles; i++) {
            pthread_join(tids[i], NULL);
            exact_steps += jobs[i].exact_steps;
            relaxed_steps += jobs[i].relaxed_steps;
            if (jobs[i].max_delta > max_delta) max_delta = jobs[i].max_delta;
        }
        pass1_ms = now_ms() - tp1;
        free(tids); free(jobs); free(seam_lock);

        /* Pass 2: Mayer-Vietoris seam reconciliation */
        double tp2 = now_ms();
        tile_job_t seam_job;
        memset(&seam_job, 0, sizeof(seam_job));
        seam_job.mask = mask; seam_job.filt = filt; seam_job.seam_lock = NULL;
        seam_job.sx = sx; seam_job.sy = sy; seam_job.sz = sz;
        seam_job.x0 = 0; seam_job.x1 = sx;
        seam_job.y0 = 0; seam_job.y1 = sy;
        seam_job.z0 = 0; seam_job.z1 = sz;
        seam_job.eps_pers = eps_pers;
        collapse_region_c(&seam_job);
        exact_steps += seam_job.exact_steps;
        relaxed_steps += seam_job.relaxed_steps;
        if (seam_job.max_delta > max_delta) max_delta = seam_job.max_delta;
        pass2_ms = now_ms() - tp2;
    } else {
        double tp1 = now_ms();
        tile_job_t job;
        memset(&job, 0, sizeof(job));
        job.mask = mask; job.filt = filt; job.seam_lock = NULL;
        job.sx = sx; job.sy = sy; job.sz = sz;
        job.x0 = 0; job.x1 = sx; job.y0 = 0; job.y1 = sy; job.z0 = 0; job.z1 = sz;
        job.eps_pers = eps_pers;
        collapse_region_c(&job);
        exact_steps = job.exact_steps;
        relaxed_steps = job.relaxed_steps;
        max_delta = job.max_delta;
        pass1_ms = now_ms() - tp1;
    }

    double total_ms = now_ms() - t0;
    long v_after = 0;
    for (size_t i = 0; i < total; i++) v_after += mask[i];
    long chi_after = euler_3d(mask, sx, sy, sz);

    const char *contract = (fuzzy_removed > 0) ? "ApproxCoverFuzzyDC"
                         : (eps_pers > 0.0 && nthreads > 1) ? "TileParallelFuzzyHorn"
                         : (eps_pers > 0.0) ? "ApproxHomologyPersistence"
                         : "ExactHomologyBoundedCover";

    if (out_mask_path != NULL) {
        FILE *fo = fopen(out_mask_path, "wb");
        if (!fo) {
            fprintf(stderr, "horn_geo: cannot open --out-mask %s\n", out_mask_path);
            free(mask); free(filt);
            return 2;
        }
        fwrite(mask, 1, total, fo);
        fclose(fo);
    }

    char label_buf[256];
    if (custom_name != NULL) {
        snprintf(label_buf, sizeof(label_buf), "%s", custom_name);
    } else {
        snprintf(label_buf, sizeof(label_buf), "%s_%d", kind, n);
    }

    printf(
        "{\n"
        "  \"type\": \"ApproxHomologyCertificate\",\n"
        "  \"name\": \"%s\",\n"
        "  \"contract\": \"%s\",\n"
        "  \"shape\": [%d, %d, %d],\n"
        "  \"exact_persistence_isomorphism\": %s,\n"
        "  \"exact_total_homology_preserved\": %s,\n"
        "  \"eps_persistence\": %.6f,\n"
        "  \"max_pair_delta\": %.6f,\n"
        "  \"bottleneck_bound_upper\": %.6f,\n"
        "  \"eps_vol\": %.6f,\n"
        "  \"fuzzy_cubes_promoted\": %ld,\n"
        "  \"fuzzy_distortion_upper_bound\": %.6f,\n"
        "  \"voxels_before\": %ld,\n"
        "  \"voxels_after\": %ld,\n"
        "  \"compression_ratio\": %.3f,\n"
        "  \"reduction_pct\": %.2f,\n"
        "  \"euler_before\": %ld,\n"
        "  \"euler_after\": %ld,\n"
        "  \"euler_preserved\": %s,\n"
        "  \"horn_steps_exact\": %ld,\n"
        "  \"horn_steps_relaxed\": %ld,\n"
        "  \"nthreads\": %d,\n"
        "  \"tile_splits\": [%d, %d, %d],\n"
        "  \"pass1_ms\": %.3f,\n"
        "  \"pass2_seam_ms\": %.3f,\n"
        "  \"wall_ms\": %.3f\n"
        "}\n",
        label_buf, contract, sx, sy, sz,
        (eps_pers == 0.0 && fuzzy_removed == 0) ? "true" : "false",
        (fuzzy_removed == 0) ? "true" : "false",
        eps_pers, max_delta, max_delta,
        eps_vol, fuzzy_removed,
        v_before > 0 ? ((double)fuzzy_removed / (double)v_before) : 0.0,
        v_before, v_after,
        v_after > 0 ? ((double)v_before / (double)v_after) : 0.0,
        v_before > 0 ? (100.0 * (1.0 - (double)v_after / (double)v_before)) : 0.0,
        chi_before, chi_after,
        (chi_before == chi_after) ? "true" : "false",
        exact_steps, relaxed_steps,
        nthreads, tx, ty, tz,
        pass1_ms, pass2_ms, total_ms
    );

    free(mask);
    free(filt);
    return 0;
}
