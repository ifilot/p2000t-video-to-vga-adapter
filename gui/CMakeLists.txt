# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: GPL-3.0-or-later

cmake_minimum_required(VERSION 3.21)

project(p2000t_vid2vga_capture VERSION 1.1.0 LANGUAGES CXX)

file(WRITE "${CMAKE_BINARY_DIR}/package-version.txt" "${PROJECT_VERSION}\n")

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(Qt6 6.4 REQUIRED COMPONENTS Widgets)
qt_standard_project_setup()
set(CMAKE_AUTORCC ON)

set(P2000T_HOST_SOURCES
    main.cpp
    phase_dialog.cpp
    phase_dialog.h
    adapter_serial_port.cpp
    adapter_serial_port.h
    codex_lab_bridge.cpp
    codex_lab_bridge.h
    configuration_dialog.cpp
    configuration_dialog.h
    engineering_autotune.cpp
    engineering_autotune.h
    frame_view.cpp
    frame_view.h
    no_signal_screen.cpp
    no_signal_screen.h
    pico_configuration.cpp
    pico_configuration.h
    stream_metrics.cpp
    stream_metrics.h
    resources.qrc
)

option(P2000T_ENGINEERING_TOOLS
    "Add calibration, autotune, diagnostics and the Codex lab bridge to the viewer, and build the lab agent"
    OFF)

qt_add_executable(p2000t-vid2vga-capture ${P2000T_HOST_SOURCES})
set(P2000T_HOST_TARGETS p2000t-vid2vga-capture)
if(P2000T_ENGINEERING_TOOLS)
    qt_add_executable(p2000t-vid2vga-lab-agent ${P2000T_HOST_SOURCES})
    list(APPEND P2000T_HOST_TARGETS p2000t-vid2vga-lab-agent)
    target_compile_definitions(p2000t-vid2vga-capture PRIVATE
        P2000T_ENGINEERING_TOOLS=1)
    target_compile_definitions(p2000t-vid2vga-lab-agent PRIVATE
        P2000T_ENGINEERING_TOOLS=1 P2000T_LAB_AGENT_ONLY=1)
endif()

foreach(host_target IN LISTS P2000T_HOST_TARGETS)
    target_include_directories(${host_target} PRIVATE
        ${CMAKE_CURRENT_LIST_DIR}/../src)
    target_compile_definitions(${host_target} PRIVATE
        P2000T_VIEWER_VERSION="${PROJECT_VERSION}")
    target_link_libraries(${host_target} PRIVATE Qt6::Widgets)
    if(MSVC)
        target_compile_options(${host_target} PRIVATE /W4)
    else()
        target_compile_options(${host_target} PRIVATE -Wall -Wextra -Wpedantic)
    endif()
    if(WIN32)
        target_sources(${host_target} PRIVATE p2000t-capture.rc)
        target_compile_definitions(${host_target} PRIVATE
            NOMINMAX WIN32_LEAN_AND_MEAN)
        target_link_libraries(${host_target} PRIVATE setupapi)
    endif()
    set_target_properties(${host_target} PROPERTIES WIN32_EXECUTABLE TRUE)
endforeach()

install(TARGETS p2000t-vid2vga-capture
    RUNTIME DESTINATION .)

