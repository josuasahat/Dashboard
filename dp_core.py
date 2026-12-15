"""Logika analitik Executive Dashboard Dapur Prima (Sub-Topik 5 / DA 4).

Semua angka dihitung dari file hasil Sub-Topik 1-4 di folder data/, dengan aturan yang
sama persis seperti notebook MENU_ENGINEERING_PROMO_SUBTOPIK_4.ipynb (Bagian 5).
"""
from __future__ import annotations

import copy
import io
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# --------------------------------------------------------------------------------------
# Konstanta
# --------------------------------------------------------------------------------------
FILE_DATA = {
    "fact": "fact_penjualan.csv",
    "order": "order_perilaku_pelanggan.csv",
    "pelanggan": "hasil_segmentasi_churn_pelanggan.csv",
    "menu": "Hasil_Analisis_Performa_Menu.csv",
    "promo": "Hasil_Perbandingan_Promo.csv",
    "model": "evaluasi_model_ads.csv",
}
TAHUN_LALU, TAHUN_INI = 2024, 2025
LINGKUP_URUT = ["Semua", "Surabaya", "Yogyakarta"]
JAM_SIBUK = [11, 12, 13, 18, 19, 20]
HARI_ID = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
BULAN_PANJANG = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
                 "Agustus", "September", "Oktober", "November", "Desember"]

# arah "naik": makin besar makin baik | arah "turun": makin kecil makin baik
AMBANG_DEFAULT = {
    "omzet_grup_yoy":      {"label": "Omzet grup YoY",             "aman": 0.05,  "kritis": 0.00,  "arah": "naik",  "format": "pct"},
    "omzet_kota_yoy":      {"label": "Omzet kota YoY",             "aman": 0.00,  "kritis": -0.05, "arah": "naik",  "format": "pct"},
    "omzet_outlet_yoy":    {"label": "Omzet outlet YoY",           "aman": 0.00,  "kritis": -0.05, "arah": "naik",  "format": "pct"},
    "omzet_outlet_q4":     {"label": "Omzet outlet Q4 vs Q4",      "aman": 0.00,  "kritis": -0.15, "arah": "naik",  "format": "pct"},
    "order_yoy":           {"label": "Jumlah order YoY",           "aman": 0.00,  "kritis": -0.05, "arah": "naik",  "format": "pct"},
    "delivery_yoy":        {"label": "Omzet Delivery YoY",         "aman": 0.00,  "kritis": -0.05, "arah": "naik",  "format": "pct"},
    "rasio_promo":         {"label": "Porsi order berpromo",       "aman": 0.20,  "kritis": 0.30,  "arah": "turun", "format": "pct"},
    "aov_promo_vs_normal": {"label": "AOV promo vs tanpa promo",   "aman": -0.10, "kritis": -0.30, "arah": "naik",  "format": "pct"},
    "promo_di_jam_sibuk":  {"label": "Promo dipakai di jam sibuk", "aman": 0.40,  "kritis": 0.60,  "arah": "turun", "format": "pct"},
    "pelanggan_p1":        {"label": "Jumlah pelanggan P1",        "aman": 20,    "kritis": 40,    "arah": "turun", "format": "int"},
    "konsentrasi_vip":     {"label": "Porsi CLV pada VIP Aktif",   "aman": 0.50,  "kritis": 0.70,  "arah": "turun", "format": "pct"},
    "menu_dievaluasi":     {"label": "Menu Perlu Dievaluasi",      "aman": 4,     "kritis": 8,     "arah": "turun", "format": "int"},
    "roc_auc_model":       {"label": "ROC-AUC model churn",        "aman": 0.70,  "kritis": 0.65,  "arah": "naik",  "format": "dec"},
}
SINYAL_PERUBAHAN = {"omzet_grup_yoy", "omzet_kota_yoy", "omzet_outlet_yoy", "omzet_outlet_q4",
                    "order_yoy", "delivery_yoy", "aov_promo_vs_normal"}

WARNA = {
    "Surabaya": "#D6452F", "Yogyakarta": "#2F8F7A", "Semua": "#E9A23B",
    "saf": "#E9A23B", "indigo": "#34558B", "stone": "#9A8F86", "ink": "#1d1510",
    "Aman": "#2F8F7A", "Waspada": "#C9851A", "Kritis": "#D6452F",
}
URUTAN_KELAS = ["Menu Andalan", "Laris Harga Rendah", "Perlu Promosi", "Perlu Dievaluasi"]
WARNA_KELAS = {"Menu Andalan": "#2F8F7A", "Laris Harga Rendah": "#E9A23B", "Perlu Promosi": "#34558B", "Perlu Dievaluasi": "#D6452F"}
URUTAN_KLASTER = ["VIP Aktif (Family & Group)", "Reguler Hemat (Individual Aktif)",
                  "Big Spender Tertidur", "Pelanggan Pasif Bernilai Rendah"]
WARNA_KLASTER = dict(zip(URUTAN_KLASTER, ["#2F8F7A", "#34558B", "#E9A23B", "#9A8F86"]))
WARNA_VONIS = {"Pembanding": "#9A8F86", "Hentikan / redesain": "#D6452F", "Geser ke jam sepi": "#C9851A",
               "Pertahankan": "#2F8F7A", "Perketat syarat": "#34558B"}
FONT = "Plus Jakarta Sans, Segoe UI, Helvetica, Arial, sans-serif"


