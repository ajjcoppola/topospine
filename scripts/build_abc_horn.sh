#!/usr/bin/env bash
# Build Berkeley ABC patched with TopoSpine native C Horn-Espresso & parallel horn_sop.
# Usage: scripts/build_abc_horn.sh [--clean]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ABC_DIR="${ROOT}/third_party/abc"
SRC_DIR="${ROOT}/third_party/abc_horn"

if [[ "${1:-}" == "--clean" ]]; then
  rm -rf "${ABC_DIR}"
fi

if [[ ! -f "${ABC_DIR}/Makefile" ]]; then
  echo "[build_abc_horn] Fetching berkeley-abc/abc into ${ABC_DIR}..."
  mkdir -p "${ABC_DIR}"
  curl -fsSL https://codeload.github.com/berkeley-abc/abc/tar.gz/refs/heads/master \
    | tar -xz --strip-components=1 -C "${ABC_DIR}"
fi

echo "[build_abc_horn] Installing TopoSpine Horn C modules..."
cp "${SRC_DIR}/horn.h"    "${ABC_DIR}/src/misc/espresso/horn.h"
cp "${SRC_DIR}/horn.c"    "${ABC_DIR}/src/misc/espresso/horn.c"
cp "${SRC_DIR}/abcHorn.c" "${ABC_DIR}/src/base/abci/abcHorn.c"

python3 - "${ABC_DIR}" <<'PY'
import pathlib, sys

abc = pathlib.Path(sys.argv[1])

def patch_once(rel, old, new, marker):
    p = abc / rel
    txt = p.read_text()
    if marker in txt:
        return
    if old not in txt:
        raise RuntimeError(f"Expected anchor not found in {rel}")
    p.write_text(txt.replace(old, new, 1))

