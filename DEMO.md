# Naskah Demo Sprint 1–3 — Kasus 03

Demo memperlihatkan alur yang bisa diulang, bukan tampilan yang cantik. Rekam layar terminal dan editor. Semua perintah dijalankan dari akar repo dengan virtual environment aktif.

- **Sprint 1:** dari data mentah ke Silver, metadata, rekonsiliasi awal, dan validasi.
- **Sprint 2:** Gold provinsi/nasional, DuckDB, rekonsiliasi, validasi 22 aturan, dan lineage.
- **Sprint 3:** protokol skala 142 rilis WDI, benchmark pandas vs DuckDB, dan finalisasi laporan.

## Demo Sprint 1 (±10 menit)

| Menit | Tunjukkan | Perintah atau berkas |
|---|---|---|
| 0–1 | Kasus dan Sprint Goal | `sprint/sprint-1/sprint-goal.md` |
| 1–2 | Data mentah lolos sha256 dari klon bersih | `python unduh_data.py --kasus 3` |
| 2–4 | Satu perintah dari mentah sampai Silver dan validasi | `python pipeline.py` (±1,8 detik) |
| 4–5 | Pemeriksa skema | `python -m src.common.skema data/silver/silver.parquet` → LOLOS 235 baris |
| 5–6 | Satu pembaca dan jumlah baris per berkas | `src/ekstraksi/`, `reports/ekstraksi.md` |
| 6–7 | Kelompok umur dan satuan `var1353` dari judul JSON dan metadata WHO/WDI | `reports/metadata.md`, `docs/seri.csv` |
| 7–8 | P3: mengapa KB BPS jauh di bawah WHO (penyebut); P2 tanpa tahun bersama | `reports/pasangan-rekonsiliasi.md`, `reports/tabel-nasional.csv` |
| 8–9 | Validasi dan tes baris yang sengaja dirusak | `reports/validasi.md`, `python -m pytest -q` |
| 9–10 | Satu baris Silver ditelusuri ke berkas mentah; rencana Sprint 2 | `docs/data-dictionary.md` bagian contoh penelusuran |

Uji reproduksi (tugas Reproduksi): klon repo ke folder baru, jalankan tiga perintah di atas, lalu
bandingkan `data/silver/silver.parquet` hasil jalan ulang dengan yang di-commit:

```bash
python - <<'EOF'
import pandas as pd
a = pd.read_parquet("data/silver/silver.parquet")
b = pd.read_parquet("/jalur/repo-asli/data/silver/silver.parquet")
print("sama" if a.equals(b) else "berbeda")
EOF
```

Catat waktu jalan di komentar tugas Reproduksi.

## Demo Sprint 2 (±10 menit)

Sprint 2 memperlihatkan bagaimana Silver yang sama diubah menjadi tiga lapis Gold, dimuat ke DuckDB, lalu divalidasi dan ditelusuri kembali ke sumbernya. `data/raw/` tidak di-commit, jadi mulai dari unduhan.

| Menit | Tunjukkan | Perintah atau berkas | Hasil yang diharapkan |
|---|---|---|---|
| 0–1 | Sprint Goal: Gold, SQL, rekonsiliasi, validasi | `reports/tim.md` bagian Ringkasan dan Integrasi; `sprint/sprint-2/` | Tiga lapis Gold dan satu basis data |
| 1–2 | Reproduksi dari mentah | `python unduh_data.py --kasus 3`; `python pipeline.py` | 13 berkas cocok; pipeline ±11 detik |
| 2–4 | Panel Gold dan tabel nasional | Cuplikan pembacaan Parquet di bawah | 152 sel, 134 terisi, 18 `belum_ada`, 0 missing |
| 4–5 | Rekonsiliasi P1–P4 | `reports/rekonsiliasi.md` dan cuplikan Parquet | 28 baris, 20 berpasangan, 8 tanpa pasangan |
| 5–6 | Enam tabel DuckDB | Cuplikan `duckdb` di bawah | 5 tabel relasional + 1 dokumen; 269 baris Gold relasional |
| 6–7 | Validasi 22 aturan dan tes | `reports/validasi.md`; `python -m pytest -q` | 22/22 LOLOS; 51 passed, 1 skipped |
| 7–8 | Lineage setiap sel terisi | Cuplikan lineage di bawah; `reports/panel-gold.md` | 134/134 sel memiliki `_berkas_raw` dan SHA-256 |
| 8–9 | Kunci dan constraint menolak data ganda | `tests/test_validasi_gold.py`, `tests/test_sql_gold.py` | Tes skenario perusakan LOLOS |
| 9–10 | Batas interpretasi dan rencana Sprint 3 | `reports/tim.md` bagian Keterbatasan | Tidak ada imputasi; P3 beda definisi |

### Cuplikan panel, nasional, dan rekonsiliasi

```bash
python - <<'EOF'
import pandas as pd

panel = pd.read_parquet("data/gold/panel.parquet")
lebar = pd.read_parquet("data/gold/panel_lebar.parquet")
nasional = pd.read_parquet("data/gold/nasional.parquet")
rekonsiliasi = pd.read_parquet("data/gold/rekonsiliasi.parquet")

print("panel:", len(panel), panel["status_sel"].value_counts().to_dict())
print("panel_lebar:", lebar.shape)
print("nasional:", len(nasional))
print("rekonsiliasi:", len(rekonsiliasi), rekonsiliasi["asal"].value_counts().to_dict())
berpasangan = rekonsiliasi[rekonsiliasi["asal"] == "keduanya"]
print("median selisih relatif semua pasangan:", round(berpasangan["selisih_relatif"].abs().median(), 2))
EOF
```

