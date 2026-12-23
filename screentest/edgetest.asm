; SPDX-License-Identifier: GPL-3.0-or-later
; P2000T SLOT1. Keep the screen completely static between selections.

    org 0x1000
    db 0x5e,0,0,0,0
    db "P2 EDGE LAB"

    di
    xor a
    out (0x10),a             ; bit 6 clear selects individual keyboard rows
    out (0x30),a             ; normal display, no scroll
    ld a,1

show:
    ld b,a                   ; save the page in the alternate register set
    exx
    ld hl,pages
    ld bc,960
    dec a
    jr z,copy
    add hl,bc
    dec a
    jr z,copy
    add hl,bc
copy:
    ld de,0x5000
    ld a,24
row:
    ld bc,40
    ldir
    ex de,hl
    ld bc,40                 ; skip the alternate page
    add hl,bc
    ex de,hl
    dec a
    jr nz,row
    exx

poll:
    in a,(5)
    bit 6,a                  ; 1
    jr z,one
    in a,(7)
    bit 7,a                  ; 2
    jr z,two
    bit 3,a                  ; keypad 1
    jr z,one
    bit 2,a                  ; keypad 2
    jr z,two
    bit 0,a                  ; keypad 3
    jr z,three
    in a,(0)
    bit 4,a                  ; 3
    jr nz,poll
three:
    ld a,3
    jr select
two:
    ld a,2
    jr select
one:
    ld a,1
select:
    cp b                     ; ignore repeats and held keys
    jr nz,show
    jr poll

pages:
    incbin 'edgepages.dat'
    defs 0x5000 - $, 0xff
