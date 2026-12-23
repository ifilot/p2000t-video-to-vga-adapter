/*
 * SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include <cstdio>

#include <QApplication>

#include "stream_metrics.h"

int main(int argc, char **argv) {
    QApplication app(argc, argv);
    StreamMetrics metrics;
    const auto graphs = metrics.findChildren<QWidget *>(
        QString(), Qt::FindDirectChildrenOnly);
    if (graphs.size() != 2 || !metrics.isHidden()) {
        std::fputs("Graphs should be hidden before the first frame\n", stderr);
        return 1;
    }

    for (qint64 timestamp = 0; timestamp <= 1000; timestamp += 40) {
        metrics.recordFrame(timestamp);
    }
    metrics.sample(1000);
    if (metrics.isHidden() || graphs[0]->accessibleDescription() != "25" ||
        graphs[1]->accessibleDescription() != "40 ms") {
        std::fputs("Steady 25 FPS stream produced the wrong metrics\n", stderr);
        return 1;
    }

    metrics.sample(2100);
    if (graphs[0]->accessibleDescription() != "0" ||
        graphs[1]->accessibleDescription() != "1.1 s") {
        std::fputs("A paused stream did not show a gap and 0 FPS\n", stderr);
        return 1;
    }
    metrics.recordFrame(2140);
    metrics.recordFrame(2180);
    metrics.sample(2250);
    if (graphs[0]->accessibleDescription() != "2" ||
        graphs[1]->accessibleDescription() != "1.1 s") {
        std::fputs("A recovered stream lost the peak frame gap\n", stderr);
        return 1;
    }

    metrics.reset();
    metrics.recordFrame(3000);
    metrics.sample(3000);
    if (metrics.lastFrameAt() != 3000 ||
        !graphs[0]->accessibleDescription().isEmpty() ||
        graphs[1]->accessibleDescription() != "0 ms") {
        std::fputs("Restart reused the preceding stream's metrics\n", stderr);
        return 1;
    }
    return 0;
}