### Cuplikan DuckDB

```bash
python - <<'EOF'
import duckdb

con = duckdb.connect("data/gold/gudang.duckdb", read_only=True)
for tabel in ["seri", "silver", "gold_panel", "gold_nasional", "rekonsiliasi", "dokumen_mentah"]:
    jumlah = con.execute(f"SELECT count(*) FROM {tabel}").fetchone()[0]
    print(f"{tabel:16} {jumlah}")

gold = con.execute("""
    SELECT (SELECT count(*) FROM gold_panel)
         + (SELECT count(*) FROM gold_nasional)
         + (SELECT count(*) FROM rekonsiliasi)
""").fetchone()[0]
print("baris Gold relasional:", gold)
EOF
```

### Cuplikan lineage dan validasi

```bash
python - <<'EOF'
import pandas as pd

panel = pd.read_parquet("data/gold/panel.parquet")
terisi = panel[panel["status_sel"] == "terisi"]
print("sel terisi:", len(terisi))
print("punya _berkas_raw:", terisi["_berkas_raw"].notna().sum())
print("punya _sha256_raw:", terisi["_sha256_raw"].notna().sum())
print("duplikat kunci panel:", panel.duplicated(["seri_kode", "wilayah_kode", "periode"]).sum())
EOF

python -m src.common.skema data/silver/silver.parquet
python -m pytest -q
```

Uji reproduksi Sprint 2: dari klon baru, jalankan `python unduh_data.py --kasus 3`, `python pipeline.py`, lalu bandingkan `data/gold/panel.parquet`, `nasional.parquet`, dan `rekonsiliasi.parquet` dengan repo asli menggunakan pola `pandas.testing.assert_frame_equal`. Catat waktu dan hasilnya.

## Demo Sprint 3 (±10 menit)

**Status:** tahap 7 (arsip 142 rilis WDI dan benchmark pandas vs DuckDB/Dask) belum diimplementasikan pada commit ini. Bagian ini adalah protokol demo yang sudah dapat dijalankan untuk unduh, inventaris, dan benchmark dasar. Angka hasil 142 rilis serta Dask baru ditampilkan setelah artefak Sprint 3 tersedia; jangan mengklaim angka yang belum diukur.

| Menit | Tunjukkan | Perintah atau berkas | Hasil yang diharapkan |
|---|---|---|---|
| 0–1 | Sprint Goal: skala dan finalisasi | `README.md`; `reports/tim.md` bagian Keterbatasan | 142 rilis, benchmark, laporan final |
| 1–3 | Unduh arsip WDI dan verifikasi jumlah rilis | `python unduh_data.py --arsip-wdi`; `find data/raw/wdi_arsip -name '*.tar.gz' \| wc -l` | 142 berkas `.tar.gz` |
| 3–5 | Inventaris satu rilis | Cuplikan `tarfile` di bawah | Nama rilis, jumlah anggota, contoh isi |
| 5–7 | Protokol benchmark pandas vs DuckDB | Cuplikan benchmark di bawah | Waktu dan jumlah grup untuk data uji |
| 7–8 | Bandingkan hasil, bukan hanya waktu | Cek jumlah grup dan nilai agregat kedua alat | Hasil sama; waktu dicatat |
| 8–9 | Finalisasi angka dan laporan | `python -m pytest -q`; `git status --short`; `git log --oneline -5`; `reports/tim.md`; `AI_LOG.md` | Tes lolos; working tree bersih; laporan konsisten |
| 9–10 | Batasan dan Q&A | `reports/tim.md` bagian Keterbatasan | Dask belum terpasang; hasil 142 rilis belum ada |

### Cuplikan unduh dan inventaris arsip

```bash
python unduh_data.py --arsip-wdi
find data/raw/wdi_arsip -name '*.tar.gz' | wc -l

python - <<'EOF'
from pathlib import Path
import tarfile

rilis = sorted(Path("data/raw/wdi_arsip").rglob("*.tar.gz"))
print("jumlah rilis:", len(rilis))
with tarfile.open(rilis[0]) as arsip:
    isi = arsip.getnames()
print("contoh rilis:", rilis[0].name)
print("jumlah anggota:", len(isi))
print("\n".join(isi[:8]))
EOF
```

### Cuplikan benchmark dasar

```bash
python - <<'EOF'
import time
import duckdb
import pandas as pd

silver = pd.read_parquet("data/silver/silver.parquet")
df = pd.concat([silver] * 5000, ignore_index=True)
print("baris uji:", len(df))

mulai = time.perf_counter()
hasil_pandas = df.groupby(["seri_kode", "periode"], as_index=False)["nilai"].mean()
print(f"pandas: {time.perf_counter() - mulai:.3f} detik, {len(hasil_pandas)} grup")

con = duckdb.connect()
mulai = time.perf_counter()
hasil_duckdb = con.execute(
    "SELECT seri_kode, periode, avg(nilai) AS nilai FROM df GROUP BY 1, 2"
).df()
print(f"duckdb: {time.perf_counter() - mulai:.3f} detik, {len(hasil_duckdb)} grup")

print("jumlah grup sama:", len(hasil_pandas) == len(hasil_duckdb))
EOF
```

Untuk demo final Sprint 3, ganti data sintetis dengan tabel gabungan hasil 142 rilis, tambahkan Dask setelah dependensinya tersedia, dan simpan hasil ke `results/kelompok-03/skala.json` dengan field minimal `alat`, `baris`, `detik`, `memori_mb`, dan `verifikasi`. Tampilkan hanya angka yang benar-benar dihasilkan pada saat demo.
