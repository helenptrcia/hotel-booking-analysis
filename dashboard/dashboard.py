import os

import pandas as pd
import plotly.express as px
import streamlit as st

# Folder tempat file ini berada, jadi CSV dibaca dari folder yang sama
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HOTEL_COLORS = {"City Hotel": "#257de0", "Resort Hotel": "#00b894"}
BAR_COLOR = "#f47230"
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
LEAD_ORDER = ["0-7 hari", "8-30 hari", "31-90 hari", "91-180 hari", "181-365 hari", ">365 hari"]

st.set_page_config(page_title="Hotel Booking Analysis Dashboard", page_icon="🏨", layout="wide")


# cache_data supaya CSV tidak dibaca ulang setiap filter diganti
@st.cache_data
def load_data():
    df = pd.read_csv(os.path.join(BASE_DIR, "main_data.csv"), parse_dates=["arrival_date"])
    df["arrival_month"] = pd.Categorical(df["arrival_month"], categories=MONTHS, ordered=True)
    df["lead_time_group"] = pd.Categorical(df["lead_time_group"], categories=LEAD_ORDER, ordered=True)
    return df


@st.cache_data
def load_importance():
    return pd.read_csv(os.path.join(BASE_DIR, "feature_importance.csv"), index_col=0)


# Tampilan grafik yang seragam
def style(fig, height=380):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10),
                      plot_bgcolor="rgba(0,0,0,0)", legend_title_text=None)
    fig.update_xaxes(showgrid=False)
    return fig


df_all = load_data()

# SIDEBAR FILTER
with st.sidebar:
    st.header("🔎 Filter")
    hotels = st.multiselect("Tipe hotel", sorted(df_all["hotel"].unique()), default=sorted(df_all["hotel"].unique()))
    min_d, max_d = df_all["arrival_date"].min().date(), df_all["arrival_date"].max().date()
    date_range = st.date_input("Rentang tanggal kedatangan", value=(min_d, max_d), min_value=min_d, max_value=max_d)
    st.caption("Dataset: Hotel Booking Demand (Jul 2015 - Agu 2017)")

# Saat user baru memilih 1 tanggal, pakai rentang penuh dulu
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    start, end = pd.to_datetime(min_d), pd.to_datetime(max_d)

df = df_all[df_all["hotel"].isin(hotels) & df_all["arrival_date"].between(start, end)]
if df.empty:
    st.warning("Tidak ada data untuk filter yang dipilih.")
    st.stop()
stayed = df[df["is_canceled"] == 0]

# HEADER & KPI
st.title("🏨 Hotel Booking Demand Dashboard")
st.caption("From Data to Insight: ringkasan EDA dan analisis pembatalan pemesanan hotel")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Pemesanan", f"{len(df):,}")
c2.metric("Tingkat Pembatalan", f"{df['is_canceled'].mean():.1%}")
c3.metric("Rata-rata ADR", f"€{stayed['adr'].mean():,.1f}")
c4.metric("Pendapatan (tidak batal)", f"€{stayed['revenue'].sum() / 1e6:,.1f} jt")

st.markdown("---")

# PERTANYAAN 1
st.header("❌ Pertanyaan 1: Faktor apa yang berkaitan dengan pembatalan?")
col1, col2 = st.columns(2)
with col1:
    st.subheader("Tingkat pembatalan per kelompok lead time")
    t = df.groupby("lead_time_group", observed=True)["is_canceled"].mean().reset_index()
    t["persen"] = t["is_canceled"] * 100
    fig = px.bar(t, x="lead_time_group", y="persen", text=t["persen"].map("{:.0f}%".format),
                 labels={"lead_time_group": "Lead time", "persen": "Tingkat batal (%)"})
    fig.update_traces(marker_color=BAR_COLOR, textposition="outside", cliponaxis=False)
    st.plotly_chart(style(fig), width="stretch")
with col2:
    factor = st.selectbox("Bandingkan berdasarkan", ["deposit_type", "market_segment", "customer_type", "hotel", "is_repeated_guest"],
                          format_func=lambda x: {"deposit_type": "Tipe deposit", "market_segment": "Segmen pasar",
                                                 "customer_type": "Tipe pelanggan", "hotel": "Tipe hotel",
                                                 "is_repeated_guest": "Tamu berulang (1 = ya)"}[x])
    t = df.groupby(factor)["is_canceled"].agg(["mean", "size"]).reset_index().sort_values("mean")
    t[factor] = t[factor].astype(str)
    t["persen"] = t["mean"] * 100
    fig = px.bar(t, x="persen", y=factor, orientation="h", text=t["persen"].map("{:.0f}%".format),
                 hover_data={"size": ":,"}, labels={"persen": "Tingkat batal (%)", factor: "", "size": "Jumlah booking"})
    fig.update_traces(marker_color=BAR_COLOR, textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, t["persen"].max() * 1.2])
    st.plotly_chart(style(fig, 340), width="stretch")