# --------------------------------------------------------------------------------------
# Format angka gaya Indonesia
# --------------------------------------------------------------------------------------
def _id(teks: str) -> str:
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def rp(v, presisi=1):
    if v is None or pd.isna(v):
        return "-"
    a, s = abs(v), "-" if v < 0 else ""
    if a >= 1e9:
        t = _id(f"{a/1e9:,.2f}") + " M"
    elif a >= 1e6:
        t = _id(f"{a/1e6:,.{presisi}f}") + " jt"
    elif a >= 1e3:
        t = _id(f"{a/1e3:,.0f}") + " rb"
    else:
        t = _id(f"{a:,.0f}")
    return f"{s}Rp{t}"


def pct(v, d=1, tanda=False):
    if v is None or pd.isna(v):
        return "-"
    awal = ("+" if v > 0 else "-" if v < 0 else "") if tanda else ("-" if v < 0 else "")
    return awal + _id(f"{abs(v)*100:.{d}f}") + "%"


def angka(v, d=0):
    return "-" if v is None or pd.isna(v) else _id(f"{v:,.{d}f}")


def tgl(d):
    return f"{d.day} {BULAN_PANJANG[d.month - 1]} {d.year}"


def hex_rgba(h, a):
    h = h.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


def status_ambang(nilai, kunci, ambang):
    a = ambang[kunci]
    if a["arah"] == "naik":
        return "Kritis" if nilai < a["kritis"] else ("Aman" if nilai >= a["aman"] else "Waspada")
    return "Kritis" if nilai > a["kritis"] else ("Aman" if nilai <= a["aman"] else "Waspada")


def fmt_ambang(v, kunci, ambang):
    f = ambang[kunci]["format"]
    return pct(v, 0) if f == "pct" else (angka(v, 2) if f == "dec" else angka(v))


def tampil_nilai(nilai, kunci, ambang):
    f = ambang[kunci]["format"]
    if f == "pct":
        return pct(nilai, 1, tanda=kunci in SINYAL_PERUBAHAN)
    return angka(nilai, 3) if f == "dec" else angka(nilai)


# --------------------------------------------------------------------------------------
# 1. Muat data
# --------------------------------------------------------------------------------------
def muat_data(folder: Path) -> dict:
    kurang = [f for f in FILE_DATA.values() if not (folder / f).exists()]
    if kurang:
        raise FileNotFoundError(f"File berikut tidak ada di {folder}: {kurang}")
    baca = lambda f, **kw: pd.read_csv(folder / f, encoding="utf-8-sig", **kw)
    d = {
        "fact": baca(FILE_DATA["fact"], parse_dates=["order_datetime"]),
        "order": baca(FILE_DATA["order"], parse_dates=["order_datetime"]),
        "pelanggan": baca(FILE_DATA["pelanggan"]),
        "menu": baca(FILE_DATA["menu"]),
        "promo": baca(FILE_DATA["promo"]),
        "model": baca(FILE_DATA["model"]),
    }
    o = d["order"]
    o["tahun"] = o["order_datetime"].dt.year
    o["bulan"] = o["order_datetime"].dt.to_period("M").dt.to_timestamp()
    o["kuartal"] = o["order_datetime"].dt.to_period("Q").astype(str)
    o["hari_no"] = o["order_datetime"].dt.dayofweek + 1
    o["jam"] = o["order_datetime"].dt.hour
    d["pelanggan"]["kode_prioritas"] = d["pelanggan"]["prioritas_retensi"].str[:2]

    # Rekonsiliasi dengan data item DA 1-2
    d["cek"] = {
        "order_cocok": o["order_id"].nunique() == d["fact"]["order_id"].nunique(),
        "omzet_cocok": int(o["total_belanja"].sum()) == int(d["fact"]["total_fix"].sum()),
        "pelanggan_unik": len(d["pelanggan"]) == d["pelanggan"]["customer_id"].nunique(),
    }
    return d


# --------------------------------------------------------------------------------------
# 2. Hitung semua tabel analisis
# --------------------------------------------------------------------------------------
def _ringkas_kpi(d):
    return {
        "omzet": d["total_belanja"].sum(),
        "jumlah_order": d["order_id"].nunique(),
        "aov": d["total_belanja"].mean(),
        "jumlah_tamu": d["party_size"].sum(),
        "belanja_per_tamu": d["total_belanja"].sum() / d["party_size"].sum(),
        "rasio_promo": d["pakai_promo"].mean(),
        "rasio_dine_in": (d["channel"] == "Dine In").mean(),
    }


