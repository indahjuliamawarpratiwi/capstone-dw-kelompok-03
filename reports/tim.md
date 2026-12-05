# Laporan tim — Kelompok 3, Kasus 03 Kesehatan reproduksi remaja

Status: **Sprint 2 selesai**. Angka pada laporan ini berasal dari satu kali `python pipeline.py` dan dapat ditelusuri ke `data/silver/silver.parquet`, `data/gold/*.parquet`, `data/gold/gudang.duckdb`, `reports/`, `results/kelompok-03/metrics.json`, `results/124450055/metrics.json`, dan `log-keputusan.csv` (K-001–K-059). Catatan per sprint tetap tersedia di `sprint/`.

## 1. Ringkasan

Sprint 2 mengubah Silver yang sudah lolos Sprint 1 menjadi tiga lapis Gold: panel provinsi, tabel nasional, dan tabel rekonsiliasi. Ketiga lapis dimuat ke DuckDB, lalu divalidasi bersama Silver. Silver tetap **235 baris, 5 seri, 35 wilayah, dan 5 berkas sumber**. Gold menghasilkan **152 sel panel**, **89 baris nasional**, **28 baris rekonsiliasi**, dan **6 tabel DuckDB** (5 tabel relasional + 1 tabel dokumen). Validasi menjalankan **22 aturan** (12 aturan Silver + 10 aturan Gold) dan semuanya lolos.

Fokus kasus adalah membedakan data yang tampak sama tetapi tidak sepadan: `var1353` hanya mencakup umur 15–19, satuan angka kelahiran remaja tidak ditulis BPS, kelompok umur WHO 10–14 tidak dipakai di Gold, penyebut `var1394` dan `SDGFPALL` berbeda, WHO tidak memiliki tahun 2012/2017, serta Kaltim 2012 masih mencakup Kaltara. Perbedaan tersebut dijelaskan dan dicatat, bukan dihapus atau disamakan paksa.

| Ringkasan | Angka |
|---|---:|
| Berkas mentah sesuai MANIFEST | 13 |
| Baris data hasil ekstraksi | 374 |
| Baris Silver | 235 |
| Sel panel Gold | 152 |
| Sel panel terisi / kosong struktural | 134 / 18 |
| Baris nasional Gold | 89 |
| Baris rekonsiliasi | 28 |
| Tabel DuckDB | 6 |
| Aturan validasi lolos | 22/22 |
| Runtime pipeline dari nol | 11,02 detik |
| Tes | 51 lolos, 1 dilewati |

## 2. Data dan lineage

Paket mentah terdiri dari **13 berkas** snapshot 17–20 Oktober 2026: BPS (2 CSV, 2 JSON, 1 manifest asal), WDI (1 data, 3 metadata), dan WHO GHO (2 CSV, 2 metadata). `ekstraksi.jalankan()` membaca seluruh berkas sesuai `data/raw/MANIFEST.csv`; **0 berkas terlewat** dan **0 SHA-256 tidak cocok**. Hasil ekstraksi memuat **374 baris data** dari 7 berkas data dan **113 baris metadata** dari 6 berkas metadata. Angka 374 mencakup CSV dan JSON BPS; yang masuk Silver adalah **235 baris terseleksi**, bukan metadata dan bukan salinan CSV.

| Sumber | Berkas data | Baris data | Baris Silver |
|---|---:|---:|---:|
| BPS JSON `var1394`, `var1353` | 2 | 138 | 138 |
| WDI `SP.ADO.TFRT` | 1 | 66 | 65 |
| WHO `MDG_0000000003` | 1 | 26 | 26 |
| WHO `SDGFPALL` | 1 | 6 | 6 |
| **Total** | **5 berkas sumber** | **236 data terpilih** | **235** |

