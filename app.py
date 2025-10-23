import streamlit as st
from pathlib import Path
from utils import db

st.set_page_config(page_title='QC Trimming Cabin — ISUZU Traga Project Waji', page_icon='🛠️', layout='wide')

st.title('🛠️ QC Trimming Cabin — ISUZU Traga Project Waji')
st.caption('Skeleton multipage app — Form Inspeksi • Rekap Harian • Rekap Bulanan • Master Data')

db.init_db()

st.markdown(
    '### 📌 Cara Pakai Singkat\n'
    '1. Buka **Master Data** → import *m_part*, *m_checklist*, *m_defect* (CSV).\n'
    '2. Masuk ke **Form Inspeksi** → isi header (tanggal/shift/inspector/VIN/series).\n'
    '3. Sistem memuat **checklist** sesuai *series + station*. Isi OK/NG.\n'
    '4. Jika NG → pilih **defect**, **severity**, **foto** → Submit.\n'
    '5. Lihat **Rekap Harian** (FPY, Pareto) → bisa **Export Excel**.\n'
    '6. Lihat **Rekap Bulanan** (trend FPY, Pareto) → **Export Excel**.'
)
st.info('Tip: Station default **Trimming Cabin**. Ubah sesuai struktur pabrikmu jika perlu.', icon='💡')

st.markdown('---')
st.subheader('📁 Struktur Folder Penting')
root = Path(__file__).resolve().parent
st.code(f'''{root}/\n├─ app.py\n├─ pages/1_Form_Inspeksi.py\n├─ pages/2_Rekap_Harian.py\n├─ pages/3_Rekap_Bulanan.py\n├─ pages/4_Master_Data.py\n├─ utils/db.py\n├─ data/db/qc.db\n└─ uploads/ (foto otomatis tersimpan di sini)''')
