cmake_minimum_required(VERSION 3.18)

project(COSMIC_Sentinel LANGUAGES C CXX)

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

find_package(Python COMPONENTS Interpreter Development.Module REQUIRED)

execute_process(
    COMMAND "${Python_EXECUTABLE}" -m pybind11 --cmakedir
    OUTPUT_VARIABLE PYBIND11_CMAKE_DIR
    OUTPUT_STRIP_TRAILING_WHITESPACE
    COMMAND_ERROR_IS_FATAL ANY
)

find_package(pybind11 CONFIG REQUIRED
    PATHS "${PYBIND11_CMAKE_DIR}"
    NO_DEFAULT_PATH
)

add_library(telemetry_validator SHARED
    src/c/telemetry_validator.c
)

pybind11_add_module(cosmic_cpp
    src/cpp/bindings.cpp
    src/cpp/rolling_statistics.cpp
)

target_include_directories(cosmic_cpp PRIVATE src/cpp)