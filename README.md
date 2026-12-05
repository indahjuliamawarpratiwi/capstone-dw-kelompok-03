# Kasus 03 — Kesehatan Reproduksi Remaja (SDG 3.7 Indonesia)

**Kelompok 3** · Program Studi Sains Data, Institut Teknologi Sumatera (ITERA) · *Capstone Data Wrangling*

Repositori ini berisi pipeline *data wrangling* yang dapat direproduksi dari data mentah (lapis **Bronze**), tabel terstandar ber-lineage (lapis **Silver**), panel siap analisis dan tabel rekonsiliasi lintas sumber (lapis **Gold**), basis data relasional **DuckDB**, hingga validasi otomatis untuk indikator SDG Target **3.7** (Kesehatan Reproduksi Remaja) di Indonesia.

---

## Pertanyaan yang Dijawab

1. **Bagaimana capaian kesehatan reproduksi remaja tingkat provinsi di Indonesia (`var1394` dan `var1353`) pada susunan 38 provinsi tahun 2025?**  
   Pipeline membentuk panel lengkap `38 provinsi × 2 tahun survei (2012 & 2017) × 2 indikator` tanpa melakukan imputasi pada provinsi pemekaran (`belum_ada`) maupun tahun non-survei, serta menandai patahan wilayah dan calon anomali tanpa mengubah angka asli sumber.
2. **Mengapa angka nasional BPS berbeda dengan seri pembanding internasional (WDI dan WHO GHO)?**  
   Pipeline merekonsiliasi seri utama nasional terhadap pembanding internasional dengan menjelaskan akar perbedaannya—apakah disebabkan oleh metode estimasi, perbedaan tahun amatan, kelompok umur (`10–14` vs `15–19`), atau perbedaan definisi penyebut—tanpa menghapus atau memaksa angka menjadi sama.

---

## Sumber Data

Paket data mentah (lapis Bronze) terdiri dari **13 berkas** snapshot **17–20 Oktober 2026** yang diverifikasi keutuhannya dengan SHA-256 melalui `MANIFEST.csv`:

| Sumber | Kode Seri | SDG | Cakupan & Catatan Penting |
|---|---|---|---|
| **BPS** (SDKI, JSON kanonik) | `var1394` | 3.7.1 | Proporsi perempuan 15–49 tahun (atau pasangannya) yang memiliki kebutuhan KB dan memakai metode modern (`persen`, 2012 & 2017, 34 provinsi + Indonesia). |
| **BPS** (SDKI, JSON kanonik) | `var1353` | 3.7.2 | Angka kelahiran pada perempuan umur 15–19 tahun (`per_1000_perempuan_seumur`, 2012 & 2017; kolom satuan mentah kosong, ditetapkan dari definisi baku). |
| **World Bank (WDI)** | `SP.ADO.TFRT` | 3.7.2 | *Adolescent fertility rate* usia 15–19 tahun (estimasi model *UN World Population Prospects*, nasional 1960–2024). |
| **WHO GHO** | `MDG_0000000003` | 3.7.2 | *Adolescent birth rate* nasional dari survei/registrasi; memuat dua rincian umur (`umur=10-14` dan `umur=15-19`). |
| **WHO GHO** | `SDGFPALL` | 3.7.1 | *Family planning satisfied with modern methods* nasional perempuan 15–49 tahun (penyebut = permintaan KB total). |

---

## Alur Data: Bronze → Silver → Gold → SQL → Rekonsiliasi

```text
data/raw/ (Bronze: 13 berkas mentah + MANIFEST.csv, tidak di-commit)
   │  python unduh_data.py --kasus 3
   ▼
src/ekstraksi/ ──► pembaca format BPS (JSON/CSV), WDI (JSON), WHO GHO (CSV/JSON)
   │
   ▼
src/silver/    ──► data/silver/silver.parquet (235 baris, 5 seri, 35 wilayah, kode 2025, SHA-256 lineage)
   │
   ▼
src/gold/
   ├── panel.py          ──► data/gold/panel.parquet (152 sel) & panel_lebar.parquet (67 × 6)
   ├── nasional_gold.py  ──► data/gold/nasional.parquet (89 baris tingkat Indonesia)
   ├── rekonsiliasi.py   ──► data/gold/rekonsiliasi.parquet (28 baris P1–P4, 20 berpasangan)
   └── muat_sql.py       ──► data/gold/gudang.duckdb (6 tabel + constraint PK/FK/CHECK)
   │
   ▼
src/validasi/  ──► 22 aturan otomatis (7 umum + 5 kasus + 10 Gold) ──► reports/validasi.md
```

---

## Temuan Utama

