# AI_LOG — <Nama tim>

Satu baris per pemakaian AI yang bermakna (ChatGPT, Claude, Copilot, Bravais, dan sejenisnya).
Ringkas dan jujur; transkrip penuh tidak diminta. Yang dinilai bukan "pakai AI atau tidak",
melainkan "mengerti atau tidak" — isi kolom terakhir dengan apa yang Anda ubah dari keluarannya.

| **Tanggal** | **Siapa (NIM)** | **Alat** | **Untuk apa** | **Apa yang diubah dari keluarannya** |
|---|---|---|---|---|
| 2026-11-20 | Queenta Thifaal Nabila (124450059) | ChatGPT | Membantu memahami dan mengembangkan pembaca data BPS, WDI, dan WHO GHO pada `src/ekstraksi/`, termasuk penguraian struktur JSON bersarang, penyaringan indikator, pembacaan kolom dimensi, serta penambahan informasi lineage dari manifest. | Menyesuaikan logika pembacaan dengan struktur asli masing-masing sumber, mempertahankan kolom asal dan nilai kosong yang memiliki makna, memastikan penyaringan WDI menggunakan `indicator.id`, serta mempertahankan `_berkas_raw` dan `_sha256_raw` tanpa melakukan pembersihan pada tahap ekstraksi. |
| 2026-11-27 | Queenta Thifaal Nabila (124450059) | OpenCode (Gemini) | Membantu meninjau integrasi hasil ekstraksi dan pengembangan tabel nasional Gold (`src/gold/nasional.py` dan `src/gold/nasional_gold.py`), termasuk pemilihan nilai nasional untuk seri BPS, WHO GHO, dan WDI serta pemeriksaan asal data setiap angka. | Menyesuaikan logika pemilihan data dengan struktur Silver dan aturan wrangling tim, mempertahankan `_berkas_raw`, membedakan nilai dari baris Indonesia, hasil agregasi, dan data pembanding, serta memastikan keluaran tabel nasional dapat dipanggil melalui `pipeline.py` tanpa menghilangkan proses Sprint 1. |