Satu baris WDI bernilai kosong dibuang, sehingga 66 baris WDI menjadi 65 baris Silver. JSON BPS dipilih sebagai representasi kanonik karena memuat `var.label` dan `var.note`; CSV dari snapshot yang sama tetap diperiksa dan **69/69 nilai identik** untuk masing-masing seri, sehingga CSV tidak dimasukkan sebagai observasi kedua. Keputusan ini tercatat pada K-002, K-028, dan K-049.

Setiap baris Silver membawa `_berkas_raw` dan `_sha256_raw` dari `src.common.manifest.sha256_raw`, bukan hash yang ditulis tangan. Silver memiliki **15 kolom**: `sumber`, `seri_kode`, `wilayah_kode`, `nama_wilayah`, `periode`, `jenis_periode`, `rincian`, `nilai`, `satuan`, `sdg_kode`, `batas_bawah`, `batas_atas`, `rujukan_tahun`, `_berkas_raw`, dan `_sha256_raw`. Pemeriksaan `python -m src.common.skema data/silver/silver.parquet` menghasilkan **LOLOS 235 baris, 5 seri, 35 wilayah, 5 berkas sumber**.

Respons JSON mentah tetap disimpan di `data/raw/` sebagai arsip Bronze dan satu salinannya dimuat ke tabel dokumen `dokumen_mentah` (9 baris). Untuk Silver dan Gold dipakai DuckDB `data/gold/gudang.duckdb` yang dibuat ulang oleh pipeline dan tidak di-commit. JSON lebih fleksibel untuk variasi field sumber, tetapi sulit divalidasi dan lambat untuk query analitik; tabel SQL dipakai untuk konsistensi, kunci primer, CHECK, dan join. Bukti lengkap ada di `reports/ekstraksi.md`, `reports/basis-data.md`, `docs/data-dictionary.md`, dan K-043.

## 3. Masalah data dan penanganannya

Tidak ada sel yang benar-benar *missing* dan tidak ada galat input yang dikoreksi. Sel kosong di panel adalah **18 sel struktural** karena provinsi belum dibentuk pada periode tersebut. Panel hanya memakai dua gelombang survei BPS, yaitu 2012 dan 2017; tahun 2013–2016 tidak diinterpolasi.

| Masalah data | Baris/ sel terdampak | Keputusan | Alternatif yang ditolak | Log |
|---|---:|---|---|---|
| Cakupan umur `var1353` | 0 | `var1353` hanya umur 15–19; pembanding WHO memakai `umur=15-19` | Menyamakan dengan umur 10–14 | K-003 |
| Satuan `var1353` kosong di BPS | 69 | Ditetapkan `per_1000_perempuan_seumur` dari judul, metadata WHO, dan nama WDI | Menganggap persen atau mengisi satuan tanpa bukti | K-007 |
| Dua kelompok umur dalam satu berkas WHO | 3 nilai rincian | Dipecah menjadi `umur=10-14` dan `umur=15-19`; 10–14 tetap di Silver, tidak masuk Gold | Menggabungkan kedua kelompok umur | K-006, K-041 |
| Penyebut KB berbeda | 2 tahun | P3 dikategorikan `definisi berbeda` | Menghitung selisih seolah definisi sama | K-009, K-042 |
| Panel dua titik survei | 304 sel grid | 2013–2016 berstatus `tidak_terbit`, bukan missing; tidak diinterpolasi | Interpolasi atau mengisi rata-rata | K-005, K-019, K-039 |
| Provinsi belum dibentuk | 18 sel | Berstatus `belum_ada`, tetap tampil di grid | Mengisi nilai provinsi induk atau menghapus sel | K-001, K-020 |
| Wilayah induk mengecil | 2 sel | Kaltim 2012 ditandai `patahan_wilayah`, nilai tidak diubah | Memecah nilai Kaltim ke Kaltara | K-013, K-027 |
| Calon anomali | 5 sel Gold | 3 `outlier` + 2 `patahan_wilayah` ditandai; nilai asli dipertahankan | Menghapus atau mengoreksi nilai bertanda | K-004, K-038 |
| BPS dua format | 138 baris CSV | JSON kanonik; CSV menjadi pemeriksa, bukan observasi kedua | Memasukkan CSV dan JSON sebagai dua observasi | K-002, K-028, K-049 |
| Tabel nasional terlalu luas | 12 baris | Gold nasional hanya memuat rincian yang dipakai pasangan; 10–14 tetap di Silver | Memasukkan seluruh rincian WHO ke Gold | K-041 |

