# AI_LOG — Kelompok 3 (Kasus 03: Kesehatan Reproduksi Remaja)

Satu baris per pemakaian AI yang bermakna (ChatGPT, Claude, Copilot, Bravais, dan sejenisnya).
Ringkas dan jujur; transkrip penuh tidak diminta. Yang dinilai bukan "pakai AI atau tidak",
melainkan "mengerti atau tidak" — isi kolom terakhir dengan apa yang Anda ubah dari keluarannya.

| Tanggal | Siapa (NIM) | Alat | Untuk apa | Apa yang diubah dari keluarannya |
|---|---|---|---|---|
| 2026-11-16 | Anash Tasya Ausyaqila (124450050) | Antigravity / LLM | Menyusun draf skema validasi Pandera (`src/validasi/`) dan kamus data Silver | Menyesuaikan regex format periode, aturan kunci unik komposit 6 kolom, serta melonggarkan aturan `satuan` agar selaras dengan keputusan tim di `log-keputusan.csv` |
| 2026-11-27 | Anash Tasya Ausyaqila (124450050) | Antigravity / LLM | Membantu membersihkan tanda *merge conflict*, menyelaraskan 10 aturan validasi Gold (`src/validasi/gold.py`), serta memperbaiki error `NOT NULL constraint` pada `gold_panel.satuan` | Memastikan seluruh 10 nama aturan cocok persis dengan `tests/test_validasi_gold.py`, mengisi `satuan` sel kosong dari `K.SERI`, dan memverifikasi lewat `python pipeline.py` dan `python -m pytest` (47 passed, 1 skipped) |
| 2026-12-02 | Anash Tasya Ausyaqila (124450050) | Antigravity / LLM | Menyusun laporan individu Sprint 2 (`sprint/sprint-2/124450050.md`), merapikan `.gitignore`, dan menyusun ulang `README.md` untuk draf Portofolio | Memeriksa ulang semua angka dan berkas terhadap `git ls-files`, `reports/tim.md`, dan `results/kelompok-03/metrics.json` serta menyesuaikan perintah reproduksi dengan URL repo tim |
| 2026-11-29 | Indah Julia Mawar Pratiwi (124450055) | opencode (big-pickle) | Memeriksa kegagalan orkestrasi Gold dan merekonsiliasi angka panel dari satu pipeline | Menyelaraskan pemanggilan di `src/gold/__init__.py`, menjalankan ulang pipeline, dan menetapkan 152 sel panel, 67×6 panel lebar, 134 sel terisi, 18 sel `belum_ada`, 0 duplikat kunci, serta 134/134 lineage; hasilnya dicatat di K-055, `reports/tim.md`, dan metrik. |
| 2026-12-05 | Indah Julia Mawar Pratiwi (124450055) | opencode (big-pickle) | Mengaudit konsistensi laporan akhir, laporan perorangan, dan angka artefak | Menyusun ulang `reports/tim.md` menjadi enam bagian, memperbaiki heading duplikat, menambahkan runtime 11,02 detik dan perintah reproduksi, memperbarui lima laporan individu, serta memverifikasi ulang angka 235/152/134/18/89/28/269 dari Parquet dan SQL sebelum dipakai. |
