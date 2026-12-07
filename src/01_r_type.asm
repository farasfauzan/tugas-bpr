# ================================================================
#  PROGRAM 1 : R-TYPE
#  Kalkulator aritmetika & logika   (a = 15, b = 4)
# ================================================================
        .data
lbl1:   .asciiz "a + b   = "
lbl2:   .asciiz "\na * b   = "
lbl3:   .asciiz "\na & b   = "
lbl4:   .asciiz "\n(a < b) = "
        .text
        .globl main
main:
        li      $t0, 15              # $t0 = a = 15
        li      $t1, 4               # $t1 = b = 4

        add     $t2, $t0, $t1        # $t2 = a + b      = 19
        sub     $s0, $t0, $t1        # $s0 = a - b      = 11
        mult    $t0, $t1             # HI:LO = a * b    = 60
        mflo    $t3                  # $t3 = LO         = 60
        and     $t4, $t0, $t1        # $t4 = a AND b    = 4
        or      $t5, $t0, $t1        # $t5 = a OR  b    = 15
        sll     $t6, $t1, 3          # $t6 = b << 3     = 32
        slt     $t7, $t1, $t0        # $t7 = (b < a)    = 1

        li      $v0, 4               # cetak label 1
        la      $a0, lbl1
        syscall
        li      $v0, 1               # cetak isi $t2
        move    $a0, $t2
        syscall

        li      $v0, 4               # cetak label 2
        la      $a0, lbl2
        syscall
        li      $v0, 1               # cetak isi $t3
        move    $a0, $t3
        syscall

        li      $v0, 4               # cetak label 3
        la      $a0, lbl3
        syscall
        li      $v0, 1               # cetak isi $t4
        move    $a0, $t4
        syscall

        li      $v0, 4               # cetak label 4
        la      $a0, lbl4
        syscall
        li      $v0, 1               # cetak isi $t7
        move    $a0, $t7
        syscall

        li      $v0, 10              # keluar dari program
        syscall