def hitung_semua(data: dict, ambang: dict) -> dict:
    o, pel, menu, promo, model = data["order"], data["pelanggan"], data["menu"], data["promo"], data["model"]
    R = {"ambang": ambang}
    lingkup = {"Semua": o, "Surabaya": o[o["kota"] == "Surabaya"], "Yogyakarta": o[o["kota"] == "Yogyakarta"]}
    R["periode"] = (o["order_datetime"].min(), o["order_datetime"].max())

    # KPI
    baris = [{"lingkup": l, "tahun": th, **_ringkas_kpi(d[d["tahun"] == th])}
             for l, d in lingkup.items() for th in [TAHUN_LALU, TAHUN_INI]]
    metrik = ["omzet", "jumlah_order", "aov", "jumlah_tamu", "belanja_per_tamu", "rasio_promo", "rasio_dine_in"]
    kb = pd.DataFrame(baris).pivot(index="lingkup", columns="tahun", values=metrik)
    for m in metrik:
        kb[(m, "yoy")] = kb[(m, TAHUN_INI)] / kb[(m, TAHUN_LALU)] - 1
    R["kpi_banding"] = kb.reindex(LINGKUP_URUT)

    # Tren bulanan
    R["tren_bulanan"] = (o.groupby(["bulan", "kota"]).agg(omzet=("total_belanja", "sum"), jumlah_order=("order_id", "nunique"))
                         .reset_index())

    # Scorecard outlet
    baris = []
    for (nama, kota), g in o.groupby(["restaurant_name", "kota"]):
        a, b = g[g["tahun"] == TAHUN_LALU], g[g["tahun"] == TAHUN_INI]
        q4_lalu = g.loc[g["kuartal"] == f"{TAHUN_LALU}Q4", "total_belanja"].sum()
        q4_ini = g.loc[g["kuartal"] == f"{TAHUN_INI}Q4", "total_belanja"].sum()
        yoy = b["total_belanja"].sum() / a["total_belanja"].sum() - 1
        q4 = q4_ini / q4_lalu - 1
        s1, s2 = status_ambang(yoy, "omzet_outlet_yoy", ambang), status_ambang(q4, "omzet_outlet_q4", ambang)
        status = "Kritis" if "Kritis" in (s1, s2) else ("Waspada" if "Waspada" in (s1, s2) else "Aman")
        baris.append({"outlet": nama.replace("Dapur Prima ", ""), "kota": kota,
                      "omzet_2024": a["total_belanja"].sum(), "omzet_2025": b["total_belanja"].sum(),
                      "omzet_yoy": yoy, "q4_yoy": q4, "order_2025": b["order_id"].nunique(),
                      "aov_2025": b["total_belanja"].mean(), "rasio_promo_2025": b["pakai_promo"].mean(),
                      "rasio_dine_in_2025": (b["channel"] == "Dine In").mean(), "status": status})
    sc = pd.DataFrame(baris).sort_values("omzet_2025", ascending=False).reset_index(drop=True)
    sc.insert(0, "peringkat", range(1, len(sc) + 1))
    R["scorecard_outlet"] = sc

    # Peta panas
    jam_buka = list(range(o["jam"].min(), o["jam"].max() + 1))
    R["jam_buka"] = jam_buka
    R["heat"] = {l: d.pivot_table(index="hari_no", columns="jam", values="order_id", aggfunc="nunique", fill_value=0)
                 .reindex(index=range(1, 8), columns=jam_buka, fill_value=0) for l, d in lingkup.items()}

    # Mix channel & tipe pelanggan
    baris = []
    for l, d in lingkup.items():
        for dimensi, kolom in [("Channel", "channel"), ("Tipe pelanggan", "customer_type")]:
            g = d.groupby(kolom).agg(jumlah_order=("order_id", "nunique"), omzet=("total_belanja", "sum"),
                                     aov=("total_belanja", "mean"), rasio_promo=("pakai_promo", "mean"))
            o24 = d[d["tahun"] == TAHUN_LALU].groupby(kolom)["total_belanja"].sum()
            o25 = d[d["tahun"] == TAHUN_INI].groupby(kolom)["total_belanja"].sum()
            g["porsi_order"] = g["jumlah_order"] / g["jumlah_order"].sum()
            g["porsi_omzet"] = g["omzet"] / g["omzet"].sum()
            g["omzet_yoy"] = o25 / o24 - 1
            g = g.sort_values("omzet").reset_index().rename(columns={kolom: "label"})
            g.insert(0, "dimensi", dimensi)
            g.insert(0, "lingkup", l)
            baris.append(g)
    R["mix"] = pd.concat(baris, ignore_index=True)

    # Menu engineering
    R["batas_pop"] = (1 / menu["menu_id"].nunique()) * 0.70 * 100
    R["batas_nilai"] = menu["total_revenue"].sum() / menu["total_quantity"].sum()
    km = (menu.groupby("kategori_menu").agg(jumlah_menu=("menu_id", "nunique"), omzet=("total_revenue", "sum"),
                                            porsi=("total_quantity", "sum")).reindex(URUTAN_KELAS).fillna(0))
    km["porsi_omzet"] = km["omzet"] / km["omzet"].sum()
    R["kelas_menu"] = km

    # Rapor promo
    dasar = promo.set_index("promo_label").loc["Tanpa Promo"]
    R["promo_dasar"] = dasar
    rpo = promo.rename(columns={"promo_label": "promo", "jumlah_pesanan": "jumlah_order", "total_penjualan": "omzet",
                                "rata_rata_nilai_pesanan": "aov", "rata_rata_belanja_per_tamu": "belanja_per_tamu"}).copy()
    rpo["porsi_order"] = rpo["jumlah_order"] / rpo["jumlah_order"].sum()
    rpo["aov_vs_tanpa_promo"] = rpo["aov"] / dasar["rata_rata_nilai_pesanan"] - 1
    rpo["belanja_tamu_vs_tanpa_promo"] = rpo["belanja_per_tamu"] / dasar["rata_rata_belanja_per_tamu"] - 1
    rpo["porsi_di_jam_sibuk"] = rpo["promo"].map(o.assign(sibuk=o["jam"].isin(JAM_SIBUK)).groupby("promo_label")["sibuk"].mean())

    def vonis(r):
        if r["promo"] == "Tanpa Promo":
            return "Pembanding"
        if r["aov_vs_tanpa_promo"] < ambang["aov_promo_vs_normal"]["kritis"]:
            return "Hentikan / redesain"
        if r["porsi_di_jam_sibuk"] > ambang["promo_di_jam_sibuk"]["kritis"]:
            return "Geser ke jam sepi"
        if r["belanja_tamu_vs_tanpa_promo"] > 0:
            return "Pertahankan"
        return "Perketat syarat"
    rpo["vonis"] = rpo.apply(vonis, axis=1)
    R["rapor_promo"] = rpo

    # Segmen & prioritas
    rs = (pel.groupby("nama_cluster")
          .agg(jumlah_pelanggan=("customer_id", "count"), clv=("clv_historis", "sum"), recency=("recency", "mean"),
               frekuensi=("frequency", "mean"), aov=("avg_order_value", "mean"), rasio_promo=("rasio_promo", "mean"),
               prob_churn=("prob_churn", "mean"),
               risiko_tinggi=("risiko_churn", lambda s: (s == "Tinggi").sum()),
               risiko_sedang=("risiko_churn", lambda s: (s == "Sedang").sum()),
               risiko_rendah=("risiko_churn", lambda s: (s == "Rendah").sum()),
               potensi_hilang=("potensi_omzet_hilang", "sum"))
          .reindex(URUTAN_KLASTER))
    rs["porsi_pelanggan"] = rs["jumlah_pelanggan"] / rs["jumlah_pelanggan"].sum()
    rs["porsi_clv"] = rs["clv"] / rs["clv"].sum()
    R["ringkas_segmen"] = rs
    rp_ = (pel.groupby("prioritas_retensi")
           .agg(jumlah_pelanggan=("customer_id", "count"), rata_prob_churn=("prob_churn", "mean"),
                rata_aov=("avg_order_value", "mean"), potensi_hilang=("potensi_omzet_hilang", "sum"),
                tak_pernah_promo=("rasio_promo", lambda s: (s == 0).mean())))
    rp_["porsi_potensi_hilang"] = rp_["potensi_hilang"] / rp_["potensi_hilang"].sum()
    R["ringkas_prioritas"] = rp_
    R["batas_aov_tinggi"] = pel["avg_order_value"].quantile(0.75)
    R["total_potensi_hilang"] = pel["potensi_omzet_hilang"].sum()
    R["P1"] = pel[pel["kode_prioritas"] == "P1"]
    R["top_p1"] = (R["P1"].sort_values("potensi_omzet_hilang", ascending=False)
                   [["customer_id", "kota", "customer_type", "nama_cluster", "recency", "frequency",
                     "avg_order_value", "prob_churn", "potensi_omzet_hilang"]].reset_index(drop=True))

    R["monitoring"] = _bangun_monitoring(R, data, ambang)
    R["rekomendasi"] = _bangun_rekomendasi(R, data)
    return R