with st.expander("🔍 Lihat penjelasan"):
    st.write("""
- Semakin jauh jarak pemesanan dengan tanggal kedatangan (**lead time**), semakin besar peluang batal. Tingkat batal naik dari ±10% untuk 0-7 hari sampai ±68% untuk lebih dari setahun.
- **Deposit Non Refund ±99% batal**. Pemesanan ini didominasi segmen *Groups* dan Offline TA/TO asal Portugal, sehingga kemungkinan berupa pemesanan blok kamar oleh agen.
- Segmen **Groups** paling sering membatalkan (±61%), sedangkan Direct (±15%) dan Corporate (±19%) termasuk yang paling rendah.
- **City Hotel** (±42%) lebih sering dibatalkan daripada **Resort Hotel** (±28%). Tamu berulang jauh lebih jarang membatalkan (±15% dibanding ±38%).
""")

st.markdown("---")

# PERTANYAAN 2
st.header("📅 Pertanyaan 2: Bagaimana pola musiman tamu dan harga?")
monthly = (stayed.groupby(["hotel", "arrival_month"], observed=True)
           .agg(jumlah_tamu=("total_guests", "sum"), rata_adr=("adr", "mean")).reset_index())
n_years = stayed.groupby("arrival_month", observed=True)["arrival_date_year"].nunique()
monthly["tamu_per_tahun"] = monthly["jumlah_tamu"] / monthly["arrival_month"].map(n_years).astype(float)
monthly["bulan"] = monthly["arrival_month"].astype(str).str[:3]

col3, col4 = st.columns(2)
with col3:
    st.subheader("Rata-rata jumlah tamu per bulan")
    fig = px.line(monthly, x="bulan", y="tamu_per_tahun", color="hotel", markers=True,
                  color_discrete_map=HOTEL_COLORS, labels={"bulan": "", "tamu_per_tahun": "Tamu / tahun"})
    st.plotly_chart(style(fig).update_layout(hovermode="x unified"), width="stretch")
with col4:
    st.subheader("Rata-rata harga per malam (ADR, €)")
    fig = px.line(monthly, x="bulan", y="rata_adr", color="hotel", markers=True,
                  color_discrete_map=HOTEL_COLORS, labels={"bulan": "", "rata_adr": "ADR (€)"})
    st.plotly_chart(style(fig).update_layout(hovermode="x unified"), width="stretch")

st.subheader("Median lead time per bulan kedatangan (hari)")
lead = stayed.groupby(["hotel", "arrival_month"], observed=True)["lead_time"].median().reset_index()
lead["bulan"] = lead["arrival_month"].astype(str).str[:3]
fig = px.line(lead, x="bulan", y="lead_time", color="hotel", markers=True,
              color_discrete_map=HOTEL_COLORS, labels={"bulan": "", "lead_time": "Hari sebelum kedatangan"})
st.plotly_chart(style(fig, 340).update_layout(hovermode="x unified"), width="stretch")

with st.expander("🔍 Lihat penjelasan"):
    st.write("""
- **City Hotel** ramai dari Maret sampai Oktober dengan puncak di Mei. Harganya relatif stabil, sekitar €82 sampai €121.
- Jumlah tamu **Resort Hotel** relatif stabil, tetapi harganya sangat musiman. ADR Agustus (±€181) hampir 4 kali lipat Januari (±€49).
- **November sampai Februari** adalah musim sepi bagi kedua hotel.
- Tamu musim ramai memesan jauh lebih awal. Median lead time City Hotel untuk kedatangan Juli sekitar 122 hari, sedangkan Januari hanya 15 hari. Di Resort Hotel, lead time terpanjang ada pada Juni dan September (124 sampai 136 hari), sedangkan kedatangan Januari hanya dipesan sekitar 4 hari sebelumnya.
""")

st.markdown("---")

