cmake_minimum_required(VERSION 3.18)

project(py_ephemeris LANGUAGES CXX)

find_package(Python COMPONENTS Interpreter Development.Module REQUIRED)
find_package(pybind11 CONFIG REQUIRED)

# Bind the C++ API directly. Local development prefers the adjacent checkout;
# isolated source builds fetch the exact public core revision used by this release.
# Exact public source release, shared by all three Python packages.
set(TAIYIN_CORE_REVISION "c8d14c88e2198f5457157cb1c69fa448b807c8b8")
set(
    TAIYIN_CORE_ARCHIVE_URL
    "https://github.com/RedSC1/taiyin-ephemeris/archive/${TAIYIN_CORE_REVISION}.tar.gz"
)
set(
    TAIYIN_CORE_ARCHIVE_SHA256
    "0db34eb14896b7e2cd43811886c766fbc459ddaa930c61bc04bea0ccecc8518a"
)
set(
    TAIYIN_SOURCE_DIR
    ""
    CACHE PATH
    "Optional path to a Taiyin Ephemeris C++ source checkout"
)
set(_TAIYIN_ADJACENT_SOURCE_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../taiyin-ephemeris")
if(NOT TAIYIN_SOURCE_DIR AND EXISTS "${_TAIYIN_ADJACENT_SOURCE_DIR}/CMakeLists.txt")
    set(TAIYIN_SOURCE_DIR "${_TAIYIN_ADJACENT_SOURCE_DIR}")
endif()

set(TAIYIN_BUILD_MODULAR_C_API OFF CACHE BOOL "" FORCE)
set(TAIYIN_BUILD_CHINESE_METAPHYSICS_EXTENSIONS ON CACHE BOOL "" FORCE)
# BaZi is compiled by the separately distributed py-ephemeris-bazi wheel.
set(TAIYIN_BUILD_BAZI_EXTENSION OFF CACHE BOOL "" FORCE)
# Ziwei is compiled by the separately distributed py-ephemeris-ziwei wheel.
set(TAIYIN_BUILD_ZIWEI_EXTENSION OFF CACHE BOOL "" FORCE)

if(TAIYIN_SOURCE_DIR)
    if(NOT EXISTS "${TAIYIN_SOURCE_DIR}/CMakeLists.txt")
        message(FATAL_ERROR
            "TAIYIN_SOURCE_DIR must point at a taiyin-ephemeris source checkout; "
            "got: ${TAIYIN_SOURCE_DIR}")
    endif()
    message(STATUS "Using Taiyin C++ source checkout: ${TAIYIN_SOURCE_DIR}")
    set(_TAIYIN_CORE_SOURCE_DIR "${TAIYIN_SOURCE_DIR}")
    add_subdirectory(
        "${TAIYIN_SOURCE_DIR}"
        "${CMAKE_CURRENT_BINARY_DIR}/taiyin-ephemeris"
        EXCLUDE_FROM_ALL
    )
else()
    if(TAIYIN_CORE_ARCHIVE_SHA256 STREQUAL "PENDING")
        message(FATAL_ERROR "Taiyin v1.4.1 public archive is not pinned yet; set TAIYIN_SOURCE_DIR to the matching local checkout.")
    endif()
    include(FetchContent)
    if(POLICY CMP0135)
        cmake_policy(SET CMP0135 NEW)
    endif()
    message(STATUS "Fetching Taiyin C++ revision ${TAIYIN_CORE_REVISION}")
    FetchContent_Declare(
        taiyin_ephemeris_core
        URL "${TAIYIN_CORE_ARCHIVE_URL}"
        URL_HASH "SHA256=${TAIYIN_CORE_ARCHIVE_SHA256}"
    )
    FetchContent_GetProperties(taiyin_ephemeris_core)
    if(NOT taiyin_ephemeris_core_POPULATED)
        FetchContent_Populate(taiyin_ephemeris_core)
    endif()
    add_subdirectory(
        "${taiyin_ephemeris_core_SOURCE_DIR}"
        "${taiyin_ephemeris_core_BINARY_DIR}"
        EXCLUDE_FROM_ALL
    )
    set(_TAIYIN_CORE_SOURCE_DIR "${taiyin_ephemeris_core_SOURCE_DIR}")
endif()

pybind11_add_module(_native MODULE src/native/module.cpp)
if(EXISTS "${_TAIYIN_CORE_SOURCE_DIR}/bazi_astrology/src/reverse_lookup.cpp")
    target_compile_definitions(_native PRIVATE TAIYIN_PY_PILLAR_TRANSITION=1)
endif()
target_include_directories(_native PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/packages/taiyin-ziwei/src/native"
    "${_TAIYIN_CORE_SOURCE_DIR}/src")
target_compile_features(_native PRIVATE cxx_std_11)
set(_TAIYIN_NATIVE_OUTPUT_DIRECTORY
    "${CMAKE_CURRENT_BINARY_DIR}/native-modules/taiyin")
set_target_properties(_native PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY "${_TAIYIN_NATIVE_OUTPUT_DIRECTORY}"
    RUNTIME_OUTPUT_DIRECTORY "${_TAIYIN_NATIVE_OUTPUT_DIRECTORY}"
    ARCHIVE_OUTPUT_DIRECTORY "${_TAIYIN_NATIVE_OUTPUT_DIRECTORY}"
)
target_include_directories(
    _native PRIVATE packages/taiyin-bazi/src/native
)
target_link_libraries(
    _native
    PRIVATE
        taiyin_astrology_extension
        taiyin_chinese_calendar_ganzhi_extension
)

install(TARGETS _native DESTINATION taiyin)
install(FILES
    "${_TAIYIN_CORE_SOURCE_DIR}/LICENSE"
    "${_TAIYIN_CORE_SOURCE_DIR}/NOTICE"
    "${_TAIYIN_CORE_SOURCE_DIR}/docs/ephemeris_provenance.md"
    DESTINATION taiyin/licenses/taiyin-core
)
install(DIRECTORY "${_TAIYIN_CORE_SOURCE_DIR}/LICENSES/"
    DESTINATION taiyin/licenses/taiyin-core/third-party)
install(FILES "${_TAIYIN_CORE_SOURCE_DIR}/src/third_party/astronomy_engine/LICENSE"
    DESTINATION taiyin/licenses/taiyin-core/third-party RENAME astronomy-engine.txt)
# Keep the default runtime data beside the extension in the wheel.  Python
# locates this package directory at runtime instead of asking end users for a
# DLL or data path.
install(DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}/src/taiyin/data" DESTINATION taiyin)