def nilai_kpi(R, lingkup, metrik, tahun=TAHUN_INI):
    return R["kpi_banding"].loc[lingkup, (metrik, tahun)]


def _bangun_monitoring(R, data, ambang):
    kpi = lambda l, m, t=TAHUN_INI: nilai_kpi(R, l, m, t)
    sc, mix, rpo = R["scorecard_outlet"], R["mix"], R["rapor_promo"]
    terlemah = sc.loc[sc["omzet_yoy"].idxmin()]
    q4_terlemah = sc.loc[sc["q4_yoy"].idxmin()]
    delivery = mix[(mix["lingkup"] == "Semua") & (mix["label"] == "Delivery")].iloc[0]
    pr = rpo[rpo["promo"] != "Tanpa Promo"]
    promo_aov = pr.sort_values("aov_vs_tanpa_promo").iloc[0]
    promo_sibuk = pr.sort_values("porsi_di_jam_sibuk").iloc[-1]
    auc_lr = data["model"].set_index("model").loc["Logistic Regression", "roc_auc"]
    sinyal = [
        ("Penjualan", "Pertumbuhan omzet grup (YoY)", kpi("Semua", "omzet", "yoy"), "omzet_grup_yoy", "Direksi", "Bulanan"),
        ("Penjualan", "Pertumbuhan omzet Surabaya (YoY)", kpi("Surabaya", "omzet", "yoy"), "omzet_kota_yoy", "Area Manager Surabaya", "Mingguan"),
        ("Penjualan", "Pertumbuhan omzet Yogyakarta (YoY)", kpi("Yogyakarta", "omzet", "yoy"), "omzet_kota_yoy", "Area Manager Yogyakarta", "Mingguan"),
        ("Outlet", f"Outlet terlemah: {terlemah['outlet']} (YoY)", terlemah["omzet_yoy"], "omzet_outlet_yoy", "Manajer Outlet", "Mingguan"),
        ("Outlet", f"Q4 terlemah: {q4_terlemah['outlet']} (Q4 vs Q4)", q4_terlemah["q4_yoy"], "omzet_outlet_q4", "Manajer Outlet", "Mingguan"),
        ("Traffic", "Pertumbuhan jumlah order (YoY)", kpi("Semua", "jumlah_order", "yoy"), "order_yoy", "Operasional", "Harian"),
        ("Channel", "Omzet Delivery (YoY)", delivery["omzet_yoy"], "delivery_yoy", "Digital Lead", "Mingguan"),
        ("Promo", "Porsi order memakai promo (2025)", kpi("Semua", "rasio_promo"), "rasio_promo", "Marketing", "Mingguan"),
        ("Promo", f"AOV {promo_aov['promo']} vs tanpa promo", promo_aov["aov_vs_tanpa_promo"], "aov_promo_vs_normal", "Marketing", "Bulanan"),
        ("Promo", f"{promo_sibuk['promo']} dipakai di jam sibuk", promo_sibuk["porsi_di_jam_sibuk"], "promo_di_jam_sibuk", "Marketing", "Bulanan"),
        ("Pelanggan", "Pelanggan P1 (bernilai tinggi & berisiko)", len(R["P1"]), "pelanggan_p1", "CRM", "Mingguan"),
        ("Pelanggan", "Ketergantungan CLV pada VIP Aktif", R["ringkas_segmen"].loc[URUTAN_KLASTER[0], "porsi_clv"], "konsentrasi_vip", "CRM", "Kuartalan"),
        ("Menu", "Jumlah menu kelas Perlu Dievaluasi", R["kelas_menu"].loc["Perlu Dievaluasi", "jumlah_menu"], "menu_dievaluasi", "Head Chef", "Kuartalan"),
        ("Model", "ROC-AUC model churn (data uji)", auc_lr, "roc_auc_model", "Data Team", "Kuartalan"),
    ]
    tabel = []
    for area, nama, nilai, kunci, pemilik, ritme in sinyal:
        a = ambang[kunci]
        tanda, lawan = ("≥", "<") if a["arah"] == "naik" else ("≤", ">")
        tabel.append({"area": area, "sinyal": nama, "nilai": float(nilai), "nilai_tampil": tampil_nilai(nilai, kunci, ambang),
                      "ambang": f"Aman {tanda} {fmt_ambang(a['aman'], kunci, ambang)} | Kritis {lawan} {fmt_ambang(a['kritis'], kunci, ambang)}",
                      "status": status_ambang(nilai, kunci, ambang), "pemilik": pemilik, "ritme": ritme, "kunci": kunci})
    urut = {"Kritis": 0, "Waspada": 1, "Aman": 2}
    return pd.DataFrame(tabel).sort_values("status", key=lambda s: s.map(urut), kind="stable").reset_index(drop=True)


