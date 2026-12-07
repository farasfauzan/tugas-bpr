# Tugas 1 — Bahasa Rakitan (MIPS)

Program MIPS 32-bit untuk tugas Bahasa Rakitan/Arsitektur Komputer, lengkap dengan penjelasan tiap baris dan bukti simulasi menggunakan **MARS 4.5**.

## Isi tugas

| Butir | Program | Berkas |
|---|---|---|
| 1 | Contoh program **R-type** — kalkulator aritmetika & logika | `src/01_r_type.asm` |
| 2 | Contoh program **I-type** — pengolahan array & percabangan | `src/02_i_type.asm` |
| 3 | Contoh program **J-type** — prosedur, `jal`, `j`, dan `jr` | `src/03_j_type.asm` |
| 4 | **Counter** kombinasi R + I + J — menghitung 1+2+…+N dan banyak bilangan genap | `src/04_counter.asm` |

## Hasil simulasi (MARS 4.5)

| Program | Keluaran | Instruksi dieksekusi |
|---|---|---|
| 1 | `a + b = 19`, `a * b = 60`, `a & b = 4`, `(a < b) = 1` | 40 |
| 2 | `60 50 40 30 20` | 71 |
| 3 | `7^2 = 49`, `program selesai` (blok terlarang terlewati) | 20 |
| 4 | N=10 → jumlah `55`, bilangan genap `5` | 107 |

## Cara menjalankan

1. Unduh MARS 4.5: <https://courses.missouristate.edu/KenVollmar/mars/>
2. Buka MARS → **File → Open** → pilih berkas `.asm` → **F3** (Assemble) → **F5** (Run).
3. Atau lewat terminal:

```bash
java -jar Mars4_5.jar nc ic t0 t1 t2 t3 t4 src/01_r_type.asm
echo 10 | java -jar Mars4_5.jar nc ic t0 t1 t2 t3 t4 t5 src/04_counter.asm
```

Opsi `nc` menyembunyikan copyright, `ic` menampilkan jumlah instruksi, dan daftar register di belakangnya membuat MARS mencetak isi register di akhir eksekusi.

## Laporan

- `Tugas-Bahasa-Rakitan-MIPS.docx` — laporan Word (24 halaman + 5 gambar), format mengikuti modul praktikum.
- `Tugas-Bahasa-Rakitan-MIPS.pdf` — pratinjau PDF dari berkas Word tersebut.

## Struktur

```
src/            program MIPS (.asm)
out/code_*.txt  kode mesin hasil dump MARS (HexText)
evidence/       keluaran asli simulasi (teks)
build/          skrip pembuat laporan (python-docx + Chrome)
Tugas-Bahasa-Rakitan-MIPS.docx / .pdf
```

## Penulis

Faras Fauzan Attaqi — NIM 2112012140140119
