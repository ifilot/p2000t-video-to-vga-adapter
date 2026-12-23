# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: GPL-3.0-or-later

ASSEMBLER ?= z80asm
PYTHON ?= python3

TARGET := screentest.bin
UNSIGNED := screentest.unsigned.bin
SOURCE := screentest.asm
SIGNER := sign_cartridge.py

.PHONY: all clean verify

all: $(TARGET) edgetest.bin

$(UNSIGNED): $(SOURCE)
	$(ASSEMBLER) $(SOURCE) -o $(UNSIGNED)

$(TARGET): $(UNSIGNED) $(SIGNER)
	$(PYTHON) $(SIGNER) $(UNSIGNED) $(TARGET)

edgepages.dat: edgepages.py
	$(PYTHON) $< $@

edgetest.unsigned.bin: edgetest.asm edgepages.dat
	$(ASSEMBLER) $< -o $@

edgetest.bin: edgetest.unsigned.bin $(SIGNER)
	$(PYTHON) $(SIGNER) $< $@

verify: all
	$(PYTHON) $(SIGNER) --verify $(TARGET)
	$(PYTHON) $(SIGNER) --verify edgetest.bin

clean:
	$(RM) $(TARGET) $(UNSIGNED) edgetest.bin edgetest.unsigned.bin edgepages.dat