Keputusan yang menyangkut batas panel dan rekonsiliasi juga dicatat pada K-050 sampai K-059. Dengan cara ini, setiap angka Gold dapat ditelusuri ke baris Silver dan berkas mentahnya, sedangkan keputusan yang tidak diambil tetap terlihat sebagai alternatif yang ditolak.

## 4. Integrasi dan rekonsiliasi

### 4.1 Panel provinsi

`data/gold/panel.parquet` berisi **152 sel** = 38 provinsi × 2 tahun × 2 indikator (`var1394`, `var1353`). Panel hanya memakai rincian `total`; Indonesia (9999) tidak masuk panel. Dari 152 sel, **134 terisi (88,16%)** dan **18 `belum_ada` (11,84%)**; **0 missing sejati**. Penanda yang terbawa adalah **3 outlier** (Papua 2012, Papua Barat 2017, Kalimantan Tengah 2017 untuk `var1353`) dan **2 `patahan_wilayah`** (Kaltim 2017 pada kedua indikator). Nilai tidak diubah.

`data/gold/panel_lebar.parquet` berisi **67 baris × 6 kolom**: kode dan nama provinsi, lalu empat kolom `var1394_2012`, `var1353_2012`, `var1394_2017`, dan `var1353_2017`. Format lebar hanya memuat sel terisi, sehingga 134 sel terisi / 2 indikator = 67 pasangan wilayah × periode. Angka 67×6 tidak bertentangan dengan 152: 152 menghitung seluruh grid, sedangkan 67 menghitung pasangan yang memiliki nilai untuk kedua indikator. Angka 34×6 pada versi laporan lama sudah tidak dipakai.

Kunci `(indikator, wilayah_kode, periode)` memiliki **0 duplikat** di Parquet maupun SQL. Percobaan `INSERT` duplikat ke DuckDB ditolak dengan `ConstraintException`. Seluruh **134/134** sel terisi memiliki `_berkas_raw` yang ada di Silver dan `_sha256_raw` non-kosong; **0 sel tanpa lineage**. Bukti: `reports/panel-gold.md`, `reports/angka.json`, dan K-055.

### 4.2 Tabel nasional dan SQL

`data/gold/nasional.parquet` berisi **89 baris** dan 13 kolom. Satu baris = seri × rincian × periode tingkat Indonesia. Rincian yang masuk adalah `total` untuk BPS/WDI/SDGFPALL dan `umur=15-19` untuk MDG. Kolom `asal` membedakan **4 baris `baris_indonesia`** (BPS) dan **85 baris `pembanding`** (WHO/WDI). Kunci uniknya `(seri_kode, rincian, periode)`. Bukti: `src/gold/nasional_gold.py`, K-036, K-041.

`data/gold/gudang.duckdb` berisi **6 tabel**:

| Tabel | Baris | Kunci primer |
|---|---:|---|
| `seri` | 5 | `seri_kode` |
| `silver` | 235 | `sumber + seri_kode + wilayah_kode + periode + rincian + _berkas_raw` |
| `gold_panel` | 152 | `indikator + wilayah_kode + periode` |
| `gold_nasional` | 89 | `seri_kode + rincian + periode` |
| `rekonsiliasi` | 28 | `pasangan_id + seri_pembanding + rincian_pembanding + periode` |
| `dokumen_mentah` | 9 | `_berkas_raw` |

