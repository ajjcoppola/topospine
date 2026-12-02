/**CFile****************************************************************

  FileName    [abcHorn.c]

  SystemName  [ABC: Logic synthesis and verification system.]

  PackageName [Network and node package.]

  Synopsis    [TopoSpine native C Horn-Espresso & parallel node-SOP minimization.]

***********************************************************************/

#include "base/abc/abc.h"
#include "misc/espresso/horn.h"

#include <stdlib.h>
#include <string.h>
#include <time.h>

#if defined(__unix__) || defined(__APPLE__)
#include <pthread.h>
#define ABC_NTK_HORN_HAVE_PTHREAD 1
#else
#define ABC_NTK_HORN_HAVE_PTHREAD 0
#endif

ABC_NAMESPACE_IMPL_START

static double Abc_HornNowMs(void)
{
#if defined(CLOCK_MONOTONIC)
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec * 1000.0 + (double)ts.tv_nsec * 1e-6;
#else
    return (double)clock() * 1000.0 / (double)CLOCKS_PER_SEC;
#endif
}

typedef struct Abc_HornJob_t_ {
    Abc_Obj_t * pNode;
    const char * pInSop;
    int          nVars;
    int          fCompl;
    int          inCubes;
    int          inLits;
    char *       pOutSop;
    int          outCubes;
    int          outLits;
    int          escapes;
    int          locked;
    int          fuzzyProm;
    double       maxDist;
} Abc_HornJob_t;

typedef struct Abc_HornWorkerArg_t_ {
    Abc_HornJob_t * pJobs;
    int             nJobs;
    int             workerId;
    int             nWorkers;
    int             fUseHorn;
    int             nChains;
    double          dFuzzyEps;
} Abc_HornWorkerArg_t;

static void Abc_HornRunJob(Abc_HornJob_t * pJob, int fUseHorn, int nChains, double dFuzzyEps)
{
    pJob->pOutSop = Espresso_HornMinimizeSopText(
        pJob->pInSop, pJob->nVars, fUseHorn, nChains, dFuzzyEps,
        &pJob->escapes, &pJob->locked, &pJob->fuzzyProm, &pJob->maxDist,
        &pJob->outCubes, &pJob->outLits
    );
}

#if ABC_NTK_HORN_HAVE_PTHREAD
static void * Abc_HornWorkerThread(void * pVoid)
{
    Abc_HornWorkerArg_t * pArg = (Abc_HornWorkerArg_t *)pVoid;
    int i;
    /* Strided assignment balances heavy and light SOP nodes across cores */
    for ( i = pArg->workerId; i < pArg->nJobs; i += pArg->nWorkers )
        Abc_HornRunJob( &pArg->pJobs[i], pArg->fUseHorn, pArg->nChains, pArg->dFuzzyEps );
    return NULL;
}
#endif