def _bangun_rekomendasi(R, data):
    kpi = lambda l, m, t=TAHUN_INI: nilai_kpi(R, l, m, t)
    sc, mx, rpo = R["scorecard_outlet"], R["mix"].set_index(["lingkup", "dimensi", "label"]), R["rapor_promo"]
    km, rs, P1 = R["kelas_menu"], R["ringkas_segmen"], R["P1"]
    lr = data["model"].set_index("model")
    sby_turun = sc[(sc["kota"] == "Surabaya") & (sc["omzet_yoy"] < 0)]
    q4_terburuk = sc.loc[sc["q4_yoy"].idxmin()]
    outlet_terburuk = sc.loc[sc["omzet_yoy"].idxmin()]
    pilih = lambda v: rpo[rpo["vonis"] == v].iloc[0] if (rpo["vonis"] == v).any() else None
    p_bocor, p_sibuk, p_baik = pilih("Hentikan / redesain"), pilih("Geser ke jam sepi"), pilih("Pertahankan")
    bst = rs.loc["Big Spender Tertidur"]

    bukti_promo = []
    if p_bocor is not None:
        bukti_promo.append(f"{p_bocor['promo']} hanya menghasilkan AOV {rp(p_bocor['aov'])} ({pct(p_bocor['aov_vs_tanpa_promo'], tanda=True)} vs tanpa promo).")
    if p_sibuk is not None:
        bukti_promo.append(f"{pct(p_sibuk['porsi_di_jam_sibuk'], 0)} pemakaian {p_sibuk['promo']} jatuh di jam yang sudah ramai.")
    if p_baik is not None:
        bukti_promo.append(f"Hanya {p_baik['promo']} yang menaikkan belanja per tamu ({pct(p_baik['belanja_tamu_vs_tanpa_promo'], tanda=True)}).")
    aksi_promo = []
    if p_bocor is not None:
        aksi_promo.append(f"Hentikan {p_bocor['promo']} atau ubah jadi paket dengan minimum belanja")
    if p_sibuk is not None:
        aksi_promo.append(f"Geser {p_sibuk['promo']} ke jam sepi 14.00-17.00 pada hari kerja")
    if p_baik is not None:
        aksi_promo.append(f"Pertahankan {p_baik['promo']} dan kaitkan dengan reservasi rombongan")

    return pd.DataFrame([
        {"no": 1, "prioritas": "Tinggi", "waktu": "0-90 hari", "warna": "#D6452F", "keputusan": "Program turnaround Surabaya",
         "bukti": (f"Omzet Surabaya {pct(kpi('Surabaya', 'omzet', 'yoy'), tanda=True)} YoY; {len(sby_turun)} dari 3 outlet turun. "
                   f"{outlet_terburuk['outlet']} {pct(outlet_terburuk['omzet_yoy'], tanda=True)}, {q4_terburuk['outlet']} anjlok "
                   f"{pct(q4_terburuk['q4_yoy'], tanda=True)} di Q4. Omzet Delivery Surabaya "
                   f"{pct(mx.loc[('Surabaya', 'Channel', 'Delivery'), 'omzet_yoy'], tanda=True)}."),
         "aksi": ["Audit operasional & mystery guest di outlet berstatus Kritis",
                  "Tiru resep Yogyakarta: paket rombongan Dine In untuk Group & Family",
                  "Pulihkan delivery: rating aplikasi, waktu antar, menu tahan perjalanan"],
         "target": "Omzet Surabaya kembali ≥ 0% YoY pada Q2 2026", "pemilik": "Area Manager Surabaya"},
        {"no": 2, "prioritas": "Tinggi", "waktu": "Bulan ini", "warna": "#E9A23B",
         "keputusan": "Rasionalisasi promo: dari diskon massal ke promo bertarget", "bukti": " ".join(bukti_promo),
         "aksi": aksi_promo, "target": "Order berpromo ≤ 20%, AOV order promo ≥ AOV tanpa promo", "pemilik": "Marketing"},
        {"no": 3, "prioritas": "Tinggi", "waktu": "0-90 hari", "warna": "#2F8F7A",
         "keputusan": "Selamatkan Big Spender Tertidur tanpa membakar margin",
         "bukti": (f"{len(P1)} pelanggan P1 bernilai tinggi & berisiko; {pct((P1['rasio_promo'] == 0).mean(), 0)} tidak pernah memakai promo. "
                   f"Total potensi omzet hilang {rp(R['total_potensi_hilang'])} per tahun, {rp(bst['potensi_hilang'])} di antaranya dari "
                   f"klaster Big Spender Tertidur ({int(bst['jumlah_pelanggan'])} pelanggan)."),
         "aksi": ["Kontak personal manajer outlet via WhatsApp + undangan reservasi rombongan",
                  "Follow-up 7 hari setelah kunjungan pertama untuk membentuk kunjungan ke-2 dan ke-3",
                  "P3 cukup lewat promo otomatis berbiaya rendah (gratis minuman)"],
         "target": "≥ 30% pelanggan P1 kembali bertransaksi dalam 90 hari", "pemilik": "CRM & manajer outlet"},
        {"no": 4, "prioritas": "Sedang", "waktu": "Kuartal ini", "warna": "#34558B",
         "keputusan": "Rekayasa menu: dorong Menu Andalan, jadikan minuman attach item",
         "bukti": (f"Menu Andalan ({int(km.loc['Menu Andalan', 'jumlah_menu'])} menu) menyumbang {pct(km.loc['Menu Andalan', 'porsi_omzet'], 0)} omzet. "
                   f"{int(km.loc['Perlu Dievaluasi', 'jumlah_menu'])} menu masuk kelas Perlu Dievaluasi dan hanya menyumbang "
                   f"{pct(km.loc['Perlu Dievaluasi', 'porsi_omzet'], 0)} omzet."),
         "aksi": ["Bundling makanan utama Andalan dengan minuman Laris Harga Rendah",
                  "Pangkas atau ganti menu Perlu Dievaluasi dengan performa terendah",
                  "Tampilkan menu Perlu Promosi di posisi utama buku menu & aplikasi"],
         "target": "Menu Perlu Dievaluasi ≤ 4, porsi omzet Menu Andalan naik", "pemilik": "Head Chef & Marketing"},
        {"no": 5, "prioritas": "Fondasi", "waktu": "6 bulan", "warna": "#9A8F86",
         "keputusan": "Bangun fondasi data & ritme keputusan mingguan",
         "bukti": (f"Model churn (ROC-AUC {angka(lr.loc['Logistic Regression', 'roc_auc'], 2)}) mengalahkan aturan manual "
                   f"({angka(lr.loc['Baseline (recency > 90 hari)', 'roc_auc'], 2)}), tetapi ID pelanggan masih simulasi "
                   f"dan data belum memuat biaya & nilai diskon."),
         "aksi": ["Luncurkan program member/loyalty agar ID pelanggan nyata tercatat di POS",
                  "Tambahkan kolom cost_price dan discount_amount di POS agar dampak promo terukur dalam laba",
                  "Review dashboard ini setiap minggu; retrain model setiap kuartal"],
         "target": "≥ 60% transaksi tertaut ke ID member dalam 6 bulan", "pemilik": "Direksi & Data Team"},
    ])


