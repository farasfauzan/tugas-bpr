# ================================================================
#  PROGRAM 4 : KOMBINASI R + I + J  (COUNTER)
#  Menghitung 1 + 2 + ... + N dan banyak bilangan genap
#  di dalam rentang 1..N.
# ================================================================
        .data
tanya:  .asciiz "Masukkan N = "
p_sum:  .asciiz "\nJumlah 1 + 2 + ... + N = "
p_gnp:  .asciiz "\nBanyak bilangan genap  = "
nl:     .asciiz "\n"
        .text
        .globl main
main:
        li      $v0, 4               # cetak prompt
        la      $a0, tanya
        syscall
        li      $v0, 5               # baca N dari keyboard
        syscall
        move    $t0, $v0             # $t0 = N
        li      $t1, 1               # $t1 = i = 1     (counter)
        li      $t2, 0               # $t2 = jumlah = 0
        li      $t3, 0               # $t3 = banyak genap = 0
loop:
        slt     $t4, $t0, $t1        # $t4 = (N < i) ?
        bne     $t4, $zero, akhir    # jika N < i, perhitungan selesai
        add     $t2, $t2, $t1        # jumlah = jumlah + i
        andi    $t5, $t1, 1          # bit 0 dari i: 1 = ganjil, 0 = genap
        bne     $t5, $zero, lanjut   # jika ganjil, lewati pencacah genap
        addi    $t3, $t3, 1          # banyak genap = banyak genap + 1
lanjut:
        addi    $t1, $t1, 1          # i = i + 1
        j       loop                 # kembali ke awal loop
akhir:
        li      $v0, 4               # cetak label jumlah
        la      $a0, p_sum
        syscall
        li      $v0, 1               # cetak isi $t2
        move    $a0, $t2
        syscall
        li      $v0, 4               # cetak label genap
        la      $a0, p_gnp
        syscall
        li      $v0, 1               # cetak isi $t3
        move    $a0, $t3
        syscall
        li      $v0, 4               # cetak newline
        la      $a0, nl
        syscall
        li      $v0, 10              # keluar dari program
        syscall
