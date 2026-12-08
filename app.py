"""
WEBSITE ANALISIS LENDUTAN BALOK SEDERHANA (SENDI-ROL)
Algoritma Pemrograman Komputer - Kelas E - Kelompok 5

Versi Streamlit dari program lendutan_balok_kg.py
Jalankan dengan:  streamlit run app.py

SATUAN: gaya = kg, panjang = m, E = kg/cm^2, I = cm^4,
        momen = kg·m, lendutan = mm, rotasi = derajat dan rad
"""

import math

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
import streamlit as st


# ------------------------------------------------------------------
# Fungsi format (koma desimal, titik ribuan)
# ------------------------------------------------------------------
def fmt(angka, desimal=2):
    teks = f"{angka:,.{desimal}f}"
    return teks.replace(",", "#").replace(".", ",").replace("#", ".")


def fmt_ilmiah(angka):
    if angka == 0:
        return "0,00"
    pangkat = math.floor(math.log10(abs(angka)))
    mantis = angka / 10**pangkat
    if round(mantis, 2) >= 10:
        mantis /= 10
        pangkat += 1
    sup = str(pangkat).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{mantis:.2f}".replace(".", ",") + " × 10" + sup


# ------------------------------------------------------------------
# Perhitungan (sama dengan program asli)
# ------------------------------------------------------------------
def beban_terpusat_tengah(L, EI, P):
    return {
        "RA": P / 2, "RB": P / 2, "M": P * L / 4,
        "y": P * L**3 / (48 * EI),
        "theta": P * L**2 / (16 * EI),
        "x": L / 2,
        "jenis": "terpusat", "P": P, "a": L / 2,
    }


def beban_merata(L, EI, q):
    return {
        "RA": q * L / 2, "RB": q * L / 2, "M": q * L**2 / 8,
        "y": 5 * q * L**4 / (384 * EI),
        "theta": q * L**3 / (24 * EI),
        "x": L / 2,
        "jenis": "merata", "q": q,
    }


def beban_terpusat_sembarang(L, EI, P, a):
    b = L - a
    c = min(a, b)
    theta_A = P * b * (L**2 - b**2) / (6 * EI * L)
    theta_B = P * a * (L**2 - a**2) / (6 * EI * L)
    if a <= b:
        x_maks = L - math.sqrt((L**2 - c**2) / 3)
    else:
        x_maks = math.sqrt((L**2 - c**2) / 3)
    return {
        "RA": P * b / L, "RB": P * a / L, "M": P * a * b / L,
        "y": P * c * (L**2 - c**2) ** 1.5 / (9 * math.sqrt(3) * EI * L),
        "theta": max(theta_A, theta_B),
        "theta_A": theta_A, "theta_B": theta_B,
        "x": x_maks,
        "jenis": "terpusat", "P": P, "a": a,
    }


def hitung_sepanjang_balok(h, L, EI, n=200):
    xs, Ms, ys = [], [], []
    titik = [L * i / n for i in range(n + 1)] + [h["x"]]
    if h["jenis"] == "terpusat":
        titik.append(h["a"])
    for x in sorted(set(titik)):
        if h["jenis"] == "merata":
            q = h["q"]
            M = q * x * (L - x) / 2
            y = q * x * (L**3 - 2 * L * x**2 + x**3) / (24 * EI)
        else:
            P, a = h["P"], h["a"]
            b = L - a
            if x <= a:
                M = h["RA"] * x
                y = P * b * x * (L**2 - b**2 - x**2) / (6 * L * EI)
            else:
                M = h["RB"] * (L - x)
                y = P * a * (L - x) * (L**2 - a**2 - (L - x) ** 2) / (6 * L * EI)
        xs.append(x)
        Ms.append(M)
        ys.append(-y * 1000)
    return xs, Ms, ys


