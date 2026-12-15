"""Dapur Prima Command Center: Executive Dashboard & Strategic Decision (Sub-Topik 5 / DA 4).

Jalankan lokal : streamlit run app.py
Deploy         : Streamlit Community Cloud (lihat README.md)
"""
import html
import inspect
import json
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))  # agar dp_core.py selalu ditemukan
import dp_core as dp  # noqa: E402

st.set_page_config(page_title="Dapur Prima · Executive Dashboard", page_icon="🍛",
                   layout="wide", initial_sidebar_state="auto")

DATA_DIR = Path(__file__).parent / "data"
esc = lambda s: html.escape(str(s))
PLOT_CFG = {"displayModeBar": False, "responsive": True}


def tampilkan_html(s: str):
    """Render HTML tanpa indentasi agar tidak dianggap blok kode oleh Markdown."""
    st.markdown("\n".join(baris.strip() for baris in s.splitlines() if baris.strip()), unsafe_allow_html=True)


_PLOTLY_PUNYA_WIDTH = "width" in inspect.signature(st.plotly_chart).parameters


def grafik(fig):
    # Streamlit baru memakai width="stretch"; versi lama memakai use_container_width
    if _PLOTLY_PUNYA_WIDTH:
        st.plotly_chart(fig, config=PLOT_CFG, width="stretch")
    else:
        st.plotly_chart(fig, config=PLOT_CFG, use_container_width=True)


