/* SPDX-License-Identifier: GPL-3.0-or-later */
#include "phase_dialog.h"
#include <QApplication>
#include <QLabel>
#include <QProgressBar>
#include <QPushButton>
#include <QtEndian>
#include <cstdio>

int main(int argc, char **argv) {
    QApplication app(argc, argv);
    PhaseDialog dialog;
    QByteArray sent;
    QObject::connect(&dialog, &PhaseDialog::command,
                     [&](const QByteArray &packet) { sent = packet; });
    dialog.show();
    auto *bar = dialog.findChild<QProgressBar *>();
    QPushButton *start = nullptr;
    for (auto button : dialog.findChildren<QPushButton *>())
        if (button->text() == "Start calibration")
            start = button;
    if (!bar || !start)
        return 1;
    start->click();
    if (sent.size() != 12 || sent[3] != P2000T_CONTROL_START_CALIBRATION ||
        start->isEnabled())
        return 2;
    QByteArray payload(P2000T_CONFIGURATION_STATE_SIZE, 0);
    payload.replace(0, 4, P2000T_CALIBRATION_MAGIC);
    payload.replace(CAL_REPORT_ID, 4, sent.mid(6, 4));
    payload[CAL_REPORT_STATE] = CAL_SCANNING;
    payload[CAL_REPORT_COMPLETED] = 13;
    payload[CAL_REPORT_PHASE] = 3;
    qToLittleEndian<quint16>(445, payload.data() + CAL_REPORT_BASELINE);
    qToLittleEndian<quint32>(34612, payload.data() + CAL_REPORT_EDGES);
    for (int i = 0; i < CAL_PHASE_COUNT; ++i)
        qToLittleEndian<quint16>((i % 10 - 5) * (i % 10 - 5) * 20,
                                 payload.data() + CAL_REPORT_SCORES + 2 * i);
    PhaseReport report;
    if (!decodePhaseReport(payload, &report) || report.edges != 34612 ||
        report.scores[10] != 500)
        return 3;
    ++report.id;
    dialog.receive(report);
    if (bar->value() != 0)
        return 4;
    --report.id;
    dialog.receive(report);
    if (bar->value() != 13)
        return 5;
    payload[CAL_REPORT_STATE] = CAL_DONE;
    if (decodePhaseReport(payload, &report))
        return 6;
    payload[CAL_REPORT_COMPLETED] = CAL_PHASE_COUNT;
    payload[CAL_REPORT_PHASE] = char(-4);
    if (!decodePhaseReport(payload, &report) || report.phase != -4)
        return 7;
    dialog.receive(report);
    if (!start->isEnabled() || bar->value() != 21)
        return 8;
    payload[CAL_REPORT_COMPLETED] = 22;
    if (decodePhaseReport(payload, &report) ||
        decodePhaseReport(payload.left(32), &report))
        return 9;
    start->click();
    dialog.signalChanged(false);
    if (sent[3] != P2000T_CONTROL_CANCEL_CALIBRATION || start->isEnabled())
        return 10;
    dialog.signalChanged(true);
    start->click();
    dialog.reject();
    if (sent[3] != P2000T_CONTROL_CANCEL_CALIBRATION)
        return 11;
    return 0;
}
