# ================================================================
#  PROGRAM 2 : I-TYPE
#  Array dibaca dari elemen terakhir, ditambah 10, disimpan lagi,
#  lalu dicetak berurutan terbalik (loop dengan bne).
# ================================================================
        .data
data:   .word   10, 20, 30, 40, 50
spasi:  .asciiz " "
        .text
        .globl main
main:
        la      $t0, data            # $t0 = alamat data[0]
        addi    $t0, $t0, 16         # $t0 = alamat data[4] (elemen terakhir)
        li      $t1, 5               # $t1 = jumlah data
loop:
        lw      $t2, 0($t0)          # $t2 = isi memori yang ditunjuk $t0
        addi    $t2, $t2, 10         # $t2 = $t2 + 10   (bonus nilai)
        sw      $t2, 0($t0)          # simpan balik ke memori
        li      $v0, 1               # cetak nilai
        lw      $a0, 0($t0)
        syscall
        li      $v0, 4               # cetak satu spasi
        la      $a0, spasi
        syscall
        addi    $t0, $t0, -4         # pointer mundur ke elemen sebelumnya
        addi    $t1, $t1, -1         # sisa data berkurang satu
        bne     $t1, $zero, loop     # ulangi selama sisa data != 0
        li      $v0, 10              # keluar dari program
        syscall
