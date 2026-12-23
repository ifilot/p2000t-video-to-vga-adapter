/*
 * SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include "frame_view.h"

#include <algorithm>

#include <QPainter>
#include <QtMath>

FrameView::FrameView(QWidget *parent) : QWidget(parent) {
    setMinimumSize(480, 480);
    setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Expanding);
}

void FrameView::setFrame(const QImage &frame) {
    frame_ = frame;
    update();
}

void FrameView::setFitToWindow(bool fit) {
    fit_to_window_ = fit;
    update();
}

QSize FrameView::sizeHint() const {
    return QSize(720, 720);
}

void FrameView::paintEvent(QPaintEvent *) {
    QPainter painter(this);
    painter.fillRect(rect(), Qt::black);
    if (frame_.isNull()) {
        painter.setPen(Qt::white);
        painter.drawText(rect(), Qt::AlignCenter,
                         QStringLiteral("Waiting for Pico 2 capture..."));
        return;
    }

    // Work in physical pixels so fractional desktop scaling still gives
    // each image pixel an equally sized, grid-aligned block.
    const QTransform toDevice = painter.deviceTransform();
    const QRectF deviceBounds = toDevice.mapRect(QRectF(rect()));
    const QPoint origin(qCeil(deviceBounds.left()), qCeil(deviceBounds.top()));
    const QSize available(qFloor(deviceBounds.right()) - origin.x(),
                          qFloor(deviceBounds.bottom()) - origin.y());
    const int zoom = std::min(available.width() / frame_.width(),
                              available.height() / frame_.height());
    const QSize target =
        !fit_to_window_ && zoom >= 1
            ? frame_.size() * zoom
            : frame_.size().scaled(available, Qt::KeepAspectRatio);
    const QPoint offset((available.width() - target.width()) / 2,
                        (available.height() - target.height()) / 2);
    const QRectF destination =
        toDevice.inverted().mapRect(QRectF(QRect(origin + offset, target)));
    painter.setRenderHint(QPainter::SmoothPixmapTransform, false);
    painter.drawImage(destination, frame_, QRectF(frame_.rect()));
}
