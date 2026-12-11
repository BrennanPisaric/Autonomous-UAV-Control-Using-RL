# Checkpoint evaluator: flies a saved actor (.h5) through take-off, hover, a circle and landing.
# L2F_EVAL_ACTOR_TANH: the notebook's actors end in a standard tanh.
add_executable(evaluate_robustness_tanh evaluate_robustness.cpp)
target_compile_definitions(evaluate_robustness_tanh PRIVATE L2F_EVAL_ACTOR_TANH)
target_link_libraries(evaluate_robustness_tanh PRIVATE rl_tools learning_to_fly)

# Python module of the simulator (py/sim_binding.cpp), used by the notebook for training.
find_package(Python COMPONENTS Interpreter Development.Module REQUIRED)
execute_process(COMMAND ${Python_EXECUTABLE} -c "import pybind11; print(pybind11.get_cmake_dir())"
                OUTPUT_VARIABLE pybind11_DIR OUTPUT_STRIP_TRAILING_WHITESPACE)
find_package(pybind11 CONFIG REQUIRED)
pybind11_add_module(l2f_sim ${CMAKE_CURRENT_SOURCE_DIR}/../../py/sim_binding.cpp)
target_link_libraries(l2f_sim PRIVATE rl_tools learning_to_fly)