# --------------------------------------------------------------------------------------
# 3. Grafik Plotly
# --------------------------------------------------------------------------------------
def tema(fig, tinggi=360, legend=True):
    fig.update_layout(
        height=tinggi, margin=dict(l=8, r=8, t=36 if legend else 12, b=8),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color="#4a3d33"),
        hoverlabel=dict(bgcolor="#fffaf2", bordercolor="#e5d6bf", font=dict(family=FONT, color="#1d1510")),
        showlegend=legend, legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor="#efe5d6", zerolinecolor="#e2d4bf", linecolor="#e2d4bf")
    fig.update_yaxes(gridcolor="#efe5d6", zerolinecolor="#e2d4bf", linecolor="#e2d4bf")
    return fig


def fig_tren(R, lingkup):
    t_all = R["tren_bulanan"]
    fig = go.Figure()
    for kota in ["Surabaya", "Yogyakarta"]:
        t = t_all[t_all["kota"] == kota]
        redup = lingkup not in ("Semua", kota)
        fig.add_trace(go.Scatter(
            x=t["bulan"], y=t["omzet"], name=kota, mode="lines+markers",
            line=dict(color=hex_rgba(WARNA[kota], 0.22 if redup else 1), width=2 if redup else 3),
            marker=dict(size=4 if redup else 6, color=hex_rgba(WARNA[kota], 0.22 if redup else 1)),
            fill="tozeroy", fillcolor=hex_rgba(WARNA[kota], 0.04 if redup else 0.12),
            customdata=np.stack([t["omzet"].map(rp), t["jumlah_order"]], axis=1),
            hovertemplate="<b>" + kota + "</b><br>%{x|%b %Y}<br>Omzet %{customdata[0]}<br>Order %{customdata[1]}<extra></extra>"))
    fig.add_shape(type="line", x0="2025-01-01", x1="2025-01-01", y0=0, y1=1, yref="paper", line=dict(color="#9A8F86", dash="dot", width=1.5))
    fig.add_annotation(x="2025-01-01", y=1, yref="paper", text="2025", showarrow=False, xanchor="left", yanchor="top", font=dict(color="#9A8F86"))
    fig.update_yaxes(tickprefix="Rp", tickformat="~s", rangemode="tozero")
    fig.update_xaxes(dtick="M3", tickformat="%b '%y")
    return tema(fig, 380)


SKALA_PANAS = [[0, "#F6EDDF"], [0.3, "#EFC27A"], [0.55, "#E9A23B"], [0.8, "#D6452F"], [1, "#7A1E12"]]


