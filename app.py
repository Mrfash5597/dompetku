import streamlit as st
import pandas as pd
from datetime import datetime
import json
import os

# Konfigurasi Halaman
st.set_page_config(
    page_title="DompetKu - Keuangan Keluarga",
    page_icon="💰",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# --- CSS STYLING UNTUK TAMPILAN MODERN ---
st.markdown("""
<style>
    .main {
        background-color: #0B0F19;
        color: #F8FAFC;
    }
    .stTextInput > div > div > input, .stSelectbox > div > div > select, .stDateInput > div > div > input {
        background-color: #1E293B;
        color: white;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .stButton > button {
        background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
        color: white;
        border-radius: 12px;
        font-weight: bold;
        border: none;
        padding: 0.6rem 1rem;
        width: 100%;
    }
    .stButton > button:hover {
        opacity: 0.9;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem;
        font-weight: 900;
        color: #F8FAFC;
    }
</style>
""", unsafe_allow_html=True)

# --- FILE PENYIMPANAN LOKAL (SIMULASI DATABASE) ---
DB_FILE = "dompet_data.json"
AUTH_FILE = "dompet_users.json"

def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f)

def load_users():
    if os.path.exists(AUTH_FILE):
        with open(AUTH_FILE, "r") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(AUTH_FILE, "w") as f:
        json.dump(users, f)

# --- INISIALISASI SESSION STATE ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = ""
if 'profile' not in st.session_state:
    st.session_state.profile = "Suami"

