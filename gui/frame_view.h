/*
 * SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef P2000T_FRAME_VIEW_H
#define P2000T_FRAME_VIEW_H

#include <QImage>
#include <QWidget>

class FrameView final : public QWidget {
  public:
    explicit FrameView(QWidget *parent = nullptr);

    void setFrame(const QImage &frame);
    void setFitToWindow(bool fit);
    QSize sizeHint() const override;

  protected:
    void paintEvent(QPaintEvent *) override;

  private:
    QImage frame_;
    bool fit_to_window_ = false;
};

#endif