/**Function*************************************************************

  Synopsis    [Minimizes SOPs of all multi-cube nodes using Horn-Espresso.]

  Description [Parallelizes across independent SOP nodes using pthreads and
               ABC's ABC_THREAD_LOCAL Espresso state. Updates network memory
               only on the main thread after joining workers.]

***********************************************************************/
void Abc_NtkHornSop( Abc_Ntk_t * pNtk, int fUseHorn, int nThreads, int nChains,
                     double dFuzzyEps, int fVerbose )
{
    Abc_Obj_t * pNode;
    Abc_HornJob_t * pJobs;
    int i, nJobs = 0, nNodesTotal = 0, nNodesImproved = 0;
    int totalInCubes = 0, totalOutCubes = 0;
    int totalInLits = 0, totalOutLits = 0;
    int totalEscapes = 0, totalLocked = 0, totalFuzzy = 0;
    double maxDist = 0.0;
    double t0 = Abc_HornNowMs();

    assert( Abc_NtkIsLogic(pNtk) );
    if ( nThreads < 1 ) nThreads = 1;
    if ( nChains < 1 )  nChains = 1;

    if ( Abc_NtkHasMapping(pNtk) )
        Abc_NtkMapToSop( pNtk );
    else if ( Abc_NtkHasBdd(pNtk) )
    {
        if ( !Abc_NtkBddToSop(pNtk, -1, ABC_INFINITY, 1) )
        {
            Abc_Print( -1, "Abc_NtkHornSop(): Converting to SOPs has failed.\n" );
            return;
        }
    }

    Abc_NtkForEachNode( pNtk, pNode, i )
    {
        char * pSop = (char *)pNode->pData;
        int nVars = Abc_ObjFaninNum(pNode);
        int nCubes;
        if ( !pSop || nVars <= 0 ) continue;
        nNodesTotal++;
        nCubes = Abc_SopGetCubeNum( pSop );
        totalInCubes += nCubes;
        totalInLits  += Abc_SopGetLitNum( pSop );
        if ( nCubes > 1 )
            nJobs++;
    }

    if ( nJobs == 0 )
    {
        if ( fVerbose )
            Abc_Print( 1, "horn_sop: no multi-cube SOP nodes to minimize (nodes=%d).\n", nNodesTotal );
        return;
    }

    pJobs = (Abc_HornJob_t *)calloc( (size_t)nJobs, sizeof(Abc_HornJob_t) );
    nJobs = 0;
    Abc_NtkForEachNode( pNtk, pNode, i )
    {
        char * pSop = (char *)pNode->pData;
        int nVars = Abc_ObjFaninNum(pNode);
        int nCubes;
        if ( !pSop || nVars <= 0 ) continue;
        nCubes = Abc_SopGetCubeNum( pSop );
        if ( nCubes <= 1 ) continue;
        pJobs[nJobs].pNode   = pNode;
        pJobs[nJobs].pInSop  = pSop;
        pJobs[nJobs].nVars   = nVars;
        pJobs[nJobs].fCompl  = Abc_SopIsComplement( pSop );
        pJobs[nJobs].inCubes = nCubes;
        pJobs[nJobs].inLits  = Abc_SopGetLitNum( pSop );
        nJobs++;
    }

#if ABC_NTK_HORN_HAVE_PTHREAD
    if ( nThreads > 1 && nJobs > 1 )
    {
        int nWorkers = nThreads < nJobs ? nThreads : nJobs;
        pthread_t * pTids = (pthread_t *)calloc( (size_t)nWorkers, sizeof(pthread_t) );
        Abc_HornWorkerArg_t * pArgs = (Abc_HornWorkerArg_t *)calloc( (size_t)nWorkers, sizeof(Abc_HornWorkerArg_t) );
        int w;
        for ( w = 0; w < nWorkers; w++ )
        {
            pArgs[w].pJobs     = pJobs;
            pArgs[w].nJobs     = nJobs;
            pArgs[w].workerId  = w;
            pArgs[w].nWorkers  = nWorkers;
            pArgs[w].fUseHorn  = fUseHorn;
            pArgs[w].nChains   = nChains;
            pArgs[w].dFuzzyEps = dFuzzyEps;
            pthread_create( &pTids[w], NULL, Abc_HornWorkerThread, &pArgs[w] );
        }
        for ( w = 0; w < nWorkers; w++ )
            pthread_join( pTids[w], NULL );
        free( pTids );
        free( pArgs );
    }
    else
#endif
    {
        for ( i = 0; i < nJobs; i++ )
            Abc_HornRunJob( &pJobs[i], fUseHorn, nChains, dFuzzyEps );
    }

    /* Commit improved SOPs on the main thread (Mem_Flex_t is single-threaded) */
    for ( i = 0; i < nJobs; i++ )
    {
        Abc_HornJob_t * pJob = &pJobs[i];
        totalEscapes += pJob->escapes;
        totalLocked  += pJob->locked;
        totalFuzzy   += pJob->fuzzyProm;
        if ( pJob->maxDist > maxDist ) maxDist = pJob->maxDist;

        if ( pJob->pOutSop && pJob->outCubes > 0 )
        {
            int isBetter = (pJob->outCubes < pJob->inCubes) ||
                           (pJob->outCubes == pJob->inCubes && pJob->outLits < pJob->inLits);
            if ( isBetter || dFuzzyEps > 0.0 )
            {
                char * pNew = Abc_SopRegister( (Mem_Flex_t *)pNtk->pManFunc, pJob->pOutSop );
                if ( pJob->fCompl )
                    Abc_SopComplement( pNew );
                pJob->pNode->pData = pNew;
                if ( isBetter )
                    nNodesImproved++;
            }
        }
        if ( pJob->pOutSop )
            free( pJob->pOutSop );
    }
    free( pJobs );

    Abc_NtkForEachNode( pNtk, pNode, i )
    {
        char * pSop = (char *)pNode->pData;
        if ( !pSop || Abc_ObjFaninNum(pNode) <= 0 ) continue;
        totalOutCubes += Abc_SopGetCubeNum( pSop );
        totalOutLits  += Abc_SopGetLitNum( pSop );
    }

    if ( fVerbose )
    {
        double wallMs = Abc_HornNowMs() - t0;
        Abc_Print( 1,
            "horn_sop [%s j=%d K=%d E=%.3f]: nodes=%d (improved=%d) cubes=%d->%d lits=%d->%d escapes=%d locked=%d fuzzy=%d max_dist<=%.6f wall=%.2fms\n",
            fUseHorn ? (dFuzzyEps > 0.0 ? "horn_fuzzy" : "horn") : "classic",
            nThreads, nChains, dFuzzyEps,
            nJobs, nNodesImproved,
            totalInCubes, totalOutCubes,
            totalInLits, totalOutLits,
            totalEscapes, totalLocked, totalFuzzy,
            maxDist, wallMs );
    }
}

ABC_NAMESPACE_IMPL_END
