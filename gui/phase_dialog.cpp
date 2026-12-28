/* SPDX-License-Identifier: GPL-3.0-or-later */
#include "phase_dialog.h"
#include "p2000t_calibration_icon.h"

#include <QDialogButtonBox>
#include <QIcon>
#include <QLabel>
#include <QLocale>
#include <QPainter>
#include <QProgressBar>
#include <QPushButton>
#include <QRandomGenerator>
#include <QVBoxLayout>
#include <algorithm>

QIcon phaseIcon() {
    QPixmap tile(40, 40);
    tile.fill(QColor("#102636"));
    QPainter painter(&tile);
    for (unsigned y = 0; y < 16; ++y)
        for (unsigned x = 0; x < 16; ++x) {
            unsigned pixel = p2000t_calibration_pixel(x, y);
            if (pixel)
                painter.fillRect(4 + x * 2, 6 + y * 2, 2, 2,
                                 QColor((pixel & 15) * 17,
                                        ((pixel >> 4) & 15) * 17,
                                        (pixel >> 8) * 17));
        }
    painter.end();
    return QIcon(tile);
}

class PhaseChart final : public QWidget {
  public:
    explicit PhaseChart(QWidget *parent) : QWidget(parent) {
        setMinimumSize(550, 210);
        setAccessibleName(tr("Noise score by sampling phase"));
    }
    void showReport(const PhaseReport &value) {
        data_ = value;
        update();
    }

  protected:
    void paintEvent(QPaintEvent *) override {
        QPainter p(this);
        p.fillRect(rect(), QColor("#102636"));
        const QRect area = rect().adjusted(49, 39, -14, -34);
        const int pitch = area.width() / CAL_PHASE_COUNT;
        const int left = area.center().x() - pitch * CAL_PHASE_COUNT / 2;
        const int peak = std::max<int>(
            {10, data_.baseline,
             *std::max_element(data_.scores.begin(), data_.scores.end())});
        const int scale = ((peak + 9) / 10) * 10;
        p.setPen(Qt::white);
        p.drawText(14, 23,
                   tr("Noise score per 1,000 edges    ·    Lower is better"));
        for (int i = 0; i <= 2; ++i) {
            int y = area.bottom() - area.height() * i / 2;
            p.setPen(QColor("#365365"));
            p.drawLine(left, y, left + pitch * CAL_PHASE_COUNT, y);
            p.setPen(QColor("#c1d9e3"));
            p.drawText(0, y - 11, left - 7, 22,
                       Qt::AlignRight | Qt::AlignVCenter,
                       QString::number(scale * i / 2));
        }
        for (int i = 0; i < CAL_PHASE_COUNT; ++i) {
            const int phase = i + P2000T_CONTROL_MIN_PHASE;
            const int x = left + i * pitch;
            bool selected =
                (data_.state == CAL_DONE || data_.state == CAL_UNCHANGED) &&
                phase == data_.phase;
            QColor color = selected ? QColor("#ffbc36") : QColor("#53d7dd");
            if (i < data_.completed) {
                int h =
                    std::max(2, area.height() * int(data_.scores[i]) / scale);
                p.fillRect(x + 3, area.bottom() - h, pitch - 6, h, color);
            }
            p.setPen(selected ? color : QColor("#deebf1"));
            p.drawText(x - 3, area.bottom() + 4, pitch + 6, 24, Qt::AlignCenter,
                       QString::number(phase));
        }
        if (data_.edges) {
            int y = area.bottom() - area.height() * data_.baseline / scale;
            p.setPen(QPen(QColor("#ffbc36"), 1, Qt::DashLine));
            p.drawLine(left, y, left + pitch * CAL_PHASE_COUNT, y);
        }
        if (!data_.completed) {
            p.setPen(Qt::white);
            p.drawText(area, Qt::AlignCenter, tr("Waiting for measurements"));
        }
    }

  private:
    PhaseReport data_;
};