Total baris Gold relasional adalah **269** (152 + 89 + 28). Metrik `tabel_sql=5` menghitung lima tabel relasional dan tidak memasukkan tabel dokumen. DDL ada di `src/gold/silver.sql` dan `src/gold/gold.sql`; pemuatan ada di `src/gold/muat_sql.py`.

### 4.3 Rekonsiliasi

`data/gold/rekonsiliasi.parquet` berisi **28 baris**: P1 6, P2 2, P3 4, P4 16. Sebanyak **20 baris berpasangan** (`asal = keduanya`) dan **8 baris tanpa pasangan** (P1 4, P3 2, P4 2). Selisih dihitung hanya pada baris berpasangan dengan rumus `nilai_utama − nilai_pembanding`; selisih relatif = `100 × selisih / nilai_pembanding` dan disimpan sebagai persen. Baris tanpa pasangan tetap menyimpan nilai pembanding, sedangkan `nilai_utama`, `selisih`, dan `selisih_relatif` kosong.

| Pasangan | Baris | Berpasangan | Tanpa pasangan | Median relatif mutlak | Kategori | Penyebab |
|---|---:|---:|---:|---:|---|---|
| P1 `var1353` vs `SP.ADO.TFRT` | 6 | 2 | 4 | 8,68% | metode berbeda | SDKI survei vs model WPP |
| P2 `var1353` vs MDG `umur=15-19` | 2 | 2 | 0 | 0,66% | metode berbeda | tahun WHO terdekat ≤1 tahun |
| P3 `var1394` vs `SDGFPALL` | 4 | 2 | 2 | 26,21% | definisi berbeda | penyebut KB berbeda |
| P4 MDG `umur=15-19` vs WDI | 16 | 14 | 2 | 4,68% | metode berbeda | survei/registrasi vs model WPP |
| **Total** | **28** | **20** | **8** | **5,61%** (semua berpasangan) | 18 metode, 2 definisi | — |

Median **5,61%** dihitung dari seluruh 20 baris berpasangan, sedangkan **8,68%** dihitung dari subset 6 baris dengan seri utama `var1353`/`var1394` (P1, P2, P3). Keduanya berbeda cakupan dan tidak saling menggantikan. Contoh P1 2012: `48,00 − 44,616 = 3,384`; `100 × 3,384 / 44,616 = 7,584723%`. P2 memasangkan 2012↔2011 dan 2017↔2016 karena WHO tidak memiliki tahun 2012/2017; pasangan tahun terdekat dicatat per baris. P3 tetap `definisi berbeda` karena penyebut BPS tidak dinyatakan, bukan dianggap sama.

Ke-20 baris berpasangan memiliki `kategori` dan `penjelasan`; ke-8 baris tanpa pasangan memiliki kategori `tanpa pasangan` dan penjelasan sumbernya. Tidak ada selisih yang dihapus atau disamakan paksa. Bukti: `reports/rekonsiliasi.md`, `data/gold/rekonsiliasi.parquet`, SQL `rekonsiliasi`, dan K-042.

## 5. Validasi dan reproduksibilitas

`src/validasi/__init__.py` menjalankan **22 aturan**: 7 aturan umum, 3 aturan keras kasus, 2 aturan peringatan kasus, dan 10 aturan Gold. Semua **LOLOS** tanpa peringatan. Aturan Gold mencakup kunci panel unik, satu satuan per indikator, konsistensi status/nilai, keterlacakan setiap sel terisi ke Silver, kesamaan nilai Gold dengan Silver, keunikan tabel nasional, kategori rekonsiliasi baku, konsistensi selisih, baris berpasangan yang dihitung, dan periode utama yang tidak dibuang. Validasi tidak mengubah artefak; pelanggaran akan menghentikan pipeline.

| Pemeriksaan | Hasil |
|---|---|
| Aturan validasi | 22/22 LOLOS, 0 peringatan |
| Kunci ganda Silver dan Gold | 0 |
| Sel panel terisi tertelusur ke Silver | 134/134 |
| Selisih nilai Gold vs Silver | 0 |
| Duplikat kunci panel | 0 |
| Tes | 51 passed, 1 skipped |
| Runtime `python pipeline.py` dari nol | 11,02 detik |

