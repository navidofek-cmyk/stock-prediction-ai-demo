cmake_minimum_required(VERSION 3.10)
project(StockPredictionCppClient)

# Set C++ standard
set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find packages
find_package(CURL REQUIRED)
find_package(Threads REQUIRED)

# Crow header-only library (assumed to be in the same directory or system include path)
# If Crow is not installed, download crow_all.h from https://github.com/CrowCpp/Crow/releases
# and place it in the cpp_client directory

# Main executable
add_executable(stock_client main.cpp)

# Include directories
target_include_directories(stock_client PRIVATE ${CMAKE_CURRENT_SOURCE_DIR})
target_include_directories(stock_client PRIVATE ${CURL_INCLUDE_DIRS})

# Link libraries
target_link_libraries(stock_client PRIVATE ${CURL_LIBRARIES})
target_link_libraries(stock_client PRIVATE Threads::Threads)

# Platform-specific libraries
if(WIN32)
    target_link_libraries(stock_client PRIVATE ws2_32 wsock32)
endif()

# Test executable (optional - only if tests.cpp exists)
if(EXISTS "${CMAKE_SOURCE_DIR}/tests.cpp")
    add_executable(tests tests.cpp)
    target_include_directories(tests PRIVATE ${CMAKE_CURRENT_SOURCE_DIR})
    target_link_libraries(tests PRIVATE ${CURL_LIBRARIES})
    target_link_libraries(tests PRIVATE Threads::Threads)

    if(WIN32)
        target_link_libraries(tests PRIVATE ws2_32 wsock32)
    endif()

    # Enable testing
    enable_testing()
    add_test(NAME RunTests COMMAND tests)
endif()

# Build instructions
message(STATUS "")
message(STATUS "Build Instructions:")
message(STATUS "  mkdir build")
message(STATUS "  cd build")
message(STATUS "  cmake ..")
message(STATUS "  cmake --build .")
message(STATUS "")
message(STATUS "Run Instructions:")
message(STATUS "  ./stock_client    (or .\\stock_client.exe on Windows)")
message(STATUS "")
message(STATUS "Test Instructions:")
message(STATUS "  ./tests          (or .\\tests.exe on Windows)")
message(STATUS "  or: ctest")
message(STATUS "")
