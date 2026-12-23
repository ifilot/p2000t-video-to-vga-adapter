/*
 * SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include <algorithm>
#include <cstdio>

#include <QApplication>
#include <QPixmap>
#include <QtMath>

#include "frame_view.h"

namespace {

QRect pictureBounds(const QImage &image) {
    int left = image.width();
    int top = image.height();
    int right = -1;
    int bottom = -1;
    for (int y = 0; y < image.height(); ++y) {
        const auto *pixels = reinterpret_cast<const QRgb *>(image.constScanLine(y));
        for (int x = 0; x < image.width(); ++x) {
            if (pixels[x] != qRgb(0, 0, 0)) {
                left = std::min(left, x);
                top = std::min(top, y);
                right = std::max(right, x);
                bottom = y;
            }
        }
    }
    return QRect(QPoint(left, top), QPoint(right, bottom));
}

QImage render(QWidget &window) {
    return window.grab().toImage().convertToFormat(QImage::Format_RGB32);
}

} // namespace

int main(int argc, char **argv) {
    QApplication app(argc, argv);
    QWidget window;
    QPalette palette = window.palette();
    palette.setColor(QPalette::Window, Qt::black);
    window.setPalette(palette);
    window.setAutoFillBackground(true);
    window.resize(766, 680);

    FrameView view(&window);
    // At 125% and 150% this begins between physical pixels.
    view.setGeometry(7, 11, 744, 656);
    QImage pattern(480, 480, QImage::Format_RGB32);
    for (int y = 0; y < pattern.height(); ++y) {
        auto *row = reinterpret_cast<QRgb *>(pattern.scanLine(y));
        for (int x = 0; x < pattern.width(); ++x) {
            row[x] = ((x + y) & 1) != 0 ? qRgb(255, 0, 0) : qRgb(0, 128, 255);
        }
    }
    view.setFrame(pattern);
    window.show();
    app.processEvents();

    const qreal dpr = view.devicePixelRatioF();
    if (!qFuzzyCompare(dpr, qEnvironmentVariable("QT_SCALE_FACTOR").toDouble())) {
        std::fputs("The requested display scale was not applied\n", stderr);
        return 1;
    }
    const QImage painted = render(window);
    const QRect pixels = pictureBounds(painted);
    const int zoom = qFloor(view.height() * dpr / pattern.height());
    if (pixels.size() != pattern.size() * zoom) {
        std::fprintf(stderr, "Expected %dx zoom at %g, got a %dx%d picture\n",
                     zoom, dpr, pixels.width(), pixels.height());
        return 1;
    }
    for (int y = 0; y < pixels.height(); ++y) {
        for (int x = 0; x < pixels.width(); ++x) {
            if (painted.pixel(pixels.x() + x, pixels.y() + y) !=
                pattern.pixel(x / zoom, y / zoom)) {
                std::fprintf(stderr, "Uneven pixels at %g display scale\n", dpr);
                return 1;
            }
        }
    }

    view.setFitToWindow(true);
    const QRect fitted = pictureBounds(render(window));
    if (fitted.width() != fitted.height() || fitted.height() <= pixels.height() ||
        qAbs(fitted.height() - view.height() * dpr) > 2.0) {
        std::fputs("Fit to window did not fill the available height\n", stderr);
        return 1;
    }

    view.setFitToWindow(false);
    if (dpr == 1.0) {
        view.resize(520, 500);
        QImage artwork(640, 480, QImage::Format_RGB32);
        artwork.fill(Qt::white);
        view.setFrame(artwork);
        const QRect reduced = pictureBounds(render(window));
        if (reduced.size() != QSize(520, 390)) {
            std::fputs("The no-signal artwork was clipped in a small window\n", stderr);
            return 1;
        }
    }
    return 0;
}
