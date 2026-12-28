/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef P2000T_PHASE_DIALOG_H
#define P2000T_PHASE_DIALOG_H

#include "pico_configuration.h"
#include <QDialog>
#include <QElapsedTimer>
#include <QTimer>

class QLabel;
class QProgressBar;
class PhaseChart;

QIcon phaseIcon();

class PhaseDialog final : public QDialog {
    Q_OBJECT
  public:
    explicit PhaseDialog(QWidget *parent = nullptr);
    void receive(const PhaseReport &report);
    void signalChanged(bool present);
    void disconnectPico();

  signals:
    void command(const QByteArray &packet);

  private:
    void start();
    void finish(const QString &message);
    void request(quint8 opcode);
    void done(int result) override;

    QLabel *status_;
    QLabel *numbers_;
    QProgressBar *progress_;
    PhaseChart *chart_;
    QPushButton *start_;
    QPushButton *close_;
    QTimer poll_;
    QElapsedTimer elapsed_;
    quint32 id_ = 0;
    bool signal_ = true;
};

#endif
