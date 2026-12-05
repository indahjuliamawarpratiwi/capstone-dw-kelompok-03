"""Tahap 4–6 — Gold (Sprint 2): panel, nasional, rekonsiliasi, dan DuckDB.

Menggabungkan keluaran nasional Sprint 1 dengan panel, nasional Gold,
dan rekonsiliasi Sprint 2.
"""
from src.gold import muat_sql, nasional, nasional_gold, panel, rekonsiliasi


def jalankan(silver, ekstraksi=None):
    hasil = nasional.jalankan(silver)
    hasil["panel"] = panel.jalankan(silver)
    hasil["nasional"] = nasional_gold.jalankan(silver)
    hasil["nasional_gold"] = hasil["nasional"]
    hasil["rekonsiliasi"] = rekonsiliasi.jalankan(hasil["nasional"])
    hasil["baris_sql"] = muat_sql.jalankan(silver, hasil)

    if ekstraksi is not None:
        hasil["ekstraksi"] = ekstraksi

    return hasil