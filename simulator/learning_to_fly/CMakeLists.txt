# Builds what the 4P83 notebook needs (see src/CMakeLists.txt):
#   l2f_sim                   the quadrotor simulator as a Python module
#   evaluate_robustness_tanh  scores a saved actor (.h5) on the test mission
cmake_minimum_required(VERSION 3.16)
project(learning_to_fly)

set(CMAKE_CXX_STANDARD 17)

# HDF5 is needed to read actor checkpoints (.h5).
find_package(HDF5 REQUIRED)
set(RL_TOOLS_ENABLE_HDF5 ON)

# HighFive (rl_tools' HDF5 wrapper): only the headers, no examples, docs or Boost.
set(HIGHFIVE_EXAMPLES OFF CACHE BOOL "" FORCE)
set(HIGHFIVE_BUILD_DOCS OFF CACHE BOOL "" FORCE)
set(HIGHFIVE_USE_BOOST OFF CACHE BOOL "" FORCE)

# Fast matrix products: Apple Accelerate on macOS (build_sim.sh picks OpenBLAS on Linux).
if(APPLE)
    set(RL_TOOLS_BACKEND_ENABLE_ACCELERATE ON)
endif()

# The simulator headers (include/learning_to_fly/...).
add_library(learning_to_fly INTERFACE)
target_include_directories(learning_to_fly INTERFACE include)

add_subdirectory(external/rl_tools)
add_subdirectory(src)