def fig_heat(R, lingkup):
    h = R["heat"][lingkup]
    fig = go.Figure(go.Heatmap(
        z=h.values, x=[f"{j:02d}" for j in R["jam_buka"]], y=HARI_ID, colorscale=SKALA_PANAS, zmin=0, zmax=h.values.max(),
        xgap=3, ygap=3, text=h.values, texttemplate="%{text}", textfont=dict(size=10), showscale=False,
        hovertemplate="%{y}, pukul %{x}.00<br><b>%{z} order</b><extra></extra>"))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(side="top", showgrid=False, type="category")
    return tema(fig, 400, legend=False)


def fig_mix(R, lingkup):
    mix = R["mix"]
    fig = make_subplots(rows=2, cols=1, vertical_spacing=0.16, subplot_titles=("Channel", "Tipe pelanggan"))
    for r, dimensi in enumerate(["Channel", "Tipe pelanggan"], start=1):
        m = mix[(mix["lingkup"] == lingkup) & (mix["dimensi"] == dimensi)]
        label_y = [f"<b>{l}</b><br><span style='font-size:10px;color:#9A8F86'>AOV {rp(a)}</span>" for l, a in zip(m["label"], m["aov"])]
        xs, ys = [], []
        for (_, x), ly in zip(m.iterrows(), label_y):
            xs += [x["porsi_order"], x["porsi_omzet"], None]
            ys += [ly, ly, None]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="#d8cab5", width=5), hoverinfo="skip", showlegend=False), row=r, col=1)
        warna = [WARNA["Aman"] if a >= b else WARNA["Kritis"] for a, b in zip(m["porsi_omzet"], m["porsi_order"])]
        cd = np.stack([m["label"], m["porsi_order"].map(pct), m["porsi_omzet"].map(pct), m["aov"].map(rp)], axis=1)
        ht = "<b>%{customdata[0]}</b><br>Porsi order %{customdata[1]}<br>Porsi omzet %{customdata[2]}<br>AOV %{customdata[3]}<extra></extra>"
        fig.add_trace(go.Scatter(x=m["porsi_order"], y=label_y, mode="markers", name="Porsi order",
                                 marker=dict(size=13, color="white", line=dict(color="#7d6f64", width=2.5)),
                                 customdata=cd, showlegend=(r == 1), hovertemplate=ht), row=r, col=1)
        fig.add_trace(go.Scatter(x=m["porsi_omzet"], y=label_y, mode="markers+text", name="Porsi omzet",
                                 marker=dict(size=15, color=warna), text=m["porsi_omzet"].map(lambda v: pct(v, 0)),
                                 textposition=["middle right" if a >= b else "middle left" for a, b in zip(m["porsi_omzet"], m["porsi_order"])],
                                 textfont=dict(size=11, color=warna), cliponaxis=False,
                                 customdata=cd, showlegend=(r == 1), hovertemplate=ht), row=r, col=1)
    fig.update_xaxes(tickformat=".0%", range=[0, 0.92])
    tema(fig, 420)
    fig.update_layout(margin=dict(t=64), legend=dict(y=1.1))
    fig.update_annotations(font=dict(size=12, color="#7d6f64"), xanchor="left", x=0)
    return fig


def fig_menu(R, menu):
    bp, bv = R["batas_pop"], R["batas_nilai"]
    fig = go.Figure()
    xmax, ymax = menu["popularitas_pct"].max() * 1.12, menu["rata_revenue_per_porsi"].max() * 1.12
    for x0, x1, y0, y1, k in [(bp, xmax, bv, ymax, "Menu Andalan"), (bp, xmax, 0, bv, "Laris Harga Rendah"),
                              (0, bp, bv, ymax, "Perlu Promosi"), (0, bp, 0, bv, "Perlu Dievaluasi")]:
        fig.add_shape(type="rect", x0=x0, x1=x1, y0=y0, y1=y1, fillcolor=WARNA_KELAS[k], opacity=0.07, line_width=0, layer="below")
    fig.add_shape(type="line", x0=bp, x1=bp, y0=0, y1=ymax, line=dict(dash="dash", color="#9A8F86"))
    fig.add_shape(type="line", x0=0, x1=xmax, y0=bv, y1=bv, line=dict(dash="dash", color="#9A8F86"))
    posisi = {menu.loc[menu["total_revenue"].idxmax(), "menu_name"]: "top center",
              menu.loc[menu["rata_revenue_per_porsi"].idxmax(), "menu_name"]: "top center",
              menu.loc[menu["total_quantity"].idxmax(), "menu_name"]: "top center",
              menu.loc[menu["total_quantity"].idxmin(), "menu_name"]: "top center"}
    for n in menu.loc[menu["kategori_menu"] == "Perlu Promosi", "menu_name"]:
        posisi[n] = "middle left"
    for k in URUTAN_KELAS:
        m = menu[menu["kategori_menu"] == k]
        if m.empty:
            continue
        fig.add_trace(go.Scatter(
            x=m["popularitas_pct"], y=m["rata_revenue_per_porsi"], mode="markers+text", name=k,
            marker=dict(size=m["total_revenue"], sizemode="area", sizeref=2 * menu["total_revenue"].max() / 46**2,
                        color=WARNA_KELAS[k], opacity=0.8, line=dict(color="white", width=1.5)),
            text=[n if n in posisi else "" for n in m["menu_name"]],
            textposition=[posisi.get(n, "top center") for n in m["menu_name"]], textfont=dict(size=10, color="#4a3d33"),
            customdata=np.stack([m["menu_name"], m["total_quantity"].map(angka), m["total_revenue"].map(rp),
                                 m["rata_revenue_per_porsi"].map(rp)], axis=1),
            hovertemplate="<b>%{customdata[0]}</b><br>Porsi terjual %{customdata[1]}<br>Popularitas %{x:.2f}%<br>Nilai/porsi %{customdata[3]}<br>Omzet %{customdata[2]}<extra>" + k + "</extra>"))
    fig.update_xaxes(title="Popularitas (% porsi terjual)", ticksuffix="%", range=[0, xmax])
    fig.update_yaxes(title="Nilai per porsi", tickprefix="Rp", tickformat="~s", range=[0, ymax])
    return tema(fig, 460)