patch_once(
    "src/misc/espresso/module.make",
    "    src/misc/espresso/hack.c \\\n",
    "    src/misc/espresso/hack.c \\\n    src/misc/espresso/horn.c \\\n",
    "src/misc/espresso/horn.c",
)
patch_once(
    "src/base/abci/module.make",
    "    src/base/abci/abcHaig.c \\\n",
    "    src/base/abci/abcHaig.c \\\n    src/base/abci/abcHorn.c \\\n",
    "src/base/abci/abcHorn.c",
)
patch_once(
    "src/misc/espresso/main.h",
    "    KEY_separate, KEY_xor, KEY_d1merge_in, KEY_fsm,\n    KEY_unknown",
    "    KEY_separate, KEY_xor, KEY_d1merge_in, KEY_fsm,\n    KEY_horn, KEY_horn_fuzzy,\n    KEY_unknown",
    "KEY_horn",
)
patch_once(
    "src/misc/espresso/main.h",
    '    {"ESPRESSO", KEY_ESPRESSO, 1, TRUE, TRUE},    /* must be first */\n',
    '    {"ESPRESSO", KEY_ESPRESSO, 1, TRUE, TRUE},    /* must be first */\n'
    '    {"horn", KEY_horn, 1, TRUE, TRUE},\n'
    '    {"horn_fuzzy", KEY_horn_fuzzy, 1, TRUE, TRUE},\n',
    '"horn_fuzzy"',
)
patch_once(
    "src/misc/espresso/main.c",
    '#include "espresso.h"\n',
    '#include "espresso.h"\n#include "horn.h"\n',
    '#include "horn.h"',
)
patch_once(
    "src/misc/espresso/main.c",
    '    const char *spec = "D:S:de:ho:r:stv:x";',
    '    const char *spec = "D:E:K:S:de:hj:o:r:stv:x";',
    'D:E:K:S:de:hj:o:r:stv:x',
)
patch_once(
    "src/misc/espresso/main.c",
    "    int i, j, first, last, strategy, out_type, option;\n    pPLA PLA, PLA1;",
    "    int i, j, first, last, strategy, out_type, option;\n    int horn_threads = 1, horn_chains = 1;\n    double horn_fuzzy_eps = 0.0;\n    pPLA PLA, PLA1;",
    "horn_fuzzy_eps",
)
patch_once(
    "src/misc/espresso/main.c",
    "        case 'S':        /* -S sets a strategy for several cmds */\n        strategy = atoi(util_optarg);\n        break;\n",
    "        case 'S':        /* -S sets a strategy for several cmds */\n        strategy = atoi(util_optarg);\n        break;\n\n"
    "        case 'j':\n        horn_threads = atoi(util_optarg);\n        if (horn_threads < 1) horn_threads = 1;\n        break;\n\n"
    "        case 'K':\n        horn_chains = atoi(util_optarg);\n        if (horn_chains < 1) horn_chains = 1;\n        break;\n\n"
    "        case 'E':\n        horn_fuzzy_eps = atof(util_optarg);\n        if (horn_fuzzy_eps < 0.0) horn_fuzzy_eps = 0.0;\n        break;\n",
    "case 'j':",
)
patch_once(
    "src/misc/espresso/main.c",
    "    case KEY_ESPRESSO:\n    Fold = sf_save(PLA->F);\n    PLA->F = espresso(PLA->F, PLA->D, PLA->R);\n"
    "    EXECUTE(error=verify(PLA->F,Fold,PLA->D), VERIFY_TIME, PLA->F, cost);\n"
    "    if (error) {\n        print_solution = FALSE;\n        PLA->F = Fold;\n"
    "        (void) check_consistency(PLA);\n    } else {\n        free_cover(Fold);\n    }\n    break;\n",
    "    case KEY_ESPRESSO:\n    Fold = sf_save(PLA->F);\n    PLA->F = espresso(PLA->F, PLA->D, PLA->R);\n"
    "    EXECUTE(error=verify(PLA->F,Fold,PLA->D), VERIFY_TIME, PLA->F, cost);\n"
    "    if (error) {\n        print_solution = FALSE;\n        PLA->F = Fold;\n"
    "        (void) check_consistency(PLA);\n    } else {\n        free_cover(Fold);\n    }\n    break;\n\n"
    "    case KEY_horn:\n    case KEY_horn_fuzzy: {\n"
    "    Espresso_HornStats_t hstats;\n"
    "    double eps = (option_table[option].key == KEY_horn_fuzzy) ? (horn_fuzzy_eps > 0.0 ? horn_fuzzy_eps : 0.05) : 0.0;\n"
    "    Fold = sf_save(PLA->F);\n    memset(&hstats, 0, sizeof(hstats));\n"
    "    PLA->F = Espresso_HornMinimize(PLA->F, PLA->D, PLA->R, horn_threads, horn_chains, eps, &hstats);\n"
    "    if (eps == 0.0) {\n        EXECUTE(error=verify(PLA->F,Fold,PLA->D), VERIFY_TIME, PLA->F, cost);\n"
    "        if (error) { print_solution = FALSE; PLA->F = Fold; (void) check_consistency(PLA); } else { free_cover(Fold); }\n"
    "    } else { free_cover(Fold); }\n"
    "    if (summary || trace) {\n"
    '        espresso_printf("# horn: cubes=%d->%d lits=%d->%d escapes=%d locked=%d fuzzy=%d dist<=%.6f j=%d K=%d wall=%.2fms\\n",\n'
    "                        hstats.cubes_in, hstats.cubes_out, hstats.lits_in, hstats.lits_out,\n"
    "                        hstats.horn_escapes, hstats.locked_probed, hstats.fuzzy_promoted,\n"
    "                        hstats.max_distortion, hstats.nthreads, hstats.nchains, hstats.wall_ms);\n    }\n    break;\n    }\n",
    "case KEY_horn:",
)
patch_once(
    "src/misc/espresso/main.c",
    "int Espresso_Main(int argc, char **argv, FILE *out, FILE *err)",
    "void Espresso_ThreadCleanup(void)\n{\n    sf_cleanup();\n    sm_cleanup();\n    while (blocks) Espresso_Free(blocks + 1);\n"
    "    memset(text_buffers, 0, sizeof(text_buffers));\n    memset(text_capacity, 0, sizeof(text_capacity));\n    Espresso_Reset();\n}\n\n"
    "int Espresso_Main(int argc, char **argv, FILE *out, FILE *err)",
    "Espresso_ThreadCleanup",
)
patch_once(
    "src/base/abcc/abcLogic.c",
    "static int Abc_CommandEspresso               ( Abc_Frame_t * pAbc, int argc, char ** argv );",
    "static int Abc_CommandEspresso               ( Abc_Frame_t * pAbc, int argc, char ** argv );\n"
    "static int Abc_CommandHornSop                ( Abc_Frame_t * pAbc, int argc, char ** argv );",
    "Abc_CommandHornSop",
)
patch_once(
    "src/base/abcc/abcLogic.c",
    '    Cmd_CommandAdd( pAbc, "Various",      "espresso",      Abc_CommandEspresso,         0 );',
    '    Cmd_CommandAdd( pAbc, "Various",      "espresso",      Abc_CommandEspresso,         0 );\n'
    '    Cmd_CommandAdd( pAbc, "Synthesis",    "horn_sop",      Abc_CommandHornSop,          1 );',
    '"horn_sop"',
)
patch_once(
    "src/base/abcc/abcLogic.c",
    "int Abc_CommandEspresso( Abc_Frame_t * pAbc, int argc, char ** argv )\n{\n"
    "    return Espresso_Main( argc, argv, Abc_FrameReadOut(pAbc), Abc_FrameReadErr(pAbc) );\n}",
    "int Abc_CommandEspresso( Abc_Frame_t * pAbc, int argc, char ** argv )\n{\n"
    "    return Espresso_Main( argc, argv, Abc_FrameReadOut(pAbc), Abc_FrameReadErr(pAbc) );\n}\n\n"
    "int Abc_CommandHornSop( Abc_Frame_t * pAbc, int argc, char ** argv )\n{\n"
    "    extern void Abc_NtkHornSop( Abc_Ntk_t * pNtk, int fUseHorn, int nThreads, int nChains, double dFuzzyEps, int fVerbose );\n"
    "    Abc_Ntk_t * pNtk = Abc_FrameReadNtk( pAbc );\n"
    "    int c, fUseHorn = 1, nThreads = 1, nChains = 1, fVerbose = 1;\n"
    "    double dFuzzyEps = 0.0;\n"
    "    Extra_UtilGetoptReset();\n"
    '    while ( ( c = Extra_UtilGetopt( argc, argv, "CjKEqvh" ) ) != EOF ) {\n'
    "        switch ( c ) {\n"
    "        case 'C': fUseHorn = 0; break;\n"
    "        case 'j': if ( globalUtilOptind >= argc ) goto usage; nThreads = atoi(argv[globalUtilOptind++]); if (nThreads < 1) nThreads = 1; break;\n"
    "        case 'K': if ( globalUtilOptind >= argc ) goto usage; nChains = atoi(argv[globalUtilOptind++]); if (nChains < 1) nChains = 1; break;\n"
    "        case 'E': if ( globalUtilOptind >= argc ) goto usage; dFuzzyEps = atof(argv[globalUtilOptind++]); if (dFuzzyEps < 0.0) dFuzzyEps = 0.0; break;\n"
    "        case 'q': fVerbose = 0; break;\n"
    "        case 'v': fVerbose = 1; break;\n"
    "        default: goto usage;\n        }\n    }\n"
    '    if ( !pNtk ) { Abc_Print(-1, "Empty network.\\n"); return 1; }\n'
    '    if ( !Abc_NtkIsLogic(pNtk) ) { Abc_Print(-1, "horn_sop requires a logic network.\\n"); return 1; }\n'
    "    Abc_NtkHornSop( pNtk, fUseHorn, nThreads, nChains, dFuzzyEps, fVerbose );\n"
    "    return 0;\n"
    "usage:\n"
    '    Abc_Print(-2, "usage: horn_sop [-C] [-j <threads>] [-K <chains>] [-E <eps>] [-qvh]\\n");\n'
    "    return 1;\n}",
    "Abc_NtkHornSop",
)
print("[build_abc_horn] Patch verification OK.")
PY

NCPU="$(sysctl -n hw.ncpu 2>/dev/null || nproc 2>/dev/null || echo 4)"
echo "[build_abc_horn] Building ABC with -j${NCPU}..."
make -C "${ABC_DIR}" -j"${NCPU}" ABC_USE_NO_READLINE=1
echo "[build_abc_horn] Built ${ABC_DIR}/abc successfully."
