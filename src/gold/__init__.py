"""Tahap Gold: panel provinsi, tabel nasional, rekonsiliasi, dan DuckDB."""

from src.gold import muat_sql, panel, rekonsiliasi


def jalankan(silver):
    hasil = panel.jalankan(silver)
    hasil.update(
        rekonsiliasi.jalankan(hasil["nasional_gold"])
    )
    hasil["baris_sql"] = muat_sql.jalankan(silver, hasil)
    return hasil
