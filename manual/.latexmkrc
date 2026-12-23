# SPDX-FileCopyrightText: 2026 Ivo Filot <ivo@ivofilot.nl>
# SPDX-License-Identifier: GPL-3.0-or-later
# latexmk: LuaLaTeX, uitvoer in build/ (niet in git)
$pdf_mode = 4;            # lualatex
$out_dir = 'build';
$aux_dir = 'build';
@default_files = ('handleiding.tex');
$lualatex = 'lualatex -interaction=nonstopmode -halt-on-error -file-line-error %O %S';