# ------------------------------------------------------------------
# Gambar
# ------------------------------------------------------------------
def buat_gambar(h, L, EI):
    xs, Ms, ys = hitung_sepanjang_balok(h, L, EI)
    y_izin = L * 1000 / 360
    y_mm = h["y"] * 1000

    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(9, 9.5))
    fig.suptitle("Analisis Lendutan Balok Sederhana (Sendi - Rol)",
                 fontsize=13, fontweight="bold")

    # 1. Model balok
    ax1.set_title("Model Balok dan Pembebanan")
    ax1.plot([0, L], [0, 0], color="saddlebrown", linewidth=8, solid_capstyle="butt")
    s = L * 0.03
    ax1.add_patch(Polygon([[0, -0.05], [-s, -0.35], [s, -0.35]], color="dimgray"))
    ax1.add_patch(Circle((L, -0.2), 0.12 * L / 6, color="dimgray"))
    ax1.plot([L - s, L + s], [-0.35, -0.35], color="dimgray", linewidth=2)
    ax1.text(0, -0.6, "A (sendi)", ha="center")
    ax1.text(L, -0.6, "B (rol)", ha="center")

    if h["jenis"] == "merata":
        for i in range(13):
            xi = L * i / 12
            ax1.annotate("", xy=(xi, 0.08), xytext=(xi, 0.6),
                         arrowprops=dict(arrowstyle="->", color="red"))
        ax1.plot([0, L], [0.6, 0.6], color="red")
        ax1.text(L / 2, 0.75, f"q = {fmt(h['q'])} kg/m", ha="center", color="red")
    else:
        a = h["a"]
        ax1.annotate("", xy=(a, 0.08), xytext=(a, 0.8),
                     arrowprops=dict(arrowstyle="-|>", color="red", linewidth=2))
        ax1.text(a, 0.9, f"P = {fmt(h['P'])} kg", ha="center", color="red")
        if abs(a - L / 2) > 1e-9:
            ax1.annotate("", xy=(0, -0.95), xytext=(a, -0.95),
                         arrowprops=dict(arrowstyle="<->"))
            ax1.text(a / 2, -0.88, f"a = {fmt(a)} m", ha="center")
            ax1.annotate("", xy=(a, -0.95), xytext=(L, -0.95),
                         arrowprops=dict(arrowstyle="<->"))
            ax1.text((a + L) / 2, -0.88, f"b = {fmt(L - a)} m", ha="center")

    ax1.annotate("", xy=(0, -1.25), xytext=(L, -1.25), arrowprops=dict(arrowstyle="<->"))
    ax1.text(L / 2, -1.18, f"L = {fmt(L)} m", ha="center")
    ax1.text(0, -1.6, f"RA = {fmt(h['RA'])} kg", ha="center", color="blue")
    ax1.text(L, -1.6, f"RB = {fmt(h['RB'])} kg", ha="center", color="blue")
    ax1.set_xlim(-0.12 * L, 1.12 * L)
    ax1.set_ylim(-1.8, 1.1)
    ax1.axis("off")

    # 2. Diagram momen
    ax2.set_title("Diagram Momen Lentur")
    ax2.fill_between(xs, Ms, color="orange", alpha=0.4)
    ax2.plot(xs, Ms, color="darkorange")
    i_m = Ms.index(max(Ms))
    ax2.plot(xs[i_m], Ms[i_m], "o", color="red")
    ax2.annotate(f"M maks = {fmt(h['M'])} kg·m", (xs[i_m], Ms[i_m]),
                 textcoords="offset points", xytext=(10, 10), color="red")
    ax2.invert_yaxis()
    ax2.set_ylabel("M (kg·m)")
    ax2.set_xlim(0, L)
    ax2.grid(alpha=0.3)

    # 3. Kurva lendutan
    ax3.set_title("Kurva Lendutan Balok")
    ax3.plot([0, L], [0, 0], color="gray", linestyle="--", label="Posisi awal balok")
    ax3.plot(xs, ys, color="blue", linewidth=2, label="Bentuk lendutan")
    ax3.axhline(-y_izin, color="red", linestyle=":",
                label=f"Batas izin L/360 = {fmt(y_izin)} mm")
    ax3.plot(h["x"], -y_mm, "o", color="red")
    ax3.annotate(f"y maks = {fmt(y_mm)} mm\nx = {fmt(h['x'])} m",
                 (h["x"], -y_mm), textcoords="offset points", xytext=(12, -32))
    ax3.set_xlabel("Jarak dari tumpuan A, x (m)")
    ax3.set_ylabel("Lendutan (mm)")
    ax3.set_xlim(0, L)
    ax3.set_ylim(-max(y_izin, y_mm) * 1.25, max(y_izin, y_mm) * 0.25)
    ax3.legend(loc="lower right", fontsize=8)
    ax3.grid(alpha=0.3)

    plt.tight_layout(rect=[0, 0.01, 1, 0.97])
    return fig


