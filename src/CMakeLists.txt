# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: GPL-3.0-or-later

set(FIRMWARE_TARGET p2000t_vid2vga_firmware)

set(NO_CONNECTION_IMAGE_ASSEMBLIES)
function(embed_no_connection_image symbol relative_source)
    set(NO_CONNECTION_IMAGE_SYMBOL "${symbol}")
    set(NO_CONNECTION_IMAGE_SOURCE "${CMAKE_SOURCE_DIR}/${relative_source}")
    set(NO_CONNECTION_IMAGE_ASSEMBLY
        "${CMAKE_CURRENT_BINARY_DIR}/${symbol}.S")
    if(NOT EXISTS "${NO_CONNECTION_IMAGE_SOURCE}")
        message(FATAL_ERROR
            "No-connection artwork not found: ${NO_CONNECTION_IMAGE_SOURCE}")
    endif()
    configure_file(no_connection_image.S.in
        "${NO_CONNECTION_IMAGE_ASSEMBLY}" @ONLY)
    set_source_files_properties("${NO_CONNECTION_IMAGE_ASSEMBLY}" PROPERTIES
        OBJECT_DEPENDS "${NO_CONNECTION_IMAGE_SOURCE}"
    )
    list(APPEND NO_CONNECTION_IMAGE_ASSEMBLIES
        "${NO_CONNECTION_IMAGE_ASSEMBLY}")
    set(NO_CONNECTION_IMAGE_ASSEMBLIES
        "${NO_CONNECTION_IMAGE_ASSEMBLIES}" PARENT_SCOPE)
endfunction()

embed_no_connection_image(no_connection_image_green_phosphor
    "assets/no_connection/green_phosphor.idx4")
embed_no_connection_image(no_connection_image_synthwave
    "assets/no_connection/synthwave.idx4")
embed_no_connection_image(no_connection_image_beacon
    "assets/no_connection/beacon.idx4")

add_executable(${FIRMWARE_TARGET}
    firmware.c
    p2000t_calibration.c
    ${NO_CONNECTION_IMAGE_ASSEMBLIES}
    p2000t_capture.c
    p2000t_settings.c
    p2000t_usb_stream.c
    p2000t_video_renderer.c
)

# Only Pico 2 has the PIO2 diagnostics and large window capture scratchpad.
if(PICO_BOARD STREQUAL "pico2")
    # Core 1 repeatedly takes scanvideo's free-list lock while core 0
    # sleeps. Space the SDK's byte-sized exclusive accesses apart so the
    # timer lock and video locks cannot share a 16-byte region.
    target_compile_definitions(${FIRMWARE_TARGET} PRIVATE
        "SW_SPIN_LOCK_TYPE=volatile uint32_t")
    target_sources(${FIRMWARE_TARGET} PRIVATE
        p2000t_diagnostics.c
        p2000t_shared_scratch.c
    )
endif()

target_include_directories(${FIRMWARE_TARGET} PRIVATE
    ${CMAKE_CURRENT_LIST_DIR}
)

set_target_properties(${FIRMWARE_TARGET} PROPERTIES
    OUTPUT_NAME "p2000t-vid2vga-firmware"
)

pico_generate_pio_header(${FIRMWARE_TARGET}
    ${CMAKE_CURRENT_LIST_DIR}/p2000t_capture.pio
)

if(PICO_BOARD STREQUAL "pico2")
    pico_generate_pio_header(${FIRMWARE_TARGET}
        ${CMAKE_CURRENT_LIST_DIR}/p2000t_diagnostics.pio
    )
endif()

# Pico W reuses the WAIT-based sync program with just two samples per dot.
if(PICO_BOARD STREQUAL "pico2" OR PICO_BOARD STREQUAL "pico_w")
    pico_generate_pio_header(${FIRMWARE_TARGET}
        ${CMAKE_CURRENT_LIST_DIR}/p2000t_window_capture.pio
    )
endif()

target_link_libraries(${FIRMWARE_TARGET} PRIVATE
    pico_stdlib
    pico_stdio_usb
    pico_multicore
    pico_flash
    pico_scanvideo_dpi
    hardware_clocks
    hardware_dma
    hardware_flash
    hardware_pio
    hardware_pwm
    hardware_sync
    hardware_vreg
    hardware_watchdog
    pico_bootrom
)

