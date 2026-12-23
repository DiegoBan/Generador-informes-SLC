cmake_minimum_required(VERSION 3.16)
project(core CXX)
set(CMAKE_CXX_STANDARD 17)

add_library(reglas src/rut.cpp src/validacion.cpp src/formato.cpp)
target_include_directories(reglas PUBLIC include)

if(EMSCRIPTEN)
  add_executable(core src/bindings.cpp)
  target_link_libraries(core reglas)
  target_link_options(core PRIVATE -lembind -sMODULARIZE=1 -sEXPORT_ES6=1
                      -sENVIRONMENT=web -sSINGLE_FILE=1)
  set_target_properties(core PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/../src/wasm)
else()
  enable_testing()
  add_executable(test_core tests/test_core.cpp)
  target_link_libraries(test_core reglas)
  add_test(NAME reglas COMMAND test_core)
endif()