- **Ketidakkonsistenan metadata mentah berhasil ditelusuri:** Seri BPS `var1353` tidak mencantumkan satuan di berkas CSV/JSON dan hanya mencakup umur **15–19** (bukan 10–14). Satuan diseragamkan ke `per_1000_perempuan_seumur` (`K-007`), sedangkan rincian `umur=10-14` pada `MDG_0000000003` dipertahankan di Silver dan tidak dicampur ke Gold (`K-041`).
- **Panel provinsi tanpa imputasi:** Dari **152 sel** (`38 provinsi × 2 tahun × 2 indikator`), terdapat **134 sel terisi (88,16%)**, **18 sel kosong struktural (`belum_ada`)** untuk Kalimantan Utara 2012 serta empat provinsi pemekaran Papua (2012 & 2017), dan **0 missing sejati**. Lima sel bertanda kualitas (**3 `outlier`** dan **2 `patahan_wilayah`** pada Kalimantan Timur 2017 akibat pemekaran Kalimantan Utara) dibiarkan tanpa mengubah nilai asli.
- **Rekonsiliasi lintas sumber (28 baris, 20 berpasangan, 8 tanpa pasangan):** Median selisih relatif mutlak sebesar **5,61%** untuk seluruh 20 baris berpasangan dan **8,68%** untuk 6 baris berseri utama BPS:
  - **P1 (`var1353` vs `SP.ADO.TFRT`):** median selisih relatif **8,68%** — kategori *metode berbeda* (survei SDKI vs estimasi model UN WPP).
  - **P2 (`var1353` vs `MDG_0000000003` `umur=15-19`):** median selisih relatif **0,66%** — kategori *metode berbeda* dengan pencocokan tahun terdekat ≤ 1 tahun (`2012↔2011` dan `2017↔2016`).
  - **P3 (`var1394` vs `SDGFPALL`):** median selisih relatif **26,21%** — kategori *definisi berbeda* karena perbedaan penyebut permintaan KB total.
  - **P4 (`MDG_0000000003` `umur=15-19` vs `SP.ADO.TFRT`):** median selisih relatif **4,68%** — kategori *metode berbeda* (survei/registrasi vs model WPP).
- **Basis data & validasi:** Seluruh Silver, Gold, dan 9 arsip JSON mentah (`dokumen_mentah`) dimuat ke DuckDB (**6 tabel**, 269 baris Gold relasional) dengan validasi kunci primer dan `CHECK` constraint, serta lolos **22 aturan validasi** dan **47 unit test** (`python -m pytest`).

---

## Struktur Folder

```text
unduh_data.py              # Unduh data mentah (Bronze) dari Release dan verifikasi SHA-256
pipeline.py                # Orkestrasi penuh: ekstraksi -> Silver -> Gold -> SQL -> validasi
src/
  common/                  # Utilitas manifest SHA-256, pemeriksa skema Silver, pencatat metrik
  ekstraksi/               # Pembaca data & metadata BPS, WDI, WHO GHO
  silver/                  # Profil, pembersihan, grid wilayah 38 provinsi, penanda anomali
  gold/                    # Pembentukan panel Gold, nasional Gold, rekonsiliasi, DDL & muat DuckDB
  validasi/                # 22 aturan validasi (umum Pandera, khusus Kasus 03, Gold & rekonsiliasi)
tests/                     # Pengujian otomatis pytest (ekstraksi, Gold, rekonsiliasi, SQL, validasi)
data/
  silver/                  # Keluaran Silver (silver.parquet)
  gold/                    # Keluaran Gold (panel, nasional, rekonsiliasi, panel_lebar)
docs/                      # Kamus data (data-dictionary.md) & metadata baku seri (seri.csv)
reports/                   # Laporan tim, hasil validasi, rekonsiliasi, basis data, tabel & grafik
results/                   # Bukti metrik tim (kelompok-03/metrics.json) dan per anggota
sprint/                    # Catatan kerja per sprint (sprint-0, sprint-1, sprint-2)
log-keputusan.csv          # Catatan seluruh keputusan wrangling beserta alternatif dan dampaknya
AI_LOG.md                  # Catatan penggunaan alat AI secara transparan
```

---

## Anggota Tim

| Nama | NIM | Peran & Komponen |
|---|---|---|
| **Anash Tasya Ausyaqila** | 124450050 | Reproduksi dan Demo — Validasi dan Dokumentasi |
| **Indah Julia Mawar Pratiwi** | 124450055 | Koordinator — Integrasi, Penyimpanan, dan Skala Data |
| **Queenta Thifaal Nabila** | 124450059 | Integrator — Ekstraksi dan Lineage |
| **Hazel Mahesa Handhaka** | 124450114 | Anggota — Pendukung Pipeline |
| **Risa Romadona** | 124450127 | Analis Utama — Profil, Pembersihan, Gold, dan Analisis |

---

## Tautan Laporan dan Dokumentasi

- Laporan utama tim: [reports/tim.md](reports/tim.md)
- Hasil validasi otomatis (22 aturan): [reports/validasi.md](reports/validasi.md)
- Hasil rekonsiliasi nasional: [reports/rekonsiliasi.md](reports/rekonsiliasi.md)
- Laporan basis data SQL DuckDB: [reports/basis-data.md](reports/basis-data.md)
- Kamus data & contoh lineage: [docs/data-dictionary.md](docs/data-dictionary.md)
- Log keputusan wrangling: [log-keputusan.csv](log-keputusan.csv)
- Log penggunaan AI: [AI_LOG.md](AI_LOG.md)
- Laporan individu & catatan sprint: [reports/individu/](reports/individu/) · [sprint/](sprint/)

---

## Cara menjalankan ulang

Untuk mereproduksi seluruh hasil dari repositori bersih (klon baru):

```bash
git clone https://github.com/indahjuliamawarpratiwi/capstone-dw-kelompok-03.git && cd capstone-dw-kelompok-03
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 3
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

Untuk menjalankan pengujian otomatis setelah pipeline selesai:

```bash
python -m pytest
```

---

## Lisensi

Kode pipeline berlisensi **MIT** ([LICENSE](LICENSE)). Data turunan mengikuti lisensi sumber asli dengan atribusi kepada BPS, World Bank (WDI), dan WHO Global Health Observatory (`data/LISENSI.md` setelah menjalankan `unduh_data.py`).
