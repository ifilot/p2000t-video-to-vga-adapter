/*
 * SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include <array>
#include <cstdio>

#include <QImage>

#include "no_signal_screen.h"
#include "p2000t_control_protocol.h"
#include "p2000t_stream_protocol.h"

namespace {

bool hasWhitePixels(const QImage &image, int top, int height) {
    for (int y = top; y < top + height; ++y) {
        for (int x = 0; x < image.width(); ++x) {
            if (image.pixel(x, y) == qRgb(255, 255, 255)) {
                return true;
            }
        }
    }
    return false;
}

}  // namespace

int main() {
    static_assert(int(P2000T_CONTROL_DEFAULT_ARTWORK) ==
                  int(P2000T_STREAM_ARTWORK_BEACON));
    const std::array<quint8, P2000T_STREAM_ARTWORK_COUNT> artworks = {
        P2000T_STREAM_ARTWORK_GREEN_PHOSPHOR,
        P2000T_STREAM_ARTWORK_SYNTHWAVE,
        P2000T_STREAM_ARTWORK_BEACON,
    };
    std::array<QImage, P2000T_STREAM_ARTWORK_COUNT> images;
    for (std::size_t index = 0; index < artworks.size(); ++index) {
        images[index] = renderP2000tNoSignalScreen(artworks[index]);
        const bool beacon = artworks[index] == P2000T_STREAM_ARTWORK_BEACON;
        if (images[index].size() != QSize(640, 480) ||
            !hasWhitePixels(images[index], beacon ? 8 : 6, beacon ? 28 : 14) ||
            !hasWhitePixels(images[index], beacon ? 42 : 26, 14) ||
            !hasWhitePixels(images[index], beacon ? 448 : 392, beacon ? 14 : 28) ||
            !hasWhitePixels(images[index], beacon ? 408 : 434, beacon ? 28 : 14)) {
            std::fprintf(stderr,
                         "No-signal composition failed for artwork %zu\n",
                         index);
            return 1;
        }
    }
    // The top-left P and bottom-left N reach the full enlarged bounds.
    const auto &beacon = images[P2000T_STREAM_ARTWORK_BEACON];
    if (beacon.pixel(154, 8) != qRgb(255, 255, 255) ||
        beacon.pixel(127, 435) != qRgb(255, 255, 255)) {
        std::fputs("Beacon lettering has the wrong size or position\n", stderr);
        return 1;
    }
    // No plug above the status. Check the first slash and hyphen in the URL.
    if (hasWhitePixels(beacon, 392, 16) ||
        beacon.pixel(179, 448) != qRgb(255, 255, 255) ||
        beacon.pixel(339, 454) != qRgb(255, 255, 255)) {
        std::fputs("Beacon footer is missing or misplaced\n", stderr);
        return 1;
    }
    if (images[0] == images[1] || images[0] == images[2] ||
        images[1] == images[2]) {
        std::fputs("No-signal artwork resources are not unique\n", stderr);
        return 1;
    }
    const auto amber = renderP2000tNoSignalScreen(
        P2000T_STREAM_ARTWORK_BEACON, false, QStringLiteral("0.4.1"));
    const QImage amberResource(
        QStringLiteral(":/no_connection/amber_circuit.png"));
    if (p2000tArtworkName(P2000T_STREAM_ARTWORK_BEACON, false) !=
            QStringLiteral("Amber circuit") ||
        amberResource.size() != amber.size() ||
        amber.pixel(0, 100) != amberResource.pixel(0, 100) ||
        !hasWhitePixels(amber, 392, 28) ||
        amber ==
            renderP2000tNoSignalScreen(P2000T_STREAM_ARTWORK_BEACON, false)) {
        std::fputs("Legacy artwork or firmware version is missing\n", stderr);
        return 1;
    }
    return 0;
}