# ------------------------------------------------------------------
# Tampilan Streamlit
# ------------------------------------------------------------------
st.set_page_config(page_title="Lendutan Balok Sederhana", page_icon="🏗️", layout="wide")

st.title("🏗️ Analisis Lendutan Balok Sederhana")
st.caption("Tumpuan Sendi - Rol · Algoritma Pemrograman Komputer · Kelas E · Kelompok 5")

with st.sidebar:
    st.header("Input Data")
    jenis = st.radio(
        "Jenis beban",
        ["Beban terpusat di tengah bentang",
         "Beban merata sepanjang bentang",
         "Beban terpusat di titik sembarang"],
    )
    L = st.number_input("Panjang balok L (m)", min_value=0.0, value=6.0, step=0.5, format="%.2f")
    E = st.number_input("Modulus elastisitas E (kg/cm²)", min_value=0.0,
                        value=2100000.0, step=10000.0, format="%.0f")
    I = st.number_input("Momen inersia I (cm⁴)", min_value=0.0,
                        value=10000.0, step=100.0, format="%.2f")

    if jenis.startswith("Beban merata"):
        q = st.number_input("Beban merata q (kg/m)", min_value=0.0, value=500.0, step=50.0, format="%.2f")
    else:
        P = st.number_input("Beban terpusat P (kg)", min_value=0.0, value=2000.0, step=100.0, format="%.2f")
        if jenis.endswith("sembarang"):
            a = st.number_input("Jarak beban a dari A (m)", min_value=0.0,
                                value=2.0, step=0.5, format="%.2f")

# Validasi
if jenis.startswith("Beban merata"):
    nilai = [L, E, I, q]
else:
    nilai = [L, E, I, P]
    if jenis.endswith("sembarang"):
        nilai.append(a)

if any(n <= 0 for n in nilai):
    st.warning("Semua input harus lebih besar dari 0.")
    st.stop()
if jenis.endswith("sembarang") and a >= L:
    st.warning("Jarak beban a harus lebih kecil dari panjang balok L.")
    st.stop()

# Konversi satuan
EI = (E * 1e4) * (I * 1e-8)   # kg·m²

if jenis.startswith("Beban terpusat di tengah"):
    h = beban_terpusat_tengah(L, EI, P)
elif jenis.startswith("Beban merata"):
    h = beban_merata(L, EI, q)
else:
    h = beban_terpusat_sembarang(L, EI, P, a)

y_mm = h["y"] * 1000
y_izin = L * 1000 / 360
rasio = y_mm / y_izin

st.subheader("Hasil Perhitungan")

c1, c2, c3 = st.columns(3)
c1.metric("Reaksi tumpuan RA", f"{fmt(h['RA'])} kg")
c2.metric("Reaksi tumpuan RB", f"{fmt(h['RB'])} kg")
c3.metric("Momen maksimum", f"{fmt(h['M'])} kg·m")

c4, c5, c6 = st.columns(3)
c4.metric("Lendutan maksimum", f"{fmt(y_mm)} mm")
c5.metric("Letak lendutan maks.", f"{fmt(h['x'])} m dari A")
c6.metric("Lendutan izin (L/360)", f"{fmt(y_izin)} mm")

if "theta_A" in h:
    c7, c8 = st.columns(2)
    c7.metric("Rotasi θA", f"{fmt(math.degrees(h['theta_A']))}°",
              f"{fmt_ilmiah(h['theta_A'])} rad", delta_color="off")
    c8.metric("Rotasi θB", f"{fmt(math.degrees(h['theta_B']))}°",
              f"{fmt_ilmiah(h['theta_B'])} rad", delta_color="off")
else:
    st.metric("Rotasi di tumpuan", f"{fmt(math.degrees(h['theta']))}°",
              f"{fmt_ilmiah(h['theta'])} rad", delta_color="off")

st.write(f"**Rasio y_maks / y_izin = {fmt(rasio)}**")
st.progress(min(rasio, 1.0))

if y_mm <= y_izin:
    st.success("✅ AMAN KARENA KURANG DARI BATAS IZIN LENDUTAN (y_maks ≤ L/360)")
else:
    st.error("❌ TIDAK AMAN KARENA MELEBIHI BATAS IZIN LENDUTAN — perlu redesain")

st.subheader("Gambar dan Diagram")
fig = buat_gambar(h, L, EI)
st.pyplot(fig)
plt.close(fig)