pico_set_program_version(${FIRMWARE_TARGET} "${PROJECT_VERSION}")
if(PICO_BOARD STREQUAL "pico_w")
    # One 126 MHz tick later stabilizes green-to-magenta transitions.
    target_compile_definitions(${FIRMWARE_TARGET} PRIVATE P2000T_PICO_W_PHASE=1)
endif()
if(PICO_BOARD STREQUAL "pico_w" OR
   (PICO_BOARD STREQUAL "pico2" AND P2000T_WINDOW_CAPTURE_ENABLED))
    target_compile_definitions(${FIRMWARE_TARGET} PRIVATE P2000T_EDGE_CORRECTION=1)
endif()

target_compile_definitions(${FIRMWARE_TARGET} PRIVATE
    P2000T_VID2VGA_VERSION="${PROJECT_VERSION}"

    # Core 0 can take nested USB, capture DMA and VGA interrupts.
    # Reserve its dedicated 4 KiB scratch bank without growing the heap.
    PICO_STACK_SIZE=0x1000
    PICO_CORE1_STACK_SIZE=0x800

    PICO_SCANVIDEO_COLOR_PIN_BASE=0
    PICO_SCANVIDEO_COLOR_PIN_COUNT=12
    PICO_SCANVIDEO_SYNC_PIN_BASE=12

    PICO_SCANVIDEO_DPI_PIXEL_RSHIFT=0
    PICO_SCANVIDEO_DPI_PIXEL_GSHIFT=4
    PICO_SCANVIDEO_DPI_PIXEL_BSHIFT=8
    PICO_SCANVIDEO_DPI_PIXEL_RCOUNT=4
    PICO_SCANVIDEO_DPI_PIXEL_GCOUNT=4
    PICO_SCANVIDEO_DPI_PIXEL_BCOUNT=4

    PICO_SCANVIDEO_MAX_SCANLINE_BUFFER_WORDS=323
)

if(PICO_BOARD STREQUAL "pico2")
    target_compile_definitions(${FIRMWARE_TARGET} PRIVATE
        PICO_SCANVIDEO_SCANLINE_BUFFER_COUNT=8
        PICO_STDIO_USB_LOW_PRIORITY_IRQ=51
        CFG_TUD_CDC_RX_BUFSIZE=256
        CFG_TUD_CDC_TX_BUFSIZE=4096
        CFG_TUD_CDC_EP_BUFSIZE=64
        P2000T_WINDOW_CAPTURE_ENABLED=$<BOOL:${P2000T_WINDOW_CAPTURE_ENABLED}>
    )
else()
    # Reserve room for the planar USB frame and scanvideo's heap buffers.
    target_compile_definitions(${FIRMWARE_TARGET} PRIVATE
        PICO_SCANVIDEO_SCANLINE_BUFFER_COUNT=6
        PICO_STDIO_USB_LOW_PRIORITY_IRQ=31
        CFG_TUD_CDC_RX_BUFSIZE=256
        CFG_TUD_CDC_TX_BUFSIZE=1024
        CFG_TUD_CDC_EP_BUFSIZE=64
    )
endif()

if(P2000T_PROTOTYPE_V1_MIRRORED_DIN)
    target_compile_definitions(${FIRMWARE_TARGET} PRIVATE
        P2000T_PROTOTYPE_V1_MIRRORED_DIN=1)
else()
    target_compile_definitions(${FIRMWARE_TARGET} PRIVATE
        P2000T_PROTOTYPE_V1_MIRRORED_DIN=0)
endif()

set_source_files_properties(
    firmware.c
    p2000t_calibration.c
    p2000t_capture.c
    p2000t_settings.c
    p2000t_usb_stream.c
    p2000t_video_renderer.c
    PROPERTIES
    COMPILE_OPTIONS "-Wall;-Wextra;-Wpedantic"
)

if(PICO_BOARD STREQUAL "pico2")
    set_source_files_properties(
        p2000t_diagnostics.c
        p2000t_shared_scratch.c
        PROPERTIES COMPILE_OPTIONS "-Wall;-Wextra;-Wpedantic"
    )
endif()

pico_enable_stdio_uart(${FIRMWARE_TARGET} 0)
pico_enable_stdio_usb(${FIRMWARE_TARGET} 1)
pico_add_extra_outputs(${FIRMWARE_TARGET})