def fig_promo(R):
    rpo = R["rapor_promo"]
    p = rpo[rpo["promo"] != "Tanpa Promo"].iloc[::-1]
    fig = go.Figure()
    for kolom, nama, warna in [("aov_vs_tanpa_promo", "AOV vs tanpa promo", WARNA["indigo"]),
                               ("belanja_tamu_vs_tanpa_promo", "Belanja per tamu vs tanpa promo", WARNA["saf"])]:
        fig.add_trace(go.Bar(y=p["promo"], x=p[kolom], name=nama, orientation="h", marker_color=warna,
                             text=p[kolom].map(lambda v: pct(v, tanda=True)), textposition="outside", cliponaxis=False,
                             hovertemplate="<b>%{y}</b><br>" + nama + ": %{text}<extra></extra>"))
    fig.add_vline(x=0, line_color="#4a3d33", line_width=1)
    fig.update_layout(barmode="group", bargap=0.3)
    fig.update_xaxes(tickformat=".0%", range=[p[["aov_vs_tanpa_promo", "belanja_tamu_vs_tanpa_promo"]].min().min() * 1.25, 0.45])
    return tema(fig, 380)


def fig_matriks(R, pel, lingkup):
    batas = R["batas_aov_tinggi"]
    data = pel if lingkup == "Semua" else pel[pel["kota"] == lingkup]
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0.5, x1=1, y0=batas, y1=pel["avg_order_value"].max() * 1.05,
                  fillcolor="#D6452F", opacity=0.08, line_width=0, layer="below")
    for k in URUTAN_KLASTER:
        m = data[data["nama_cluster"] == k]
        if m.empty:
            continue
        p1 = m["kode_prioritas"] == "P1"
        fig.add_trace(go.Scatter(
            x=m["prob_churn"], y=m["avg_order_value"], mode="markers", name=k.split(" (")[0],
            marker=dict(size=np.where(p1, 9, 6), color=WARNA_KLASTER[k], opacity=0.75,
                        line=dict(color=np.where(p1, "#1d1510", "rgba(0,0,0,0)"), width=1)),
            customdata=np.stack([m["customer_id"], m["kode_prioritas"], m["kota"], m["customer_type"],
                                 m["avg_order_value"].map(rp), m["potensi_omzet_hilang"].map(rp)], axis=1),
            hovertemplate="<b>%{customdata[0]}</b> · %{customdata[1]}<br>%{customdata[2]} / %{customdata[3]}"
                          "<br>Peluang churn %{x:.0%}<br>AOV %{customdata[4]}<br>Potensi hilang %{customdata[5]}<extra></extra>"))
    fig.add_shape(type="line", x0=0.5, x1=0.5, y0=0, y1=1, yref="paper", line=dict(dash="dash", color="#9A8F86"))
    fig.add_shape(type="line", x0=0, x1=1, y0=batas, y1=batas, line=dict(dash="dash", color="#9A8F86"))
    for teks, x, y, xa, ya, w in [("P1 · Selamatkan segera", 0.99, 0.99, "right", "top", "#D6452F"),
                                  ("P2 · Pertahankan", 0.01, 0.99, "left", "top", "#2F8F7A"),
                                  ("P3 · Reaktivasi hemat", 0.99, 0.02, "right", "bottom", "#B37714"),
                                  ("P4 · Pantau", 0.01, 0.02, "left", "bottom", "#7d6f64")]:
        fig.add_annotation(x=x, y=y, xref="paper", yref="paper", text=f"<b>{teks}</b>", showarrow=False,
                           xanchor=xa, yanchor=ya, font=dict(color=w, size=12))
    fig.update_xaxes(title="Peluang churn 6 bulan ke depan", tickformat=".0%", range=[0, 1])
    fig.update_yaxes(title="Nilai per kunjungan (AOV)", tickprefix="Rp", tickformat="~s", rangemode="tozero")
    return tema(fig, 460)


# --------------------------------------------------------------------------------------
# 4. Export
# --------------------------------------------------------------------------------------
def excel_laporan(R) -> bytes:
    buf = io.BytesIO()
    kb = R["kpi_banding"].copy()
    kb.columns = [f"{m}_{t}" for m, t in kb.columns]
    rek = R["rekomendasi"].drop(columns=["warna"]).assign(aksi=lambda d: d["aksi"].map(" | ".join))
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        kb.reset_index().to_excel(w, sheet_name="KPI Eksekutif", index=False)
        R["scorecard_outlet"].to_excel(w, sheet_name="Scorecard Outlet", index=False)
        R["rapor_promo"].to_excel(w, sheet_name="Rapor Promo", index=False)
        R["kelas_menu"].reset_index().to_excel(w, sheet_name="Kelas Menu", index=False)
        R["ringkas_segmen"].reset_index().to_excel(w, sheet_name="Segmen Pelanggan", index=False)
        R["top_p1"].to_excel(w, sheet_name="Daftar P1", index=False)
        R["monitoring"].drop(columns=["kunci"]).to_excel(w, sheet_name="Monitoring", index=False)
        rek.to_excel(w, sheet_name="Rekomendasi", index=False)
    return buf.getvalue()


def ambang_baru() -> dict:
    return copy.deepcopy(AMBANG_DEFAULT)
