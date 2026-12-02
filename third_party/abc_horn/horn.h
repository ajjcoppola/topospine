/*
 * horn.h -- Native TopoSpine Horn-Espresso & Fuzzy-DC extension for Berkeley ABC
 *
 * Implements:
 *   - Theorem H3: bit-packed complement free-face duality (cdist0 against R)
 *   - Theorem H1: single-cube Horn retraction Lambda_f(p) = partial p \ {f}
 *   - horn_gasp:  escape from sccc-locked covers (Move A + Move B)
 *   - Theorem H4: multi-chain pthread-parallel portfolio using ABC_THREAD_LOCAL
 *                 with raw-buffer handoff (zero cross-thread Espresso_Alloc)
 *   - Fuzzy-DC:   bounded distortion epsilon-cover relaxation + verification
 *   - Node SOP:   string-in / string-out thread-safe single-node Horn minimizer
 *                 for ABC's `horn_sop` network synthesis command
 */
#ifndef ABC__misc__espresso__horn_h
#define ABC__misc__espresso__horn_h

#include "espresso.h"

ABC_NAMESPACE_HEADER_START

typedef struct Espresso_HornStats_t_ {
    int    cubes_in;
    int    cubes_out;
    int    lits_in;
    int    lits_out;
    int    horn_escapes;
    int    locked_probed;
    int    fuzzy_promoted;
    int    nthreads;
    int    nchains;
    double fuzzy_eps;
    double max_distortion;
    double wall_ms;
} Espresso_HornStats_t;

extern void Espresso_ThreadCleanup(void);

extern espresso_bool Espresso_HornIsFreeFace(pcube p, pcover R, int var, int val);
extern espresso_bool Espresso_HornFindFreeFace(pcube p, pcover R, int start_var,
                                               int *out_var, int *out_val);
extern pcover Espresso_HornRetractCube(pcube p, int free_var, int free_val);

extern pcover Espresso_HornGasp(pcover F, pcover D, pcover R, cost_t *cost,
                                int *pEscapes, int *pLocked);

extern pcover Espresso_HornMinimize(pcover F, pcover D, pcover R,
                                    int nThreads, int nChains,
                                    double dFuzzyEps,
                                    Espresso_HornStats_t *pStats);

/*
 * Thread-safe single-node SOP minimizer for ABC's Abc_NtkHornSop.
 * Input:  ABC SOP string (lines of nVars chars '0'/'1'/'-' + " 1\n" or " 0\n")
 *         The caller strips polarity (fCompl) before calling.
 * Output: malloc()'d ABC SOP string (caller frees with free()), or NULL on error.
 * Runs completely inside the calling thread's ABC_THREAD_LOCAL Espresso state.
 */
extern char * Espresso_HornMinimizeSopText(const char *pSop, int nVars,
                                           int fUseHorn, int nChains,
                                           double dFuzzyEps,
                                           int *pEscapes, int *pLocked,
                                           int *pFuzzyProm, double *pDist,
                                           int *pOutCubes, int *pOutLits);

ABC_NAMESPACE_HEADER_END

#endif /* ABC__misc__espresso__horn_h */
