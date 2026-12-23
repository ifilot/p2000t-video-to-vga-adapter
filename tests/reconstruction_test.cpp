/*
 * SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include <cstdint>
#include <cstdio>
#include <initializer_list>

#include "p2000t_reconstruction.h"
#include "p2000t_palette.h"

static bool checkBlackEdges() {
    // Both DIN mappings, including neighborhoods crossing a packed word.
    for (unsigned black = 13; black <= 14; ++black) {
        for (unsigned left = 0; left < 16; ++left) {
            for (unsigned right = 0; right < 16; ++right) {
                const unsigned litLeft = black ^ left;
                const unsigned litRight = black ^ right;
                const bool validColors = ((litLeft | litRight) & ~black) == 0;
                for (unsigned x = 0; x < 16; ++x) {
                    std::uint32_t line[2] = {};
                    auto sample = [&](unsigned i) {
                        return i < x ? left : i == x ? black : right;
                    };
                    for (unsigned i = 0; i < 16; ++i)
                        line[i / 8] = (line[i / 8] << 4) | sample(i);
                    p2000t_repair_black_edges(line, 2, black);
                    const bool repair = validColors && litLeft && litRight &&
                                        !(litLeft & litRight) && x >= 2 &&
                                        x <= 12 && x % 2 == 0;
                    for (unsigned i = 0; i < 16; ++i) {
                        if (p2000t_packed_sample(line[i / 8], i % 8) !=
                            (repair && i == x ? right : sample(i)))
                            return false;
                    }
                }
            }
        }
    }
    // Green to magenta on the mirrored board. Preserve a whole black dot,
    // unstable neighbors on either side, and a center with sync asserted.
    const std::uint32_t unchanged[] = {0x5555dd88u, 0x5585d888u, 0x5555d858u,
                                       0x5555f888u};
    for (auto word : unchanged) {
        auto line = word;
        p2000t_repair_black_edges(&line, 1, 13);
        if (line != word)
            return false;
    }
    // The first half-dot can contain only some of the new color channels.
    std::uint32_t greenToPink = 0x5555c888u;
    p2000t_repair_black_edges(&greenToPink, 1, 13);
    if (greenToPink != 0x55558888u)
        return false;
    for (unsigned first : {4u, 5u}) {
        std::uint32_t whiteBorder[] = {0xddddddddu, 0xdd000000u | first << 20u,
                                       0u, 0u};
        p2000t_repair_black_edges(whiteBorder, 4, 13);
        if (whiteBorder[1] != 0xddd00000u)
            return false;
    }
    // Only align an even start with enough black and solid samples.
    // Include a sync bit in the solid run as a negative control.
    for (unsigned x = 8; x <= 18; ++x) {
        for (unsigned length = 12; length <= 16; ++length) {
            for (unsigned color = 0; color <= 2; ++color) {
                std::uint32_t line[4] = {};
                auto sample = [&](unsigned i) {
                    return i < x ? 13u : i < x + length ? color : 8u;
                };
                for (unsigned i = 0; i < 32; ++i)
                    line[i / 8] = (line[i / 8] << 4) | sample(i);
                p2000t_repair_black_edges(line, 4, 13);
                const bool align = x >= 10 && x <= 16 && x % 2 == 0 &&
                                   length == 16 && color != 2;
                for (unsigned i = 0; i < 32; ++i) {
                    if (p2000t_packed_sample(line[i / 8], i % 8) !=
                        (align && i == x ? 13u : sample(i)))
                        return false;
                }
            }
        }
    }
    // Solid cross sections of the ship moving over a black background.
    for (unsigned width : {18u, 30u, 42u}) {
        std::uint32_t line[8] = {};
        for (unsigned i = 0; i < 64; ++i)
            line[i / 8] = (line[i / 8] << 4) |
                          (i >= 16 && i < 16 + width ? 12u : 13u);
        p2000t_repair_black_edges(line, 8, 13);
        for (unsigned i = 0; i < 64; ++i) {
            if (p2000t_packed_sample(line[i / 8], i % 8) !=
                (i >= 16 && i < 16 + width ? 12u : 13u))
                return false;
        }
    }
    return true;
}

int main() {
    for (unsigned channel = 0; channel < 4; ++channel) {
        for (unsigned pattern = 0; pattern < 256; ++pattern) {
            std::uint32_t samples = 0;
            for (unsigned bit = 0; bit < 8; ++bit)
                samples |= ((pattern >> bit) & 1u) << (bit * 4 + channel);
            if (p2000t_channel_byte(~samples, channel) != pattern ||
                p2000t_channel_byte(samples, channel) != (pattern ^ 255u)) {
                std::fputs("USB RGB bitplane packing failed\n", stderr);
                return 1;
            }
        }
    }
    if (!checkBlackEdges()) {
        std::fputs("Black edge repair failed\n", stderr);
        return 1;
    }
    {
        uint16_t colors[P2000T_CONTROL_PALETTE_COLORS] = {};
        if (p2000t_palette_has_visible_source_color(colors)) {
            std::fputs("All-black palette was accepted\n", stderr);
            return 1;
        }
        colors[0] = 0x0fffu;
        if (p2000t_palette_has_visible_source_color(colors)) {
            std::fputs("Background-only palette was accepted\n", stderr);
            return 1;
        }
        colors[7] = 0x0001u;
        if (!p2000t_palette_has_visible_source_color(colors)) {
            std::fputs("Visible source palette was rejected\n", stderr);
            return 1;
        }
    }
    for (std::uint8_t first = 0; first < 16u; ++first) {
        for (std::uint8_t second = 0; second < 16u; ++second) {
            for (std::uint8_t next = 0; next < 16u; ++next) {
                const std::uint8_t selected =
                    p2000t_guarded_second_tap(first, second, next);
                const std::uint8_t expected =
                    second != first && second != next ? first : second;
                if (selected != expected ||
                    (selected != first && selected != second)) {
                    std::fprintf(
                        stderr, "Guard failed for first=%u second=%u next=%u\n",
                        first, second, next);
                    return 1;
                }
            }
        }
    }

    /* White -> cyan transient -> blue rejects the third color. */
    if (p2000t_guarded_second_tap(7u, 3u, 1u) != 7u) {
        std::fputs("White/cyan/blue transient was not rejected\n", stderr);
        return 1;
    }
    /* A genuine transition represented by the next dot remains intact. */
    if (p2000t_guarded_second_tap(7u, 1u, 1u) != 1u) {
        std::fputs("Genuine transition was rejected\n", stderr);
        return 1;
    }
    /* A settled dot is unchanged. */
    if (p2000t_guarded_second_tap(1u, 1u, 7u) != 1u) {
        std::fputs("Settled dot changed\n", stderr);
        return 1;
    }

    const std::uint32_t word = 0x73112225u;
    const std::uint32_t nextWord = 0x45566778u;
    if (p2000t_packed_sample(word, 0u) != 7u ||
        p2000t_packed_sample(word, 7u) != 5u) {
        std::fputs("Packed sample extraction failed\n", stderr);
        return 1;
    }
    /* Dot zero sees 7 -> 3 -> 1 and rejects the transient 3. */
    if (p2000t_guarded_tap_from_words(word, nextWord, 0u, true) != 7u) {
        std::fputs("Packed transient rejection failed\n", stderr);
        return 1;
    }
    /* Dot three crosses the packed-word boundary to nextWord's first tap. */
    if (p2000t_guarded_tap_from_words(word, nextWord, 3u, true) != 2u) {
        std::fputs("Packed word-boundary guard failed\n", stderr);
        return 1;
    }
    /* Without another word, the final second tap is retained. */
    if (p2000t_guarded_tap_from_words(word, 0u, 3u, false) != 5u) {
        std::fputs("Final-dot handling failed\n", stderr);
        return 1;
    }

    if (p2000t_window_reconstruct(1u, 1u, 7u,
                                  P2000T_WINDOW_POLICY_COLOR_EARLY) != 1u ||
        p2000t_window_reconstruct(1u, 7u, 7u,
                                  P2000T_WINDOW_POLICY_COLOR_EARLY) != 7u ||
        p2000t_window_reconstruct(1u, 7u, 1u,
                                  P2000T_WINDOW_POLICY_COLOR_LATE) != 1u) {
        std::fputs("Atomic window majority failed\n", stderr);
        return 1;
    }
    if (p2000t_window_reconstruct(1u, 3u, 7u, P2000T_WINDOW_POLICY_CENTER) !=
            3u ||
        p2000t_window_reconstruct(
            1u, 3u, 7u, P2000T_WINDOW_POLICY_CHANNEL_MAJORITY) != 3u ||
        p2000t_window_reconstruct(1u, 3u, 7u,
                                  P2000T_WINDOW_POLICY_COLOR_EARLY) != 1u ||
        p2000t_window_reconstruct(1u, 3u, 7u,
                                  P2000T_WINDOW_POLICY_COLOR_LATE) != 7u) {
        std::fputs("All-distinct window policy failed\n", stderr);
        return 1;
    }

    std::uint32_t lookup[4096] = {};
    for (unsigned packed = 0; packed < 4096u; ++packed) {
        lookup[packed] = p2000t_window_lookup_entry(
            static_cast<std::uint8_t>(packed >> 8u),
            static_cast<std::uint8_t>(packed >> 4u),
            static_cast<std::uint8_t>(packed), P2000T_WINDOW_POLICY_COLOR_EARLY,
            0u, 1u, 2u);
    }
    const std::uint8_t samples[24] = {
        1, 1, 7, 1, 7, 7, 1, 7, 1, 1, 3, 7, 2, 2, 2, 4, 5, 4, 6, 6, 0, 7, 3, 1,
    };
    std::uint32_t packedWords[3] = {};
    for (unsigned sample = 0; sample < 24u; ++sample) {
        packedWords[sample / 8u] |= static_cast<std::uint32_t>(samples[sample])
                                    << (28u - (sample % 8u) * 4u);
    }
    p2000t_reconstruction_diagnostics_t diagnostics = {};
    std::uint8_t uncertainty = 0u;
    const std::uint32_t reconstructed =
        p2000t_reconstruct_window_group_with_evidence(
            packedWords[0], packedWords[1], packedWords[2], lookup,
            &diagnostics, &uncertainty);
    if (reconstructed != 0x17112467u || diagnostics.ambiguous_samples != 2u ||
        diagnostics.corrected_samples != 4u || uncertainty != 0xf7u) {
        std::fprintf(stderr,
                     "Packed window reconstruction failed: %08x, %u/%u/%02x\n",
                     reconstructed, diagnostics.corrected_samples,
                     diagnostics.ambiguous_samples, uncertainty);
        return 1;
    }
    p2000t_reconstruction_diagnostics_t directDiagnostics = {};
    std::uint8_t directUncertainty = 0u;
    const std::uint32_t direct = p2000t_reconstruct_window_group_direct(
        packedWords[0], packedWords[1], packedWords[2],
        P2000T_WINDOW_POLICY_COLOR_EARLY, &directDiagnostics,
        &directUncertainty, 0u, 1u, 2u);
    if (direct != reconstructed ||
        directDiagnostics.corrected_samples !=
            diagnostics.corrected_samples ||
        directDiagnostics.ambiguous_samples !=
            diagnostics.ambiguous_samples ||
        directDiagnostics.red_corrections != diagnostics.red_corrections ||
        directDiagnostics.green_corrections !=
            diagnostics.green_corrections ||
        directDiagnostics.blue_corrections != diagnostics.blue_corrections ||
        directUncertainty != uncertainty) {
        std::fputs("Direct window reconstruction differs from lookup\n",
                   stderr);
        return 1;
    }

    if (p2000t_guard_uncertain_pair(0x17u, 0u) != 0x17u ||
        p2000t_guard_uncertain_pair(0x17u, 1u) != 0x11u ||
        p2000t_guard_uncertain_pair(0x17u, 2u) != 0x77u ||
        p2000t_guard_uncertain_pair(0x17u, 3u) != 0x17u ||
        p2000t_guard_uncertain_pair(0x77u, 2u) != 0x77u) {
        std::fputs("Confidence guard changed unsupported pair evidence\n",
                   stderr);
        return 1;
    }
    if (p2000t_guard_uncertain_pairs(0x12345678u, 0x93u) != 0x22335678u) {
        std::fputs("Packed confidence guard failed\n", stderr);
        return 1;
    }
    return 0;
}
