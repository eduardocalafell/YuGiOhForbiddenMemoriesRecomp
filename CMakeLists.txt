cmake_minimum_required(VERSION 3.20)
project(YgoForbiddenMemoriesRecomp C CXX)

set(CMAKE_C_STANDARD 99)
set(CMAKE_CXX_STANDARD 17)

set(PSXRECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/psxrecomp" CACHE PATH
    "Path to psxrecomp")

include("${PSXRECOMP_ROOT}/runtime/runtime.cmake")

# The recompiler may write one monolithic <stem>_full.c or several
# <stem>_full_NN.c shards (split-TU build) — mirror TombaRecomp's handling
# so either output layout configures cleanly.
set(YGO_GENERATED_MONOLITH
    "${CMAKE_CURRENT_SOURCE_DIR}/generated/SLUS_014.11_full.c")
file(GLOB YGO_GENERATED_SHARDS CONFIGURE_DEPENDS
    "${CMAKE_CURRENT_SOURCE_DIR}/generated/SLUS_014.11_full_*.c")
if(EXISTS "${YGO_GENERATED_MONOLITH}")
    set(YGO_GENERATED_PRIMARY "${YGO_GENERATED_MONOLITH}")
    set(YGO_GENERATED_EXTRAS)
elseif(YGO_GENERATED_SHARDS)
    list(POP_FRONT YGO_GENERATED_SHARDS YGO_GENERATED_PRIMARY)
    set(YGO_GENERATED_EXTRAS ${YGO_GENERATED_SHARDS})
else()
    # Keep configure usable before the first regeneration.
    set(YGO_GENERATED_PRIMARY "${YGO_GENERATED_MONOLITH}")
    set(YGO_GENERATED_EXTRAS)
endif()
set(YGO_GENERATED_DISPATCH
    "${CMAKE_CURRENT_SOURCE_DIR}/generated/SLUS_014.11_dispatch.c")

psxrecomp_add_runtime_target(psx-runtime
    GAME_GENERATED_FULL_C "${YGO_GENERATED_PRIMARY}"
    GAME_GENERATED_DISPATCH_C "${YGO_GENERATED_DISPATCH}"
    EXTRAS_SOURCES ${YGO_GENERATED_EXTRAS}
    DEBUG_PORT 4470
    WINDOW_TITLE "Yu-Gi-Oh! Forbidden Memories Recompiled"
    DEFAULT_GAME_CONFIG_PATH "game.toml"
)