# --- HALAMAN LOGIN / REGISTER ---
if not st.session_state.logged_in:
    st.markdown("<h1 style='text-align: center; color: white;'>💰 DompetKu</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #94A3B8;'>Kelola keuangan rumah tangga dengan aman</p>", unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Masuk (Login)", "Daftar Akun"])
    
    users = load_users()
    
    with tab1:
        with st.form("login_form"):
            l_user = st.text_input("Username Keluarga").strip().lower()
            l_pass = st.text_input("Kata Sandi", type="password")
            submit_l = st.form_submit_button("Masuk ke Dashboard")
            
            if submit_l:
                if l_user in users and users[l_user] == l_pass:
                    st.session_state.logged_in = True
                    st.session_state.username = l_user
                    st.rerun()
                else:
                    st.error("Username atau Password salah!")
                    
    with tab2:
        with st.form("reg_form"):
            r_user = st.text_input("Buat Username Baru").strip().lower()
            r_pass = st.text_input("Buat Kata Sandi (Min 4 karakter)", type="password")
            submit_r = st.form_submit_button("Daftar Sekarang")
            
            if submit_r:
                if len(r_user) < 4 or len(r_pass) < 4:
                    st.error("Username & Password minimal 4 karakter!")
                elif r_user in users:
                    st.error("Username sudah terdaftar!")
                else:
                    users[r_user] = r_pass
                    save_users(users)
                    st.success("Akun berhasil dibuat! Silakan pindah ke tab Masuk.")

# --- HALAMAN UTAMA (SETELAH LOGIN) ---
else:
    db = load_data()
    family_key = st.session_state.username
    if family_key not in db:
        db[family_key] = {
            "transactions": [],
            "categories_income": ["Gaji Suami", "Gaji Istri", "Bisnis", "Bonus", "Lainnya"],
            "categories_expense": ["Belanja Dapur", "Makan", "Listrik/Air", "Transportasi", "Anak/Sekolah", "Tabungan", "Cicilan", "Hiburan", "Lainnya"]
        }

    # Top Bar Header
    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        st.markdown(f"### 👛 DompetKu <span style='font-size: 0.8rem; color: #818CF8;'>@{family_key}</span>", unsafe_allow_html=True)
    with col_h2:
        if st.button("🚪 Keluar"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()

    st.markdown("---")

    # Navigasi Menu Bawah / Tab Atas
    menu = st.tabs(["📊 Dashboard", "➕ Catat Transaksi", "📜 Riwayat", "⚙️ Kategori"])

    # --- TAB 1: DASHBOARD ---
    with menu[0]:
        txs = db[family_key]["transactions"]
        
        # Filter Bulan & Tahun
        col_m, col_y = st.columns(2)
        months_list = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']
        with col_m:
            sel_month_name = st.selectbox("Bulan", months_list, index=datetime.now().month - 1)
            sel_month_idx = months_list.index(sel_month_name)
        with col_y:
            current_year = datetime.now().year
            sel_year = st.selectbox("Tahun", [current_year - 1, current_year, current_year + 1], index=1)

        # Filter Data Berdasarkan Bulan Terpilih
        filtered_txs = []
        for t in txs:
            t_date = datetime.strptime(t["date"], "%Y-%m-%d")
            if t_date.month - 1 == sel_month_idx and t_date.year == sel_year:
                filtered_txs.append(t)

        # Hitung Saldo Kumulatif
        total_inc_all = sum(t["amount"] for t in txs if t["type"] == "Pemasukan")
        total_exp_all = sum(t["amount"] for t in txs if t["type"] == "Pengeluaran")
        net_balance = total_inc_all - total_exp_all

        month_inc = sum(t["amount"] for t in filtered_txs if t["type"] == "Pemasukan")
        month_exp = sum(t["amount"] for t in filtered_txs if t["type"] == "Pengeluaran")

        # Tampilan Kartu Saldo Utama
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(99, 102, 241, 0.2), rgba(139, 92, 246, 0.2)); border: 1px solid rgba(255,255,255,0.1); padding: 25px; border-radius: 20px; margin-bottom: 20px;">
            <p style="color: #94A3B8; font-size: 0.9rem; margin-bottom: 5px;">TOTAL SALDO (HINGGA {sel_month_name.upper()})</p>
            <h2 style="color: white; font-size: 2.2rem; margin-top: 0;">Rp {net_balance:,.0f}</h2>
            <hr style="border-color: rgba(255,255,255,0.1); margin: 15px 0;">
            <div style="display: flex; justify-content: space-between;">
                <div>
                    <span style="color: #34D399; font-size: 0.8rem; font-weight: bold;">📈 PEMASUKAN BLN INI</span>
                    <p style="color: white; font-size: 1.1rem; font-weight: bold; margin: 0;">Rp {month_inc:,.0f}</p>
                </div>
                <div>
                    <span style="color: #F87171; font-size: 0.8rem; font-weight: bold;">📉 PENGELUARAN BLN INI</span>
                    <p style="color: white; font-size: 1.1rem; font-weight: bold; margin: 0;">Rp {month_exp:,.0f}</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Wawasan Keuangan
        if month_inc > 0 or month_exp > 0:
            ratio = (month_exp / month_inc * 100) if month_inc > 0 else 100
            if ratio > 100:
                st.error(f"⚠️ Pengeluaran melebihi pemasukan bulan ini! Defisit sebesar Rp {month_exp - month_inc:,.0f}")
            elif ratio >= 80:
                st.warning(f"⚠️ Pengeluaran sudah mencapai {ratio:.0f}% dari pemasukan. Mulailah berhemat.")
            else:
                st.success(f"✨ Keuangan sehat! Anda berhasil menabung {(100 - ratio):.0f}% dari total pemasukan.")

        # Analisis Kategori
        col_an1, col_an2 = st.columns(2)
        with col_an1:
            st.markdown("##### 🟢 Sumber Pemasukan")
            inc_data = {}
            for t in filtered_txs:
                if t["type"] == "Pemasukan":
                    inc_data[t["category"]] = inc_data.get(t["category"], 0) + t["amount"]
            if inc_data:
                for cat, val in inc_data.items():
                    pct = (val / month_inc * 100) if month_inc > 0 else 0
                    st.write(f"**{cat}**: Rp {val:,.0f} ({pct:.0f}%)")
                    st.progress(int(pct))
            else:
                st.info("Belum ada data.")

        with col_an2:
            st.markdown("##### 🔴 Pengeluaran Terbesar")
            exp_data = {}
            for t in filtered_txs:
                if t["type"] == "Pengeluaran":
                    exp_data[t["category"]] = exp_data.get(t["category"], 0) + t["amount"]
            if exp_data:
                for cat, val in exp_data.items():
                    pct = (val / month_exp * 100) if month_exp > 0 else 0
                    st.write(f"**{cat}**: Rp {val:,.0f} ({pct:.0f}%)")
                    st.progress(int(pct))
            else:
                st.info("Belum ada data.")

    # --- TAB 2: TAMBAH TRANSAKSI ---
    with menu[1]:
        st.markdown("### ✍️ Catat Transaksi Baru")
        
        with st.form("add_tx_form", clear_on_submit=True):
            profile = st.radio("Dicatat Oleh:", ["Suami", "Istri"], horizontal=True)
            tx_type = st.radio("Jenis Transaksi:", ["Pengeluaran", "Pemasukan"], horizontal=True)
            
            if tx_type == "Pemasukan":
                cats = db[family_key]["categories_income"]
            else:
                cats = db[family_key]["categories_expense"]
                
            category = st.selectbox("Kategori", cats)
            
            # Input Nominal dengan Format Angka Murni
            amount = st.number_input("Nominal (Rp)", min_value=0.0, step=1000.0, format="%.2f")
            date = st.date_input("Tanggal", value=datetime.now())
            desc = st.text_input("Keterangan (Opsional)", placeholder="Contoh: Beli beras di pasar")
            
            submitted = st.form_submit_button("Simpan Transaksi")
            
            if submitted:
                if amount <= 0:
                    st.error("Nominal harus lebih besar dari 0!")
                else:
                    new_tx = {
                        "id": str(datetime.now().timestamp()),
                        "date": str(date),
                        "type": tx_type,
                        "category": category,
                        "amount": float(amount),
                        "desc": desc,
                        "recordedBy": profile
                    }
                    db[family_key]["transactions"].append(new_tx)
                    save_data(db)
                    st.success("Transaksi berhasil dicatat!")

    # --- TAB 3: RIWAYAT & IMPORT/EXPORT ---
    with menu[2]:
        st.markdown("### 📜 Riwayat Transaksi")
        
        txs = db[family_key]["transactions"]
        if txs:
            df = pd.DataFrame(txs)
            df = df.sort_values(by="date", ascending=False)
            
            # Tombol Export CSV
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Unduh Data (CSV/Excel)",
                data=csv,
                file_name=f"laporan_{family_key}.csv",
                mime="text/csv"
            )
            
            st.markdown("---")
            
            for index, row in df.iterrows():
                color_badge = "🟢" if row["type"] == "Pemasukan" else "🔴"
                st.markdown(f"""
                <div style="background: rgba(255,255,255,0.03); padding: 12px 15px; border-radius: 12px; margin-bottom: 8px; border: 1px solid rgba(255,255,255,0.05);">
                    <div style="display: flex; justify-content: space-between;">
                        <b>{color_badge} {row['category']}</b>
                        <span style="font-weight: bold; color: {'#34D399' if row['type']=='Pemasukan' else 'white'};">Rp {row['amount']:,.0f}</span>
                    </div>
                    <div style="font-size: 0.8rem; color: #94A3B8; margin-top: 4px;">
                        {row['date']} • {row['desc'] if row['desc'] else 'Tanpa keterangan'} • <i style="color: #818CF8;">Oleh: {row.get('recordedBy', 'Keluarga')}</i>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Belum ada riwayat transaksi tersimpan.")

    # --- TAB 4: KELOLA KATEGORI ---
    with menu[3]:
        st.markdown("### ⚙️ Pengaturan Kategori")
        
        c_type = st.radio("Pilih Jenis Kategori", ["Pengeluaran", "Pemasukan"], horizontal=True)
        current_cats = db[family_key]["categories_expense"] if c_type == "Pengeluaran" else db[family_key]["categories_income"]
        
        st.write("Daftar Kategori Saat Ini:")
        for c in current_cats:
            st.code(c)
            
        new_cat = st.text_input("Tambah Kategori Baru")
        if st.button("Tambahkan Kategori"):
            if new_cat and new_cat not in current_cats:
                if c_type == "Pengeluaran":
                    db[family_key]["categories_expense"].append(new_cat)
                else:
                    db[family_key]["categories_income"].append(new_cat)
                save_data(db)
                st.success(f"Kategori '{new_cat}' berhasil ditambahkan!")
                st.rerun()
            else:
                st.error("Kategori kosong atau sudah ada.")