include(CTest)
if(BUILD_TESTING)
    enable_language(C)
    foreach(board IN ITEMS rp2040 rp2350)
        add_executable(p2000t-health-${board}-test ../tests/firmware_health_test.c)
        target_include_directories(p2000t-health-${board}-test PRIVATE
            ${CMAKE_CURRENT_LIST_DIR}/../src ${CMAKE_CURRENT_LIST_DIR}/../tests/pico_stubs)
        string(TOUPPER "${board}" processor)
        target_compile_definitions(p2000t-health-${board}-test PRIVATE PICO_${processor}=1)
        add_test(NAME firmware-health-${board} COMMAND p2000t-health-${board}-test)

        add_executable(p2000t-calibration-${board}-test
            ../tests/calibration_test.c ../src/p2000t_calibration.c)
        target_include_directories(p2000t-calibration-${board}-test PRIVATE
            ${CMAKE_CURRENT_LIST_DIR}/../src)
        add_test(NAME automatic-phase-${board} COMMAND p2000t-calibration-${board}-test)
    endforeach()
    target_compile_definitions(p2000t-calibration-rp2040-test PRIVATE PICO_RP2040=1)

    add_executable(p2000t-packbits-test ../tests/packbits_test.cpp)
    target_include_directories(p2000t-packbits-test PRIVATE
        ${CMAKE_CURRENT_LIST_DIR}/../src)
    if(NOT MSVC)
        target_compile_options(p2000t-packbits-test PRIVATE
            -Wall -Wextra -Wpedantic)
    endif()
    add_test(NAME packbits-round-trip COMMAND p2000t-packbits-test)

    add_executable(p2000t-reconstruction-test
        ../tests/reconstruction_test.cpp)
    target_include_directories(p2000t-reconstruction-test PRIVATE
        ${CMAKE_CURRENT_LIST_DIR}/../src)
    if(NOT MSVC)
        target_compile_options(p2000t-reconstruction-test PRIVATE
            -Wall -Wextra -Wpedantic)
    endif()
    add_test(NAME guarded-second-tap COMMAND p2000t-reconstruction-test)

    add_executable(p2000t-reconstruction-rp2040-test
        ../tests/reconstruction_test.cpp)
    target_include_directories(p2000t-reconstruction-rp2040-test PRIVATE
        ${CMAKE_CURRENT_LIST_DIR}/../src)
    target_compile_definitions(p2000t-reconstruction-rp2040-test PRIVATE
        PICO_RP2040=1)
    add_test(NAME rp2040-edge-repair COMMAND p2000t-reconstruction-rp2040-test)

    qt_add_executable(p2000t-phase-dialog-test
        ../tests/phase_dialog_test.cpp phase_dialog.cpp phase_dialog.h
        pico_configuration.cpp pico_configuration.h)
    target_include_directories(p2000t-phase-dialog-test PRIVATE
        ${CMAKE_CURRENT_LIST_DIR} ${CMAKE_CURRENT_LIST_DIR}/../src)
    target_link_libraries(p2000t-phase-dialog-test PRIVATE Qt6::Widgets)
    add_test(NAME guided-calibration COMMAND p2000t-phase-dialog-test)
    set_tests_properties(guided-calibration PROPERTIES ENVIRONMENT "QT_QPA_PLATFORM=offscreen")

    add_executable(p2000t-configuration-protocol-test
        ../tests/configuration_protocol_test.cpp
        pico_configuration.cpp
        pico_configuration.h
    )
    target_include_directories(p2000t-configuration-protocol-test PRIVATE
        ${CMAKE_CURRENT_LIST_DIR}
        ${CMAKE_CURRENT_LIST_DIR}/../src)
    target_link_libraries(p2000t-configuration-protocol-test PRIVATE Qt6::Core)
    if(NOT MSVC)
        target_compile_options(p2000t-configuration-protocol-test PRIVATE
            -Wall -Wextra -Wpedantic)
    endif()
    add_test(NAME configuration-protocol
        COMMAND p2000t-configuration-protocol-test)

    add_executable(p2000t-engineering-autotune-test
        ../tests/engineering_autotune_test.cpp
        engineering_autotune.cpp
        engineering_autotune.h
    )
    target_include_directories(p2000t-engineering-autotune-test PRIVATE
        ${CMAKE_CURRENT_LIST_DIR})
    target_link_libraries(p2000t-engineering-autotune-test PRIVATE Qt6::Gui)
    if(NOT MSVC)
        target_compile_options(p2000t-engineering-autotune-test PRIVATE
            -Wall -Wextra -Wpedantic)
    endif()
    add_test(NAME engineering-autotune-scoring
        COMMAND p2000t-engineering-autotune-test)

    add_executable(p2000t-codex-lab-bridge-test
        ../tests/codex_lab_bridge_test.cpp
        codex_lab_bridge.cpp
        codex_lab_bridge.h
    )
    target_include_directories(p2000t-codex-lab-bridge-test PRIVATE
        ${CMAKE_CURRENT_LIST_DIR}
        ${CMAKE_CURRENT_LIST_DIR}/../src)
    target_link_libraries(p2000t-codex-lab-bridge-test PRIVATE Qt6::Core)
    if(NOT MSVC)
        target_compile_options(p2000t-codex-lab-bridge-test PRIVATE
            -Wall -Wextra -Wpedantic)
    endif()
    add_test(NAME codex-lab-request-protocol
        COMMAND p2000t-codex-lab-bridge-test)

    qt_add_executable(p2000t-no-signal-screen-test
        ../tests/no_signal_screen_test.cpp
        no_signal_screen.cpp
        no_signal_screen.h
        resources.qrc
    )
    target_include_directories(p2000t-no-signal-screen-test PRIVATE
        ${CMAKE_CURRENT_LIST_DIR}
        ${CMAKE_CURRENT_LIST_DIR}/../src)
    target_compile_definitions(p2000t-no-signal-screen-test PRIVATE
        P2000T_VIEWER_VERSION="${PROJECT_VERSION}")
    target_link_libraries(p2000t-no-signal-screen-test PRIVATE Qt6::Widgets)
    if(NOT MSVC)
        target_compile_options(p2000t-no-signal-screen-test PRIVATE
            -Wall -Wextra -Wpedantic)
    endif()
    add_test(NAME no-signal-screen-composition
        COMMAND p2000t-no-signal-screen-test)

    qt_add_executable(p2000t-stream-metrics-test
        ../tests/stream_metrics_test.cpp
        stream_metrics.cpp
        stream_metrics.h
    )
    target_include_directories(p2000t-stream-metrics-test PRIVATE ${CMAKE_CURRENT_LIST_DIR})
    target_link_libraries(p2000t-stream-metrics-test PRIVATE Qt6::Widgets)
    add_test(NAME stream-metrics COMMAND p2000t-stream-metrics-test)
    set_tests_properties(stream-metrics PROPERTIES ENVIRONMENT "QT_QPA_PLATFORM=offscreen")

    qt_add_executable(p2000t-frame-view-test
        ../tests/frame_view_test.cpp
        frame_view.cpp
        frame_view.h
    )
    target_include_directories(p2000t-frame-view-test PRIVATE ${CMAKE_CURRENT_LIST_DIR})
    target_link_libraries(p2000t-frame-view-test PRIVATE Qt6::Widgets)
    foreach(scale IN ITEMS 1 1.25 1.5 2)
        add_test(NAME frame-view-scale-${scale} COMMAND p2000t-frame-view-test)
        set_tests_properties(frame-view-scale-${scale} PROPERTIES
            ENVIRONMENT "QT_QPA_PLATFORM=offscreen;QT_SCALE_FACTOR=${scale}")
    endforeach()
endif()