# PERTANYAAN 3
st.header("💰 Pertanyaan 3: Segmen dan negara dengan pendapatan terbesar")
col5, col6 = st.columns(2)
with col5:
    st.subheader("Pendapatan per segmen pasar (juta €)")
    t = stayed.groupby("market_segment")["revenue"].sum().sort_values().reset_index()
    t["juta"] = t["revenue"] / 1e6
    fig = px.bar(t, x="juta", y="market_segment", orientation="h", text=t["juta"].map("€{:.1f} jt".format),
                 labels={"juta": "Pendapatan (juta €)", "market_segment": ""})
    fig.update_traces(marker_color="#257de0", textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, t["juta"].max() * 1.25])
    st.plotly_chart(style(fig), width="stretch")
with col6:
    top_n = st.slider("Jumlah negara", 5, 15, 10)
    t = stayed.groupby("country")["revenue"].sum().sort_values(ascending=False).head(top_n).sort_values().reset_index()
    t["juta"] = t["revenue"] / 1e6
    fig = px.bar(t, x="juta", y="country", orientation="h", text=t["juta"].map("€{:.1f} jt".format),
                 labels={"juta": "Pendapatan (juta €)", "country": ""})
    fig.update_traces(marker_color="#257de0", textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, t["juta"].max() * 1.25])
    st.plotly_chart(style(fig, 340), width="stretch")

with st.expander("🔍 Lihat penjelasan"):
    st.write("""
- **Online TA** menyumbang sekitar setengah pendapatan (±53%), diikuti Offline TA/TO dan Direct.
- **Direct** punya ADR setara Online TA (±€114), tetapi tingkat pembatalannya jauh lebih rendah (±15% dibanding ±37%).
- **Portugal, Inggris, Prancis, Spanyol, dan Jerman** adalah pasar utama dan bersama-sama menyumbang ±66% pendapatan. Portugal menyumbang pendapatan terbesar sekaligus tingkat pembatalan tertinggi (±57%).
""")

st.markdown("---")

# MACHINE LEARNING
st.header("🤖 Analisis Lanjutan: Model Prediksi Pembatalan")
col7, col8 = st.columns([3, 2])
with col7:
    st.subheader("Fitur terpenting (Random Forest)")
    imp = load_importance().head(10).sort_values("importance").reset_index()
    imp.columns = ["fitur", "importance"]
    fig = px.bar(imp, x="importance", y="fitur", orientation="h", labels={"fitur": "", "importance": "Importance"})
    fig.update_traces(marker_color="#257de0")
    st.plotly_chart(style(fig), width="stretch")
with col8:
    st.subheader("Performa model (data uji)")
    st.table(pd.DataFrame({
        "Model": ["Baseline (tebak 'Tidak Batal')", "Logistic Regression", "Random Forest"],
        "Akurasi": ["72,5%", "72,7%", "75,3%"],
        "Recall batal": ["0%", "74%", "81%"],
        "ROC-AUC": ["0,50", "0,80", "0,86"],
    }).set_index("Model"))
    st.caption("Model dilatih pada data tanpa duplikat. Kolom yang isinya baru diketahui setelah tamu batal atau datang "
               "(reservation_status, assigned_room_type, booking_changes, parkir) tidak dipakai. "
               "Nilai di sini diambil dari notebook dan tidak ikut berubah oleh filter.")

with st.expander("🔍 Lihat penjelasan"):
    st.write("""
Model dipakai untuk **mendukung insight**, bukan tujuan utama. Random Forest mendeteksi 81% pembatalan dengan ROC-AUC 0,86.
Fitur terpentingnya adalah negara asal, lead time, dan segmen pasar, diikuti special requests dan tipe pelanggan.
Hasil ini konsisten dengan temuan EDA. Model dapat dipakai untuk memberi skor risiko pembatalan pada pemesanan baru
sebagai dasar pengingat atau konfirmasi ulang.
""")

# KESIMPULAN
st.markdown("---")
st.header("📌 Kesimpulan")
st.markdown("""
1. ±37% pemesanan dibatalkan. **Lead time panjang**, segmen **Groups**, dan **deposit Non Refund dari agen atau rombongan** adalah sinyal risiko utama.
2. Tamu berulang dan tamu dengan special request jarang membatalkan, sehingga program loyalitas layak diperkuat.
3. Promosi musim ramai perlu dimulai sekitar 3-4 bulan sebelumnya, sedangkan November sampai Februari butuh paket khusus karena tamu memesan mendadak.
4. Kurangi ketergantungan pada Online TA dengan mendorong pemesanan **Direct** yang tingkat pembatalannya hanya ±15%.
""")

st.markdown("<p style='text-align:center;color:gray;'>Dashboard dibuat dengan Streamlit | Hotel Booking Demand</p>",
            unsafe_allow_html=True)