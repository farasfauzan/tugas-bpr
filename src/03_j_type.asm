# ================================================================
#  PROGRAM 3 : J-TYPE
#  Prosedur "kuadrat" dipanggil dengan jal, hasilnya dicetak,
#  lalu j dipakai untuk melompati blok yang tidak boleh jalan.
# ================================================================
        .data
p1:     .asciiz "7^2 = "
p2:     .asciiz "\nblok ini TIDAK boleh tercetak\n"
p3:     .asciiz "\nprogram selesai\n"
        .text
        .globl main
main:
        li      $a0, 7               # argumen: a = 7
        jal     kuadrat              # panggil prosedur kuadrat
        move    $s0, $v0             # simpan hasil ke $s0
        li      $v0, 4               # cetak label
        la      $a0, p1
        syscall
        li      $v0, 1               # cetak hasil
        move    $a0, $s0
        syscall
        j       selesai              # lompati blok "dilewati"
dilewati:
        li      $v0, 4
        la      $a0, p2
        syscall
selesai:
        li      $v0, 4               # cetak penutup
        la      $a0, p3
        syscall
        li      $v0, 10              # keluar dari program
        syscall

kuadrat:
        mult    $a0, $a0             # HI:LO = a * a
        mflo    $v0                  # $v0 = hasil kuadrat
        jr      $ra                  # kembali ke instruksi setelah jal
