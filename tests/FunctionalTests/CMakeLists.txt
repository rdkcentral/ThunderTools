# Copyright 2026 Metrological
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

option(ENABLE_COM_RPC_TESTS "Enable COM-RPC functional tests" ON)
option(ENABLE_JSON_RPC_TESTS "Enable JSON-RPC functional tests" ON)

option(TEST_ASYNC        "Enable async pattern tests"           OFF) 
option(TEST_BUFFERS      "Enable buffer annotations tests"      ON)
option(TEST_ENUMS        "Enable enum types tests"              ON)
option(TEST_EVENTS       "Enable event callbacks tests"         ON)
option(TEST_INTERFACES   "Enable interface passing tests"       OFF)
option(TEST_ITERATORS    "Enable iterator pattern tests"        ON) 
option(TEST_OPTIONALS    "Enable optional parameters tests"     ON)
option(TEST_PRIMITIVES   "Enable primitive types tests"         ON)
option(TEST_RESTRICTIONS "Enable restrict annotation tests"     ON) 
option(TEST_STRUCTS      "Enable POD struct tests"              ON)
option(TEST_VECTORS      "Enable std::vector tests"             ON)
option(TEST_ENCODING_MAC         "Enable @encode:mac annotation tests"           ON)
option(TEST_LENGTH_MODES         "Enable @length:void/@length:return tests"      ON)
option(TEST_JSON_SHAPE           "Enable @wrapped/@extract shape tests"          ON)
option(TEST_JSON_TEXT_KEEP       "Enable @text:keep naming tests"                ON)
option(TEST_JSON_TEXT_CASE       "Enable @text:legacy case convention tests"     ON)
option(TEST_JSON_COMPLIANT       "Enable @compliant format tests"                ON)
option(TEST_JSON_UNCOMPLIANT_EXT "Enable @uncompliant:extended format tests"     ON)
option(TEST_JSON_UNCOMPLIANT_COL "Enable @uncompliant:collapsed format tests"    ON)
option(TEST_ANNOTATIONS           "Enable comprehensive annotation coverage tests" ON)
option(TEST_ANNOTATION_EVENTS    "Enable @index on events + @statuslistener COM-RPC tests" ON)
option(TEST_EXTENDED_FORMAT      "Enable @extended format semantics tests"        ON)
option(TEST_PREFIX_UNDERSCORE    "Enable @prefix with _ separator tests"          ON)
option(TEST_WRAPPED_INTERFACE    "Enable interface-level @wrapped tests"          ON)
option(TEST_NAMESPACES           "Enable multiple interface namespaces in one header tests" ON)
option(TEST_RICH_ERROR           "Enable rich JSON-RPC error tests"                ON)

set(CMAKE_MODULE_PATH "${CMAKE_BINARY_DIR}" CACHE BOOL "" FORCE)

enable_testing()

find_package(Python3 REQUIRED COMPONENTS Interpreter)
include(GoogleTest)

set(TEST_INVENTORY "${CMAKE_CURRENT_SOURCE_DIR}/test_inventory.csv")
set(TEST_LABEL_GENERATOR "${CMAKE_CURRENT_SOURCE_DIR}/generate_ctest_labels.py")

# Registers every GTest case of TARGET as its own CTest test and attaches the
# feature:/scope:/purpose: LABELS generated from test_inventory.csv.
# The CSV covers both executables; rows for tests that are not part of TARGET
# are ignored when the labels are applied.
function(register_labelled_tests TARGET)
    set(_labels "${CMAKE_CURRENT_BINARY_DIR}/test-labels.cmake")

    execute_process(
        COMMAND ${Python3_EXECUTABLE} ${TEST_LABEL_GENERATOR} ${TEST_INVENTORY} ${_labels} ${TARGET}_TESTS
        RESULT_VARIABLE _result
        OUTPUT_VARIABLE _output
        ERROR_VARIABLE _error
    )
    if(NOT _result EQUAL 0)
        message(FATAL_ERROR "Failed to generate CTest labels:\n${_error}")
    endif()
    message(STATUS "${_output}")

    # Re-run configure when the inventory changes.
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${TEST_INVENTORY}")

    gtest_discover_tests(${TARGET} PROPERTIES TIMEOUT 300)

    set_property(DIRECTORY APPEND PROPERTY TEST_INCLUDE_FILES "${_labels}")
endfunction()

add_subdirectory(external/googletest)
add_subdirectory(external/thunder)

add_subdirectory(common)

if(ENABLE_COM_RPC_TESTS)
    add_subdirectory(comrpc )
endif()

if(ENABLE_JSON_RPC_TESTS)
    add_subdirectory(jsonrpc)
endif()