# --------------------------------------------------------------------------------------
# Gaya visual
# --------------------------------------------------------------------------------------
tampilkan_html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
:root{--cream:#F7EFE2;--paper:#FBF7F0;--panel:#FFFFFF;--line:#EADFCF;--muted:#7d6f64;--fg:#241a13;
 --saf:#E9A23B;--chili:#D6452F;--pandan:#2F8F7A;--indigo:#34558B;--ok:#2F8F7A;--warn:#C9851A;--bad:#D6452F}
html,body,[class*="css"],.stApp,.stMarkdown,button,input,select{font-family:'Plus Jakarta Sans',system-ui,-apple-system,'Segoe UI',sans-serif}
.stApp{background:var(--paper)}
.block-container{padding-top:1.6rem;padding-bottom:3rem;max-width:1360px}
[data-testid="stSidebar"]{background:#1d140e}
[data-testid="stSidebar"] *{color:#F7EFE2}
[data-testid="stSidebar"] input{color:#1d140e!important}
[data-testid="stSidebar"] [data-testid="stExpander"] details{border-color:rgba(247,239,226,.2)}
[data-testid="stSidebar"] .stDownloadButton button{background:rgba(255,255,255,.06);border:1px solid rgba(247,239,226,.25);width:100%}
[data-testid="stSidebar"] .stDownloadButton button:hover{border-color:var(--saf);color:var(--saf)}
.serif{font-family:'Fraunces',Georgia,serif;font-weight:400}
.muted{color:var(--muted);font-size:12px}
.good{color:var(--ok)}.bad{color:var(--bad)}.warn{color:var(--warn)}
/* HERO */
.hero{position:relative;overflow:hidden;border-radius:26px;color:var(--cream);padding:clamp(20px,3.6vw,42px);margin-bottom:4px;
 background:radial-gradient(110% 90% at 100% 0%,rgba(233,162,59,.38),transparent 55%),radial-gradient(90% 80% at 0% 100%,rgba(47,143,122,.38),transparent 60%),linear-gradient(135deg,#1a120c,#2d1b10 55%,#130e0a)}
.hero:before{content:"";position:absolute;inset:0;opacity:.12;pointer-events:none;background-size:56px 56px;
 background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='56' height='56' viewBox='0 0 56 56'%3E%3Cg fill='none' stroke='%23F7EFE2' stroke-width='1.2'%3E%3Cellipse cx='28' cy='14' rx='7' ry='12'/%3E%3Cellipse cx='28' cy='42' rx='7' ry='12'/%3E%3Cellipse cx='14' cy='28' rx='12' ry='7'/%3E%3Cellipse cx='42' cy='28' rx='12' ry='7'/%3E%3Ccircle cx='28' cy='28' r='2.4' fill='%23F7EFE2'/%3E%3C/g%3E%3C/svg%3E");
 -webkit-mask-image:linear-gradient(115deg,transparent 20%,#000 70%);mask-image:linear-gradient(115deg,transparent 20%,#000 70%)}
.hero>*{position:relative}
.eyebrow{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:rgba(247,239,226,.72)}
.eyebrow span{border:1px solid rgba(247,239,226,.25);border-radius:99px;padding:4px 11px}
.eyebrow .hot{background:var(--saf);border-color:var(--saf);color:#1a120c;font-weight:700}
.hero h1{font-family:'Fraunces',Georgia,serif!important;font-weight:400!important;font-size:clamp(34px,5.6vw,64px)!important;line-height:1!important;margin:16px 0 8px!important;padding:0!important;color:var(--cream)!important;letter-spacing:-.015em}
.hero h1 em{color:var(--saf)}
.hero .sub{color:rgba(247,239,226,.7);margin:0 0 16px;max-width:80ch;font-size:14px;line-height:1.5}
.lede{max-width:66ch;font-size:clamp(15px,1.6vw,18.5px);line-height:1.6;margin:0}
.lede b{color:#fff}.lede b.up{color:#86ecd0}.lede b.down{color:#ffb2a3}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,140px),1fr));gap:12px;margin-top:6px}
.kpi{background:linear-gradient(160deg,#2a1d14,#1d150f);border:1px solid #3a2b20;border-radius:18px;padding:16px;min-height:122px;display:flex;flex-direction:column;gap:6px;color:var(--cream);transition:transform .3s;animation:naik .6s cubic-bezier(.2,.7,.2,1) both}
.kpi:nth-child(2){animation-delay:.05s}.kpi:nth-child(3){animation-delay:.1s}.kpi:nth-child(4){animation-delay:.15s}.kpi:nth-child(5){animation-delay:.2s}.kpi:nth-child(6){animation-delay:.25s}
.kpi:hover{transform:translateY(-3px)}
.kpi .lbl{font-size:12px;color:rgba(247,239,226,.72)}
.kpi .val{font-family:'Fraunces',Georgia,serif;font-size:clamp(21px,2vw,30px);line-height:1.05;color:#fff;white-space:nowrap}
.kpi .foot{font-size:12px;color:rgba(247,239,226,.62);margin-top:auto}
.kpi.alert{background:linear-gradient(160deg,#7a2a1c,#3a1a12);border-color:#8f3a28}
.pill{display:inline-block;border-radius:99px;padding:1px 8px;font-weight:700}
.pill.good{background:rgba(47,143,122,.3);color:#8ff0d2}.pill.bad{background:rgba(214,69,47,.32);color:#ffb3a5}
@keyframes naik{from{opacity:0;transform:translateY(14px)}}
/* Section head */
.head{display:grid;grid-template-columns:auto 1fr;gap:2px 16px;align-items:end;border-bottom:1px solid var(--line);padding-bottom:12px;margin:8px 0 14px}
.head .no{font-family:'Fraunces',Georgia,serif;font-size:clamp(40px,5vw,58px);line-height:.85;color:var(--saf);grid-row:span 2}
.head h2{margin:0!important;padding:0!important;font-family:'Fraunces',Georgia,serif!important;font-weight:400!important;font-size:clamp(21px,2.3vw,28px)!important;color:var(--fg)}
.head p{margin:0;color:var(--muted);font-size:13.5px}
/* Kartu (st.container dengan key card_*) */
[class*="st-key-card"]{background:var(--panel);border:1px solid var(--line)!important;border-radius:20px!important;padding:clamp(14px,1.8vw,22px)!important;box-shadow:0 10px 30px -24px rgba(60,35,15,.45)}
.ct{font-size:16px;font-weight:700;margin:0 0 2px;color:var(--fg)}
.hint,[data-testid="stMarkdownContainer"] p.hint{margin:0 0 8px;color:var(--muted);font-size:12.5px!important;line-height:1.5}
[data-testid="stMarkdownContainer"] p.ct{font-size:16px!important;font-weight:700}
[data-testid="stMarkdownContainer"] p.muted,.muted{font-size:12px!important}
/* Tabel */
.tw{overflow-x:auto}
table.dp{width:100%;border-collapse:collapse;font-size:13px;border:0}
table.dp th{text-align:left;font-weight:600;color:var(--muted);padding:8px;border:0;border-bottom:1px solid var(--line);white-space:nowrap;font-size:12px;background:transparent}
table.dp td{padding:9px 8px;border:0;border-bottom:1px solid var(--line);vertical-align:middle}
table.dp tr:last-child td{border-bottom:0}
table.dp .num{text-align:right;white-space:nowrap}
.rank{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;background:var(--paper);border:1px solid var(--line);font-weight:700}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:7px}
.barcell{min-width:110px;white-space:nowrap}
.track{height:9px;border-radius:99px;background:#F1E8DA;position:relative;margin-bottom:5px}
.track .fill{position:absolute;left:0;top:0;bottom:0;border-radius:99px;animation:grow 1.1s cubic-bezier(.2,.7,.2,1) both}
.track .ghost{position:absolute;top:-3px;bottom:-3px;width:2px;background:var(--fg);opacity:.5}
@keyframes grow{from{width:0}}
.status{display:inline-flex;align-items:center;gap:7px;font-weight:700;white-space:nowrap}
.status:before{content:"";width:9px;height:9px;border-radius:50%;background:currentColor;box-shadow:0 0 0 4px color-mix(in srgb,currentColor 20%,transparent)}
.st-Kritis{color:var(--bad)}.st-Waspada{color:var(--warn)}.st-Aman{color:var(--ok)}
.st-Kritis:before{animation:pulse 1.8s infinite}
@keyframes pulse{50%{box-shadow:0 0 0 7px color-mix(in srgb,currentColor 5%,transparent)}}
.tag{display:inline-block;border-radius:99px;padding:2px 9px;font-size:11.5px;font-weight:700;background:color-mix(in srgb,var(--c) 15%,transparent);color:var(--c);white-space:nowrap}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin:6px 0 14px}
.tiles>div{border-radius:12px;padding:12px;background:color-mix(in srgb,var(--c) 11%,transparent);border:1px solid color-mix(in srgb,var(--c) 40%,transparent)}
.tiles .t{font-size:12px;font-weight:700}.tiles .n{font-family:'Fraunces',Georgia,serif;font-size:30px;line-height:1.1}.tiles .s{font-size:11.5px;color:var(--muted)}
.mrow{display:grid;grid-template-columns:minmax(120px,200px) 1fr 70px;gap:10px;align-items:center;font-size:12.5px;margin:9px 0}
.mrow .tr{height:11px;border-radius:5px;background:#F1E8DA;position:relative}
.mrow .tr i{position:absolute;left:0;top:0;bottom:0;border-radius:5px;animation:grow 1.1s cubic-bezier(.2,.7,.2,1) both}
.mrow .tr em{position:absolute;left:50%;top:-4px;bottom:-4px;border-left:1px dashed var(--muted)}
.mrow b{text-align:right}
.segs{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));margin-bottom:14px}
.segcard{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:16px 16px 14px 20px;position:relative;overflow:hidden}
.segcard:before{content:"";position:absolute;left:0;top:0;bottom:0;width:6px;background:var(--c)}
.segcard h4{margin:0 0 2px!important;padding:0!important;font-size:15px!important}
.segcard .big{font-family:'Fraunces',Georgia,serif;font-size:32px;line-height:1;margin:10px 0 4px}
.segcard .big small{font-family:'Plus Jakarta Sans',sans-serif;font-size:12px;color:var(--muted)}
.share{display:grid;grid-template-columns:92px 1fr 40px;gap:6px;align-items:center;font-size:11.5px;color:var(--muted);margin-top:6px}
.share .tr{height:8px;border-radius:99px;background:#F1E8DA;overflow:hidden}
.share .tr i{display:block;height:100%;border-radius:99px;animation:grow 1.1s cubic-bezier(.2,.7,.2,1) both}
.share b{text-align:right;color:var(--fg)}
.stats{display:grid;grid-template-columns:1fr 1fr;gap:6px 10px;margin-top:12px;font-size:11.5px;color:var(--muted)}
.stats b{display:block;color:var(--fg);font-size:14px}
.risk{display:flex;height:9px;border-radius:99px;overflow:hidden;margin-top:12px}
.risklab{display:flex;justify-content:space-between;font-size:11px;color:var(--muted);margin-top:4px}
.act{margin-top:10px;padding-top:10px;border-top:1px dashed var(--line);font-size:12.5px}
.pri{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(min(100%,190px),1fr));margin-top:8px}
.pri>div{border-radius:12px;padding:12px 14px;border:1px solid var(--line);background:var(--paper)}
.pri .p1{border-color:var(--chili);background:#fdf0ec}
.pri .code{display:inline-block;color:#fff;font-weight:800;border-radius:6px;padding:1px 7px;margin-right:6px;font-size:12px}
.pri .n{font-family:'Fraunces',Georgia,serif;font-size:28px;line-height:1.15;margin-top:6px}
.pri p{margin:4px 0 0;font-size:12px;color:var(--muted)}.pri p b{color:var(--fg);white-space:nowrap}
.lamp{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:14px}
.lamp>div{flex:1 1 140px;border-radius:14px;padding:14px 16px;color:#fff}
.lamp .n{font-family:'Fraunces',Georgia,serif;font-size:38px;line-height:1}.lamp .l{font-size:12.5px;opacity:.92}
.rhythm{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));margin-top:14px;border:1px solid var(--line);border-radius:18px;overflow:hidden;background:var(--panel)}
.rhythm>div{padding:16px;border-right:1px solid var(--line)}.rhythm>div:last-child{border-right:0}
.rhythm .when{font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--saf);font-weight:800}
.rhythm h4{margin:4px 0 6px!important;padding:0!important;font-size:14px!important}.rhythm ul{margin:0;padding-left:17px;font-size:12.5px;color:var(--muted);line-height:1.6}
.decs{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr))}
.dec{background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:22px;display:flex;flex-direction:column;gap:11px;position:relative;overflow:hidden;transition:transform .3s,box-shadow .3s}
.dec:hover{transform:translateY(-4px);box-shadow:0 24px 40px -28px rgba(60,35,15,.45)}
.dec .no{position:absolute;right:16px;top:2px;font-family:'Fraunces',Georgia,serif;font-size:84px;line-height:1;color:var(--c);opacity:.17}
.dec .tags{display:flex;gap:6px;flex-wrap:wrap}
.dec .tags span{font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;border-radius:99px;padding:3px 10px;background:color-mix(in srgb,var(--c) 15%,transparent);color:var(--c)}
.dec h3{margin:0!important;padding:0 46px 0 0!important;font-family:'Fraunces',Georgia,serif!important;font-weight:400!important;font-size:23px!important;line-height:1.2!important}
.dec .ev{font-size:13px;background:var(--paper);border-radius:12px;padding:11px 13px;border-left:3px solid var(--c);line-height:1.55}
.dec ul{margin:0;padding-left:18px;font-size:13px;line-height:1.6}
.dec .kv{margin-top:auto;display:grid;grid-template-columns:auto 1fr;gap:4px 12px;font-size:12.5px;border-top:1px dashed var(--line);padding-top:11px}
.dec .kv span{color:var(--muted)}
/* Tabs */
.stTabs [role="tablist"]{gap:14px;flex-wrap:wrap}
.stTabs button[role="tab"] p{font-size:14px}
.stTabs button[role="tab"][aria-selected="true"] p{color:#D6452F!important;font-weight:800}
footer.dpf{margin:30px 0 4px;font-size:12px;color:var(--muted);text-align:center}
@media (max-width:640px){.kpis{grid-template-columns:1fr 1fr;gap:8px}.kpi{padding:12px;min-height:104px}.kpi .val{font-size:22px}
 .head{grid-template-columns:1fr}.head .no{grid-row:auto}.hero{border-radius:18px}.share{grid-template-columns:80px 1fr 36px}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
""")


# --------------------------------------------------------------------------------------
# Data & perhitungan (di-cache)
# --------------------------------------------------------------------------------------
@st.cache_data(show_spinner="Memuat data hasil Sub-Topik 1-4...")
def muat():
    return dp.muat_data(DATA_DIR)


@st.cache_data(show_spinner="Menghitung KPI, scorecard dan lampu monitoring...")
def hitung(ambang_json: str):
    return dp.hitung_semua(muat(), json.loads(ambang_json))


try:
    DATA = muat()
except FileNotFoundError as e:
    st.error(f"Data tidak ditemukan. {e}")
    st.stop()

# --------------------------------------------------------------------------------------
# Sidebar: ambang monitoring & unduhan
# --------------------------------------------------------------------------------------
if "ambang" not in st.session_state:
    st.session_state.ambang = dp.ambang_baru()

with st.sidebar:
    tampilkan_html("""<div style="font-family:'Fraunces',Georgia,serif;font-size:26px;line-height:1.1;margin:4px 0 2px">Dapur Prima</div>
    <div style="font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:#E9A23B;font-weight:700;margin-bottom:14px">Executive Command Center</div>""")
    with st.expander("🚦 Atur ambang monitoring", expanded=False):
        st.caption("Ubah batas Aman/Kritis; seluruh lampu, status outlet dan vonis promo ikut berubah. Nilai persen ditulis dalam %.")
        baru = dp.ambang_baru()
        for kunci, a in dp.AMBANG_DEFAULT.items():
            pct_ = a["format"] == "pct"
            skala = 100 if pct_ else 1
            langkah = 1.0 if pct_ else (0.01 if a["format"] == "dec" else 1.0)
            st.markdown(f"**{a['label']}** <span style='opacity:.6;font-size:11px'>({'makin tinggi makin baik' if a['arah'] == 'naik' else 'makin rendah makin baik'})</span>", unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            aman = c1.number_input("Aman", value=float(a["aman"] * skala), step=langkah, key=f"aman_{kunci}", format="%.2f" if a["format"] == "dec" else "%.0f")
            kritis = c2.number_input("Kritis", value=float(a["kritis"] * skala), step=langkah, key=f"kritis_{kunci}", format="%.2f" if a["format"] == "dec" else "%.0f")
            baru[kunci]["aman"], baru[kunci]["kritis"] = aman / skala, kritis / skala
        st.session_state.ambang = baru
        if st.button("Kembalikan ambang awal", width="stretch"):
            for k in list(st.session_state.keys()):
                if k.startswith(("aman_", "kritis_")):
                    del st.session_state[k]
            st.session_state.ambang = dp.ambang_baru()
            st.rerun()

R = hitung(json.dumps(st.session_state.ambang, sort_keys=True))
kpi = lambda l, m, t=dp.TAHUN_INI: dp.nilai_kpi(R, l, m, t)
PERIODE_AWAL, PERIODE_AKHIR = R["periode"]

with st.sidebar:
    st.markdown("##### ⬇️ Unduh hasil")
    st.download_button("Laporan eksekutif (Excel)", dp.excel_laporan(R), "Laporan_Eksekutif_DA4.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", width="stretch")
    st.download_button("Lampu monitoring (CSV)",
                       R["monitoring"].drop(columns=["kunci"]).assign(tanggal_data=PERIODE_AKHIR.date()).to_csv(index=False).encode("utf-8-sig"),
                       "monitoring_mingguan.csv", "text/csv", width="stretch")
    st.download_button(f"Daftar kerja CRM: {len(R['P1'])} pelanggan P1 (CSV)",
                       R["top_p1"].to_csv(index=False).encode("utf-8-sig"), "daftar_pelanggan_P1.csv", "text/csv", width="stretch")
    cek = DATA["cek"]
    st.markdown("##### ✅ Rekonsiliasi data")
    st.caption(f"{'✔' if cek['order_cocok'] else '✘'} jumlah order cocok dengan data item  \n"
               f"{'✔' if cek['omzet_cocok'] else '✘'} total omzet cocok dengan data item  \n"
               f"{'✔' if cek['pelanggan_unik'] else '✘'} customer_id unik")
    st.caption(f"Data: {dp.angka(len(DATA['fact']))} baris item · {dp.angka(DATA['order']['order_id'].nunique())} order · "
               f"{dp.tgl(PERIODE_AWAL)} s/d {dp.tgl(PERIODE_AKHIR)}")

# --------------------------------------------------------------------------------------
# HERO
# --------------------------------------------------------------------------------------
cls = lambda v: "up" if v > 0 else "down"
o_yoy, y_yoy, s_yoy = kpi("Semua", "omzet", "yoy"), kpi("Yogyakarta", "omzet", "yoy"), kpi("Surabaya", "omzet", "yoy")
penutup = (": pertumbuhan datang dari belanja yang lebih besar, bukan dari tamu yang lebih banyak."
           if kpi("Semua", "jumlah_order", "yoy") < 0 < kpi("Semua", "aov", "yoy") else ".")
tampilkan_html(f"""
<div class="hero">
  <div class="eyebrow"><span class="hot">Sub-Topik 5 · DA 4</span><span>Executive Dashboard &amp; Strategic Decision</span><span>PT Rasa Prima Nusantara</span></div>
  <h1>Dapur Prima <em>Command Center</em></h1>
  <p class="sub">Monitoring {len(R['scorecard_outlet'])} outlet di Surabaya &amp; Yogyakarta, {dp.tgl(PERIODE_AWAL)} sampai {dp.tgl(PERIODE_AKHIR)}.
  Dirangkum dari DA 1 (cleaning), DA 2 (menu &amp; promo), DA 3 (RFM) dan ADS (segmentasi &amp; churn).</p>
  <p class="lede">Omzet {dp.TAHUN_INI} {'naik' if o_yoy > 0 else 'turun'} <b class="{cls(o_yoy)}">{dp.pct(o_yoy, tanda=True)}</b> menjadi
  <b>{dp.rp(kpi('Semua', 'omzet'))}</b>. Yogyakarta <b class="{cls(y_yoy)}">{dp.pct(y_yoy, tanda=True)}</b>, sedangkan Surabaya
  <b class="{cls(s_yoy)}">{dp.pct(s_yoy, tanda=True)}</b>. Jumlah order <b>{dp.pct(kpi('Semua', 'jumlah_order', 'yoy'), tanda=True)}</b>
  dan nilai per order <b>{dp.pct(kpi('Semua', 'aov', 'yoy'), tanda=True)}</b>{penutup}</p>
</div>
""")

c1, c2 = st.columns([1.3, 1])
with c1:
    LINGKUP = st.segmented_control("Lingkup kota", ["Semua", "Surabaya", "Yogyakarta"], default="Semua",
                                   format_func=lambda s: "Semua kota" if s == "Semua" else s, key="lingkup",
                                   label_visibility="collapsed") or "Semua"
with c2:
    st.markdown(f"<div style='text-align:right;color:#7d6f64;font-size:12.5px;padding-top:10px'>Kartu: {dp.TAHUN_INI} dibanding "
                f"{dp.TAHUN_LALU} · Lingkup: <b>{'Semua kota' if LINGKUP == 'Semua' else LINGKUP}</b></div>", unsafe_allow_html=True)


def chip(v):
    return f'<span class="pill {"good" if v >= 0 else "bad"}">{dp.pct(v, tanda=True)}</span>'


L = LINGKUP
kartu = [
    ("Omzet 2025", dp.rp(kpi(L, "omzet")), chip(kpi(L, "omzet", "yoy")) + " vs 2024"),
    ("Jumlah order 2025", dp.angka(kpi(L, "jumlah_order")), chip(kpi(L, "jumlah_order", "yoy")) + " vs 2024"),
    ("Nilai per order (AOV)", dp.rp(kpi(L, "aov")), chip(kpi(L, "aov", "yoy")) + " vs 2024"),
    ("Belanja per tamu", dp.rp(kpi(L, "belanja_per_tamu")), chip(kpi(L, "belanja_per_tamu", "yoy")) + " vs 2024"),
    ("Order memakai promo", dp.pct(kpi(L, "rasio_promo")), f"batas sehat {dp.pct(R['ambang']['rasio_promo']['aman'], 0)}"),
]
isi = "".join(f'<div class="kpi"><span class="lbl">{a}</span><span class="val">{b}</span><span class="foot">{c}</span></div>' for a, b, c in kartu)
isi += (f'<div class="kpi alert"><span class="lbl">Potensi omzet hilang / tahun</span><span class="val">{dp.rp(R["total_potensi_hilang"])}</span>'
        f'<span class="foot">{len(R["P1"])} pelanggan P1 · semua kota</span></div>')
tampilkan_html(f'<div class="kpis">{isi}</div>')
st.write("")


def kepala(no, judul, ket):
    tampilkan_html(f'<div class="head"><span class="no">{no}</span><h2>{judul}</h2><p>{ket}</p></div>')


nama_lingkup = "Semua kota" if L == "Semua" else L
tabs = st.tabs(["📊 Kinerja", "⏰ Waktu & channel", "🍽️ Menu", "🏷️ Promo", "👥 Pelanggan & churn", "🚦 Monitoring", "🧭 Keputusan"])

# --------------------------------------------------------------------------------------
# 01 KINERJA
# --------------------------------------------------------------------------------------
with tabs[0]:
    kepala("01", "Denyut bisnis: siapa yang menarik, siapa yang menahan",
           f"Tren omzet bulanan dan liga outlet {dp.TAHUN_INI}. Lingkup: <b>{nama_lingkup}</b>.")
    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(key="card_tren"):
            tampilkan_html('<p class="ct">Omzet bulanan per kota</p><p class="hint">Arahkan kursor ke titik untuk melihat omzet &amp; jumlah order per bulan.</p>')
            grafik(dp.fig_tren(R, L))
    with b:
        with st.container(key="card_outlet"):
            sc = R["scorecard_outlet"]
            maks = sc[["omzet_2024", "omzet_2025"]].max().max()
            tampil = sc if L == "Semua" else sc[sc["kota"] == L]
            baris = ""
            for _, r in tampil.iterrows():
                w25, w24 = r["omzet_2025"] / maks * 100, r["omzet_2024"] / maks * 100
                baris += (f'<tr><td><span class="rank">{r["peringkat"]}</span></td>'
                          f'<td style="white-space:nowrap"><span class="dot" style="background:{dp.WARNA[r["kota"]]}"></span><b>{esc(r["outlet"])}</b><div class="muted">{esc(r["kota"])}</div></td>'
                          f'<td class="barcell"><div class="track"><div class="fill" style="width:{w25:.1f}%;background:{dp.WARNA[r["kota"]]}"></div>'
                          f'<div class="ghost" style="left:{w24:.1f}%"></div></div>{dp.rp(r["omzet_2025"])}</td>'
                          f'<td class="num {"good" if r["omzet_yoy"] >= 0 else "bad"}"><b>{dp.pct(r["omzet_yoy"], tanda=True)}</b></td>'
                          f'<td class="num {"good" if r["q4_yoy"] >= 0 else "bad"}">{dp.pct(r["q4_yoy"], tanda=True)}</td>'
                          f'<td class="num">{dp.rp(r["aov_2025"])}</td><td><span class="status st-{r["status"]}">{r["status"]}</span></td></tr>')
            tampilkan_html(f"""<p class="ct">Liga outlet {dp.TAHUN_INI}</p>
            <p class="hint">Batang = omzet {dp.TAHUN_INI}, garis tipis = posisi {dp.TAHUN_LALU}. Status otomatis dari ambang YoY &amp; Q4.</p>
            <div class="tw"><table class="dp"><thead><tr><th>#</th><th>Outlet</th><th>Omzet {dp.TAHUN_INI}</th><th class="num">YoY</th>
            <th class="num">Q4 YoY</th><th class="num">AOV</th><th>Status</th></tr></thead><tbody>{baris}</tbody></table></div>""")

# --------------------------------------------------------------------------------------
# 02 WAKTU & CHANNEL
# --------------------------------------------------------------------------------------
with tabs[1]:
    kepala("02", "Kapan tamu datang, lewat apa, dan siapa yang membayar",
           f"Jam sibuk menentukan kapan promo <i>tidak</i> perlu diberikan. Lingkup: <b>{nama_lingkup}</b>.")
    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(key="card_heat"):
            h = R["heat"][L]
            hari_puncak, jam_puncak = divmod(int(h.values.argmax()), h.shape[1])
            tampilkan_html(f'<p class="ct">Peta panas order: hari × jam</p><p class="hint">Jumlah order {dp.TAHUN_LALU}-{dp.TAHUN_INI} per slot. '
                           f'Slot terpadat: <b>{dp.HARI_ID[hari_puncak]}, pukul {R["jam_buka"][jam_puncak]:02d}.00</b> ({int(h.values.max())} order).</p>')
            grafik(dp.fig_heat(R, L))
    with b:
        with st.container(key="card_mix"):
            tampilkan_html('<p class="ct">Porsi order vs porsi omzet</p><p class="hint">Lingkaran putih = porsi order, lingkaran berwarna = porsi omzet. '
                           'Hijau: menyumbang omzet lebih besar dari jumlah ordernya.</p>')
            grafik(dp.fig_mix(R, L))

# --------------------------------------------------------------------------------------
# 03 MENU
# --------------------------------------------------------------------------------------
with tabs[2]:
    menu = DATA["menu"]
    kepala("03", "Menu engineering: popularitas × nilai per porsi",
           f"Garis putus = batas popularitas {dp.angka(R['batas_pop'], 2)}% dan batas nilai {dp.rp(R['batas_nilai'])} per porsi (DA 2). Ukuran gelembung = omzet.")
    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(key="card_menu"):
            tampilkan_html(f'<p class="ct">Matriks {len(menu)} menu</p><p class="hint">Arahkan kursor ke gelembung untuk detail tiap menu.</p>')
            grafik(dp.fig_menu(R, menu))
    with b:
        with st.container(key="card_kelas"):
            km = R["kelas_menu"]
            ubin = "".join(f'<div style="--c:{dp.WARNA_KELAS[k]}"><div class="t">{k}</div><div class="n">{int(km.loc[k, "jumlah_menu"])}</div>'
                           f'<div class="s">menu · {dp.pct(km.loc[k, "porsi_omzet"])} omzet</div></div>' for k in dp.URUTAN_KELAS)
            terlaris, teromzet = menu.loc[menu["total_quantity"].idxmax()], menu.loc[menu["total_revenue"].idxmax()]
            maks_rev = menu["total_revenue"].max()
            top = "".join(f'<div class="mrow"><span>{esc(r["menu_name"])}</span><div class="tr"><i style="width:{r["total_revenue"]/maks_rev*100:.1f}%;'
                          f'background:{dp.WARNA_KELAS[r["kategori_menu"]]}"></i></div><b>{dp.rp(r["total_revenue"])}</b></div>'
                          for _, r in menu.nlargest(6, "total_revenue").iterrows())
            tampilkan_html(f"""<p class="ct">Komposisi kelas menu</p><p class="hint">Jumlah menu &amp; porsi omzet per kelas.</p><div class="tiles">{ubin}</div>
            <p class="hint">Menu terlaris berdasarkan porsi adalah <b>{esc(terlaris['menu_name'])}</b> ({dp.angka(terlaris['total_quantity'])} porsi), tetapi nilainya
            hanya <b>{dp.rp(terlaris['rata_revenue_per_porsi'])}</b> per porsi. Penyumbang omzet terbesar adalah <b>{esc(teromzet['menu_name'])}</b>
            ({dp.rp(teromzet['total_revenue'])}). Minuman paling efektif sebagai <i>attach item</i> pendamping makanan utama.</p>
            <p class="ct" style="margin-top:16px">6 menu penyumbang omzet terbesar</p><p class="hint">Warna = kelas menu.</p>{top}""")

# --------------------------------------------------------------------------------------
# 04 PROMO
# --------------------------------------------------------------------------------------
with tabs[3]:
    dasar = R["promo_dasar"]
    kepala("04", "Efektivitas promo: mana yang menumbuhkan, mana yang membocorkan",
           f"Pembanding: order tanpa promo (AOV {dp.rp(dasar['rata_rata_nilai_pesanan'])}, belanja per tamu {dp.rp(dasar['rata_rata_belanja_per_tamu'])}).")
    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(key="card_promo"):
            tampilkan_html('<p class="ct">Selisih terhadap order tanpa promo</p><p class="hint">Batang ke kiri = lebih rendah dari order tanpa promo.</p>')
            grafik(dp.fig_promo(R))
    with b:
        with st.container(key="card_rapor"):
            baris = "".join(
                f'<tr><td><b>{esc(r["promo"])}</b></td><td class="num">{dp.angka(r["jumlah_order"])}</td><td class="num">{dp.pct(r["porsi_order"])}</td>'
                f'<td class="num">{dp.rp(r["aov"])}</td><td class="num">{dp.pct(r["porsi_di_jam_sibuk"], 0)}</td>'
                f'<td><span class="tag" style="--c:{dp.WARNA_VONIS[r["vonis"]]}">{esc(r["vonis"])}</span></td></tr>'
                for _, r in R["rapor_promo"].iterrows())
            tampilkan_html(f"""<p class="ct">Rapor &amp; vonis kode promo</p>
            <p class="hint">Jam sibuk = {", ".join(f"{j:02d}" for j in dp.JAM_SIBUK)}. Vonis otomatis dari ambang monitoring (bisa diubah di sidebar).</p>
            <div class="tw"><table class="dp"><thead><tr><th>Kode</th><th class="num">Order</th><th class="num">Porsi</th><th class="num">AOV</th>
            <th class="num">Di jam sibuk</th><th>Vonis</th></tr></thead><tbody>{baris}</tbody></table></div>""")

# --------------------------------------------------------------------------------------
# 05 PELANGGAN
# --------------------------------------------------------------------------------------
PROFIL = {
    "VIP Aktif (Family & Group)": ("Family & Group yang rutin kembali", "Program member & apresiasi, jaga layanan rombongan."),
    "Reguler Hemat (Individual Aktif)": ("Individual aktif, AOV kecil, sering delivery", "Upsell paket makan + minuman, bukan diskon tambahan."),
    "Big Spender Tertidur": ("AOV setara VIP, berhenti setelah 2-3 kunjungan", "Kontak personal & reservasi rombongan prioritas."),
    "Pelanggan Pasif Bernilai Rendah": ("Pemburu promo yang jarang kembali", "Reaktivasi otomatis berbiaya rendah."),
}
with tabs[4]:
    kepala("05", "Pelanggan &amp; risiko churn: siapa yang harus diselamatkan",
           "Empat klaster K-Means dan skor churn 6 bulan ke depan dari ADS (ringkasan klaster untuk semua kota).")
    kartu = ""
    for k in dp.URUTAN_KLASTER:
        s = R["ringkas_segmen"].loc[k]
        n = s["jumlah_pelanggan"]
        kartu += f"""<div class="segcard" style="--c:{dp.WARNA_KLASTER[k]}">
        <h4>{esc(k.split(' (')[0])}</h4><p class="muted">{esc(PROFIL[k][0])}</p>
        <div class="big">{int(n)} <small>pelanggan</small></div>
        <div class="share"><span>Porsi pelanggan</span><div class="tr"><i style="width:{s['porsi_pelanggan']*100:.1f}%;background:#b9ada2"></i></div><b>{dp.pct(s['porsi_pelanggan'], 0)}</b></div>
        <div class="share"><span>Porsi CLV</span><div class="tr"><i style="width:{s['porsi_clv']*100:.1f}%;background:var(--c)"></i></div><b>{dp.pct(s['porsi_clv'], 0)}</b></div>
        <div class="stats"><div>AOV<b>{dp.rp(s['aov'])}</b></div><div>Kunjungan<b>{dp.angka(s['frekuensi'], 1)}x</b></div>
        <div>Terakhir datang<b>{dp.angka(s['recency'])} hari</b></div><div>Rasio promo<b>{dp.pct(s['rasio_promo'], 0)}</b></div></div>
        <div class="risk"><i style="width:{s['risiko_tinggi']/n*100:.1f}%;background:#D6452F"></i><i style="width:{s['risiko_sedang']/n*100:.1f}%;background:#E9A23B"></i><i style="width:{s['risiko_rendah']/n*100:.1f}%;background:#2F8F7A"></i></div>
        <div class="risklab"><span>Risiko tinggi {int(s['risiko_tinggi'])}</span><span>sedang {int(s['risiko_sedang'])}</span><span>rendah {int(s['risiko_rendah'])}</span></div>
        <div class="act"><b>Aksi:</b> {esc(PROFIL[k][1])}</div></div>"""
    tampilkan_html(f'<div class="segs">{kartu}</div>')

    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(key="card_matriks"):
            tampilkan_html(f'<p class="ct">Matriks prioritas retensi</p><p class="hint">Tiap titik = 1 pelanggan ({nama_lingkup}). Garis: churn 50% dan AOV '
                           f'persentil 75 ({dp.rp(R["batas_aov_tinggi"])}). Titik bergaris tebal = P1.</p>')
            grafik(dp.fig_matriks(R, DATA["pelanggan"], L))
            nama_p = {"P1": ("Selamatkan segera", "#D6452F"), "P2": ("Pertahankan", "#2F8F7A"),
                      "P3": ("Reaktivasi hemat", "#E9A23B"), "P4": ("Pantau rutin", "#9A8F86")}
            kp = ""
            for nama, r in R["ringkas_prioritas"].iterrows():
                kode = nama[:2]
                kp += (f'<div class="{"p1" if kode == "P1" else ""}"><span class="code" style="background:{nama_p[kode][1]}">{kode}</span>'
                       f'<b>{nama_p[kode][0]}</b><div class="n">{int(r["jumlah_pelanggan"])}</div>'
                       f'<p>churn rata-rata <b>{dp.pct(r["rata_prob_churn"], 0)}</b> · potensi hilang <b>{dp.rp(r["potensi_hilang"])}</b>'
                       + (f' · <b>{dp.pct(r["tak_pernah_promo"], 0)}</b> tak pernah pakai promo' if kode == "P1" else "") + "</p></div>")
            tampilkan_html(f'<div class="pri">{kp}</div>')
    with b:
        with st.container(key="card_p1"):
            p1 = R["top_p1"] if L == "Semua" else R["top_p1"][R["top_p1"]["kota"] == L]
            tampilkan_html(f"""<p class="ct">Daftar kerja CRM: pelanggan P1 ({nama_lingkup})</p>
            <p class="hint">Urut berdasarkan potensi omzet hilang setahun. ID pelanggan adalah hasil simulasi DA 3. Daftar lengkap bisa diunduh di sidebar.</p>""")
            jml = (st.slider("Jumlah pelanggan P1 yang ditampilkan", 5, len(p1), min(10, len(p1)), key="n_p1")
                   if len(p1) > 5 else len(p1))
            baris = "".join(
                f'<tr><td><b>{esc(r["customer_id"])}</b></td><td>{esc(r["kota"])}</td><td>{esc(r["customer_type"])}</td>'
                f'<td class="num">{int(r["recency"])}</td><td class="num">{dp.rp(r["avg_order_value"])}</td>'
                f'<td class="num bad">{dp.pct(r["prob_churn"], 0)}</td><td class="num"><b>{dp.rp(r["potensi_omzet_hilang"])}</b></td></tr>'
                for _, r in p1.head(jml).iterrows())
            model = DATA["model"]
            bar = "".join(
                f'<div class="mrow"><span>{esc(r["model"])}</span><div class="tr"><i style="width:{r["roc_auc"]*100:.1f}%;'
                f'background:{"#9A8F86" if r["model"].startswith("Baseline") else ("#2F8F7A" if r["model"] == "Logistic Regression" else "#34558B")}"></i>'
                f'<em></em></div><b>{dp.angka(r["roc_auc"], 3)}</b></div>' for _, r in model.iterrows())
            tampilkan_html(f"""<div class="tw"><table class="dp"><thead><tr><th>ID</th><th>Kota</th><th>Tipe</th><th class="num">Hari absen</th><th class="num">AOV</th>
            <th class="num">Churn</th><th class="num">Potensi hilang</th></tr></thead><tbody>{baris}</tbody></table></div>
            <p class="ct" style="margin-top:20px">Seberapa bisa dipercaya model churn?</p><p class="hint">ROC-AUC pada data uji. Garis putus = tebakan acak (0,5).</p>{bar}""")

# --------------------------------------------------------------------------------------
# 06 MONITORING
# --------------------------------------------------------------------------------------
with tabs[5]:
    mon = R["monitoring"]
    hit = mon["status"].value_counts().reindex(["Kritis", "Waspada", "Aman"], fill_value=0)
    kepala("06", "Sistem monitoring: lampu peringatan dini",
           "Setiap sinyal punya ambang, pemilik, dan ritme review. Ambang bisa diubah di sidebar (usulan tim DA 4 untuk disepakati direksi).")
    with st.container(key="card_monitor"):
        filter_area = st.multiselect("Filter area", sorted(mon["area"].unique()), placeholder="Semua area", key="area_mon")
        tampil = mon if not filter_area else mon[mon["area"].isin(filter_area)]
        baris = "".join(
            f'<tr><td><span class="status st-{r["status"]}">{r["status"]}</span></td><td><b>{esc(r["sinyal"])}</b><div class="muted">{esc(r["area"])}</div></td>'
            f'<td class="num"><b class="{ {"Aman": "good", "Kritis": "bad"}.get(r["status"], "warn") }">{esc(r["nilai_tampil"])}</b></td>'
            f'<td class="muted">{esc(r["ambang"])}</td><td>{esc(r["pemilik"])}</td><td>{esc(r["ritme"])}</td></tr>'
            for _, r in tampil.iterrows())
        tampilkan_html(f"""<div class="lamp"><div style="background:var(--bad)"><div class="n">{hit['Kritis']}</div><div class="l">Kritis: tindak minggu ini</div></div>
        <div style="background:var(--warn)"><div class="n">{hit['Waspada']}</div><div class="l">Waspada: pantau &amp; siapkan rencana</div></div>
        <div style="background:var(--ok)"><div class="n">{hit['Aman']}</div><div class="l">Aman</div></div></div>
        <div class="tw"><table class="dp"><thead><tr><th>Status</th><th>Sinyal</th><th class="num">Nilai saat ini</th><th>Ambang</th><th>Pemilik</th><th>Ritme</th></tr></thead>
        <tbody>{baris}</tbody></table></div>""")
    tampilkan_html("""<div class="rhythm">
    <div><span class="when">Harian</span><h4>Operasional &amp; manajer outlet</h4><ul><li>Jumlah order vs hari yang sama minggu lalu</li><li>Kepadatan jam sibuk &amp; waktu tunggu</li></ul></div>
    <div><span class="when">Mingguan</span><h4>Area manager &amp; CRM</h4><ul><li>Omzet &amp; lampu status per outlet</li><li>Pemakaian kode promo per jam</li><li>Progres kontak pelanggan P1</li></ul></div>
    <div><span class="when">Bulanan</span><h4>Direksi</h4><ul><li>Omzet grup, AOV, belanja per tamu</li><li>Evaluasi biaya vs dampak promo</li></ul></div>
    <div><span class="when">Kuartalan</span><h4>Data team &amp; Head Chef</h4><ul><li>Retrain model churn &amp; cek ROC-AUC</li><li>Review menu engineering</li></ul></div>
    </div>""")

# --------------------------------------------------------------------------------------
# 07 KEPUTUSAN
# --------------------------------------------------------------------------------------
with tabs[6]:
    rek = R["rekomendasi"]
    kepala("07", "Keputusan strategis yang direkomendasikan",
           f"{len(rek)} keputusan, masing-masing dengan bukti (dihitung langsung dari data), aksi, target, dan pemilik.")
    kartu = ""
    for _, r in rek.iterrows():
        aksi = "".join(f"<li>{esc(x)}</li>" for x in r["aksi"])
        kartu += f"""<article class="dec" style="--c:{r['warna']}"><span class="no">{r['no']}</span>
        <div class="tags"><span>Prioritas {esc(r['prioritas'])}</span><span>{esc(r['waktu'])}</span></div>
        <h3>{esc(r['keputusan'])}</h3><div class="ev">{esc(r['bukti'])}</div><ul>{aksi}</ul>
        <div class="kv"><span>Target</span><b>{esc(r['target'])}</b><span>Pemilik</span><b>{esc(r['pemilik'])}</b></div></article>"""
    tampilkan_html(f'<div class="decs">{kartu}</div>')
    with st.expander("Definisi, metode & keterbatasan"):
        st.markdown(f"""
- **Data:** {dp.angka(len(DATA['fact']))} baris item bersih ({dp.angka(DATA['order']['order_id'].nunique())} order) hasil cleaning DA 1.
- **AOV** = omzet ÷ jumlah order. **Belanja per tamu** = omzet ÷ jumlah tamu (party size).
- **Menu engineering:** batas popularitas = 70% × (1 ÷ jumlah menu); batas nilai = total omzet ÷ total porsi.
- **Potensi omzet hilang** = peluang churn × estimasi CLV tahunan (omzet historis ÷ 2); berbasis omzet, belum laba.
- **Keterbatasan:** `customer_id` adalah simulasi (seed 42) dari DA 3, sehingga segmen & skor churn menggambarkan pola simulasi. Ambang lampu monitoring dan target keputusan adalah usulan tim DA 4.
""")

tampilkan_html(f'<footer class="dpf">Dapur Prima Executive Dashboard · Sub-Topik 5 (DA 4) · data s/d {dp.tgl(PERIODE_AKHIR)}</footer>')