Runtime diukur setelah `data/silver/` dan `data/gold/` dihapus, dengan `data/raw/` lengkap dan 13 berkas cocok dengan MANIFEST. Pipeline membangun ulang Silver, Gold, DuckDB, laporan, dan validasi. Perintah reproduksi dari README:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 3
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
python -m pytest -q -p no:cacheprovider
```

Jika `data/raw/` sudah ada, langkah unduh dapat dilewati. Setelah pipeline, `data/silver/silver.parquet`, empat Parquet Gold, laporan hasil pipeline, dan `data/gold/gudang.duckdb` terbentuk ulang. `gudang.duckdb` tidak di-commit karena dibuat ulang setiap kali; Parquet dan laporan hasil pipeline di-commit sebagai bukti.

Keterbatasan yang harus dibaca bersama angka di atas:

- Panel provinsi hanya berlaku untuk 2012 dan 2017; 2013–2016 tidak diterbitkan BPS dan tidak diisi.
- **18 sel** kosong bersifat struktural (provinsi belum dibentuk), bukan missing; **0 sel missing sejati**.
- **12 baris** WHO umur 10–14 tetap di Silver tetapi tidak masuk Gold karena bukan pembanding yang sepadan.
- **5 sel** Gold bertanda (3 outlier + 2 `patahan_wilayah`); nilai asli tidak diubah.
- Rekonsiliasi memakai angka nasional 9999; P3 adalah perbedaan definisi, bukan kesalahan input.
- Tahap 7 (arsip 142 rilis WDI dan uji pandas vs DuckDB/Dask) belum dikerjakan pada laporan ini.
- `panel_lebar` yang benar adalah **67×6**, bukan 34×6; `tabel_sql=5` tidak menghitung `dokumen_mentah`.

## 6. Pembagian kerja

| Anggota | NIM | Komponen | Tugas sampingan | Bagian laporan yang ditulis |
|---|---|---|---|---|
| Anash Tasya Ausyaqila | 124450050 | Validasi dan Dokumentasi | Menyiapkan aturan Pandera, data dictionary, dan uji reproduksi | Validasi dan Reproduksibilitas |
| Indah Julia Mawar Pratiwi | 124450055 | Koordinator — Integrasi, Penyimpanan, dan Skala | Menyatukan angka panel/SQL/rekonsiliasi, metrik, dan laporan tim | Ringkasan; Integrasi dan Rekonsiliasi |
| Queenta Thifaal Nabila | 124450059 | Integrator — Ekstraksi dan Lineage | Membaca 13 berkas mentah dan menjaga `_berkas_raw`/`_sha256_raw` | Data dan Lineage |
| Hazel Mahesa Handhaka | 124450114 | Anggota — pendukung pipeline dan evaluasi data | Memeriksa kualitas data dan membantu panel provinsi Gold | Masalah Data dan Penanganannya (pendukung) |
| Risa Romadona | 124450127 | Analis Utama — Profil, Pembersihan, Gold, dan Analisis | Menyusun grid, analisis anomali, tabel pendukung, dan rekonsiliasi | Masalah Data dan Penanganannya; Integrasi dan Rekonsiliasi |

Setiap anggota memiliki laporan perorangan di `reports/individu/<nim>.md` dengan lima bagian sesuai `reports/individu/TEMPLATE.md`. Pemakaian AI yang bermakna dicatat jujur di `AI_LOG.md`; kolom terakhir menjelaskan perubahan yang dilakukan terhadap keluaran AI. Angka mentah dan bukti tambahan ada di `reports/angka.json`, `reports/tabel/`, `reports/gambar/`, `results/kelompok-03/metrics.json`, dan `results/<nim>/metrics.json`.
