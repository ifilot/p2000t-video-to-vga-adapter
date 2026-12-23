/*
 * SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef P2000T_STREAM_METRICS_H
#define P2000T_STREAM_METRICS_H

#include <deque>

#include <QWidget>

class StreamGraph;

/** Recent delivery metrics based on the viewer's monotonic clock. */
class StreamMetrics final : public QWidget {
  public:
    static constexpr int SampleIntervalMs = 250;

    explicit StreamMetrics(QWidget *parent = nullptr);

    void recordFrame(qint64 receivedAt);
    void sample(qint64 now);
    void reset();
    qint64 lastFrameAt() const { return last_frame_at_; }

  private:
    StreamGraph *fps_;
    StreamGraph *gap_;
    std::deque<qint64> recent_frames_;
    qint64 first_frame_at_ = -1;
    qint64 last_frame_at_ = -1;
    qint64 peak_gap_ = 0;
};

#endif
