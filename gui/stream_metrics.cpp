/*
 * SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include "stream_metrics.h"

#include <algorithm>

#include <QHBoxLayout>
#include <QPainter>
#include <QPainterPath>

namespace {

constexpr qint64 kFpsWindowMs = 1000;
constexpr std::size_t kGraphSamples = 15000 / StreamMetrics::SampleIntervalMs;

} // namespace

class StreamGraph final : public QWidget {
  public:
    StreamGraph(const QString &label, double maximum, QWidget *parent)
        : QWidget(parent), label_(label), maximum_(maximum) {
        setSizePolicy(QSizePolicy::Fixed, QSizePolicy::Fixed);
        setAccessibleName(label_);
    }

    QSize sizeHint() const override {
        const QFontMetrics text(font());
        const int labelWidth = text.horizontalAdvance(label_);
        QFont valueFont = font();
        valueFont.setBold(true);
        const QFontMetrics valueText(valueFont);
        const int valueWidth =
            valueText.horizontalAdvance(QStringLiteral("   9999.9 s"));
        return {std::max(132, labelWidth + valueWidth + 16), text.height() + 26};
    }

    void append(double value, const QString &display) {
        if (samples_.size() == kGraphSamples) {
            samples_.pop_front();
        }
        samples_.push_back(value);
        value_ = display;
        setAccessibleDescription(value_);
        update();
    }

    void clear() {
        samples_.clear();
        value_ = QStringLiteral("—");
        setAccessibleDescription({});
        update();
    }

  protected:
    void paintEvent(QPaintEvent *) override {
        QPainter painter(this);
        painter.setRenderHint(QPainter::Antialiasing);
        const auto colors = palette();
        const QColor accent = colors.color(QPalette::Highlight);
        const QRectF card = QRectF(rect()).adjusted(0.5, 0.5, -0.5, -0.5);
        painter.setPen(colors.color(QPalette::Mid));
        painter.setBrush(colors.color(QPalette::Base));
        painter.drawRoundedRect(card, 5, 5);

        const QRectF header(8, 3, width() - 16, fontMetrics().height());
        painter.setPen(colors.color(QPalette::Text));
        painter.drawText(header, Qt::AlignLeft | Qt::AlignVCenter, label_);
        QFont valueFont = font();
        valueFont.setBold(true);
        painter.setFont(valueFont);
        painter.drawText(header, Qt::AlignRight | Qt::AlignVCenter, value_);

        const QRectF plot(8, header.bottom() + 3, width() - 16,
                          height() - header.bottom() - 9);
        painter.setPen(colors.color(QPalette::Mid));
        painter.drawLine(plot.bottomLeft(), plot.bottomRight());
        if (samples_.empty()) {
            return;
        }
        const double step = plot.width() / (kGraphSamples - 1);
        const double left = plot.right() - step * (samples_.size() - 1);
        QPainterPath trace;
        for (std::size_t index = 0; index < samples_.size(); ++index) {
            const double level = std::clamp(samples_[index] / maximum_, 0.0, 1.0);
            const QPointF point(left + step * index,
                                plot.bottom() - level * plot.height());
            if (index == 0) {
                trace.moveTo(point);
            } else {
                trace.lineTo(point);
            }
        }
        QPainterPath fill = trace;
        fill.lineTo(plot.bottomRight());
        fill.lineTo(left, plot.bottom());
        fill.closeSubpath();
        QColor shade = accent;
        shade.setAlpha(45);
        painter.fillPath(fill, shade);
        painter.setPen(QPen(accent, 1.5));
        painter.drawPath(trace);
        painter.setBrush(accent);
        painter.drawEllipse(trace.currentPosition(), 1.8, 1.8);
    }

  private:
    QString label_;
    QString value_ = QStringLiteral("—");
    double maximum_;
    std::deque<double> samples_;
};

StreamMetrics::StreamMetrics(QWidget *parent)
    : QWidget(parent),
      fps_(new StreamGraph(QStringLiteral("Viewer FPS"), 30.0, this)),
      gap_(new StreamGraph(QStringLiteral("Frame gap"), 200.0, this)) {
    auto *layout = new QHBoxLayout(this);
    layout->setContentsMargins(0, 2, 0, 2);
    layout->setSpacing(6);
    layout->addWidget(fps_);
    layout->addWidget(gap_);
    fps_->setToolTip(QStringLiteral(
        "Valid frames received over the last second.\n"
        "The graph shows about 15 seconds of history, up to 30 FPS."));
    gap_->setToolTip(QStringLiteral(
        "Longest wait between valid frames in the latest quarter-second.\n"
        "Spikes show uneven delivery. The graph tops out at 200 ms."));
    hide();
}

void StreamMetrics::recordFrame(qint64 receivedAt) {
    if (last_frame_at_ < 0) {
        first_frame_at_ = receivedAt;
        show();
    } else {
        peak_gap_ = std::max(peak_gap_, receivedAt - last_frame_at_);
    }
    last_frame_at_ = receivedAt;
    recent_frames_.push_back(receivedAt);
}

void StreamMetrics::sample(qint64 now) {
    if (last_frame_at_ < 0) {
        return;
    }
    while (!recent_frames_.empty() &&
           recent_frames_.front() <= now - kFpsWindowMs) {
        recent_frames_.pop_front();
    }
    if (now - first_frame_at_ >= kFpsWindowMs) {
        const auto count = static_cast<qulonglong>(recent_frames_.size());
        fps_->append(static_cast<double>(count), QString::number(count));
    }
    const qint64 gap = std::max(peak_gap_, now - last_frame_at_);
    const QString display = gap < 1000
                                ? QStringLiteral("%1 ms").arg(gap)
                                : QStringLiteral("%1 s").arg(gap / 1000.0, 0, 'f', 1);
    gap_->append(static_cast<double>(gap), display);
    peak_gap_ = 0;
}

void StreamMetrics::reset() {
    hide();
    fps_->clear();
    gap_->clear();
    recent_frames_.clear();
    first_frame_at_ = -1;
    last_frame_at_ = -1;
    peak_gap_ = 0;
}