PhaseDialog::PhaseDialog(QWidget *parent) : QDialog(parent) {
    setWindowTitle(tr("Calibrate picture"));
    setWindowIcon(phaseIcon());
    auto *layout = new QVBoxLayout(this);
    layout->setSpacing(12);
    layout->setContentsMargins(18, 16, 18, 16);
    auto *header = new QHBoxLayout;
    auto *icon = new QLabel(this);
    icon->setPixmap(phaseIcon().pixmap(40, 40));
    header->addWidget(icon);
    auto *guide = new QLabel(
        tr("<b>Show the SAA5050 Engineering Test Page on your P2000T.</b><br>"
           "Several lines of still text also work. Keep the picture steady for "
           "about four seconds."),
        this);
    guide->setWordWrap(true);
    header->addWidget(guide, 1);
    layout->addLayout(header);
    status_ = new QLabel(
        tr("The Pico will test all 21 phases. Edges may shimmer briefly."),
        this);
    status_->setWordWrap(true);
    layout->addWidget(status_);
    progress_ = new QProgressBar(this);
    progress_->setRange(0, CAL_PHASE_COUNT);
    progress_->setValue(0);
    progress_->setFormat(tr("%v of %m phases"));
    layout->addWidget(progress_);
    chart_ = new PhaseChart(this);
    layout->addWidget(chart_, 1);
    numbers_ = new QLabel(tr("The dashed line marks the starting score. Gold "
                             "marks the final phase."),
                          this);
    numbers_->setWordWrap(true);
    layout->addWidget(numbers_);
    auto *buttons = new QDialogButtonBox(this);
    start_ = buttons->addButton(tr("Start calibration"),
                                QDialogButtonBox::ActionRole);
    close_ = buttons->addButton(QDialogButtonBox::Close);
    start_->setDefault(true);
    layout->addWidget(buttons);
    connect(start_, &QPushButton::clicked, this, &PhaseDialog::start);
    connect(close_, &QPushButton::clicked, this, &QDialog::reject);
    poll_.setInterval(100);
    connect(&poll_, &QTimer::timeout, this, [this] {
        if (elapsed_.elapsed() > 20000) {
            request(P2000T_CONTROL_CANCEL_CALIBRATION);
            finish(tr("Timed out. Check the USB connection and try a still "
                      "page of text."));
        } else
            request(P2000T_CONTROL_GET_CALIBRATION);
    });
    resize(620, 450);
}

void PhaseDialog::request(quint8 opcode) {
    emit command(makePicoControlPacket(opcode, 0, id_));
}

void PhaseDialog::start() {
    if (id_ || !signal_)
        return;
    id_ = QRandomGenerator::global()->generate() | 1u;
    start_->setEnabled(false);
    close_->setText(tr("Cancel"));
    chart_->showReport({});
    progress_->setValue(0);
    numbers_->setText(
        tr("The Pico will keep the result until power is removed."));
    status_->setText(tr("Requesting a full scan…"));
    elapsed_.start();
    poll_.start();
    request(P2000T_CONTROL_START_CALIBRATION);
}

void PhaseDialog::finish(const QString &message) {
    poll_.stop();
    id_ = 0;
    status_->setText(message);
    close_->setText(tr("Close"));
    start_->setText(tr("Run again"));
    start_->setEnabled(signal_);
}

void PhaseDialog::signalChanged(bool present) {
    if (signal_ == present)
        return;
    signal_ = present;
    if (!present) {
        if (id_)
            request(P2000T_CONTROL_CANCEL_CALIBRATION);
        finish(tr("P2000T signal lost. Restore the picture and try again."));
    } else {
        status_->setText(
            tr("Signal restored. Leave the test page still and run again."));
        start_->setEnabled(true);
    }
}

void PhaseDialog::disconnectPico() {
    signal_ = false;
    finish(
        tr("Adapter disconnected. Close this window and reconnect the Pico."));
}

void PhaseDialog::done(int result) {
    poll_.stop();
    if (id_)
        request(P2000T_CONTROL_CANCEL_CALIBRATION);
    id_ = 0;
    QDialog::done(result);
}

void PhaseDialog::receive(const PhaseReport &r) {
    if (!id_ || id_ != r.id)
        return;
    chart_->showReport(r);
    progress_->setValue(r.completed);
    if (r.edges)
        numbers_->setText(tr("Start %1 at phase %2    ·    %3 edges in four "
                             "frames    ·    Dashed line = start")
                              .arg(r.baseline)
                              .arg(r.original)
                              .arg(locale().toString(r.edges)));
    switch (r.state) {
    case CAL_WAITING:
        status_->setText(tr("Checking the starting picture. Show steady text "
                            "with plenty of edges."));
        break;
    case CAL_SCANNING:
        status_->setText(
            tr("Measuring phase %1 of the range −10 to +10…").arg(r.phase));
        break;
    case CAL_VERIFYING:
        status_->setText(
            tr("Verifying phase %1 on four fresh frames…").arg(r.phase));
        break;
    case CAL_DONE:
    case CAL_UNCHANGED:
        numbers_->setText(tr("Noise score   %1 → %2     ·     Phase   %3 → %4  "
                             "   ·     Gold marks the final phase")
                              .arg(r.baseline)
                              .arg(r.result)
                              .arg(r.original)
                              .arg(r.phase));
        finish(r.state == CAL_DONE
                   ? tr("Applied phase %1 until power is removed. Saved "
                        "settings are unchanged.")
                         .arg(r.phase)
                   : tr("Kept phase %1. No better phase passed the stability "
                        "check.")
                         .arg(r.original));
        break;
    default:
        finish(tr("Scan stopped. Check the signal and retry with a steady test "
                  "page."));
        break;
    }
}
