import streamlit as st
import pandas as pd
from utils import db

st.title('📚 Master Data')

db.init_db()
tab1, tab2, tab3 = st.tabs(['m_part','m_checklist','m_defect'])

with tab1:
    st.subheader('Master Part (m_part)')
    st.caption('Kolom: part_code, part_name, is_active (1/0)')
    up = st.file_uploader('Upload CSV m_part', type=['csv'], key='mpart')
    if up is not None:
        df = pd.read_csv(up)
        db.import_master('m_part', df.to_dict(orient='records'))
        st.success(f'Import m_part: {len(df)} rows')
    if st.button('Download Template m_part.csv'):
        sample = pd.DataFrame([
            {'part_code':'DRT-LH','part_name':'Door Trim LH','is_active':1},
            {'part_code':'DRT-RH','part_name':'Door Trim RH','is_active':1},
        ])
        st.download_button('Save m_part.csv', sample.to_csv(index=False).encode('utf-8'), 'm_part.csv', 'text/csv')

with tab2:
    st.subheader('Master Checklist (m_checklist)')
    st.caption('Kolom: item_checklist_id, series, station, part_code, check_item, method, spec_ref, default_severity, is_critical (1/0)')
    up = st.file_uploader('Upload CSV m_checklist', type=['csv'], key='mcheck')
    if up is not None:
        df = pd.read_csv(up)
        db.import_master('m_checklist', df.to_dict(orient='records'))
        st.success(f'Import m_checklist: {len(df)} rows')
    if st.button('Download Template m_checklist.csv'):
        sample = pd.DataFrame([
            {'item_checklist_id':'CHK-0001','series':'ISUZU Traga','station':'Trimming Cabin','part_code':'DRT-LH','check_item':'Klip lengkap','method':'visual','spec_ref':'WI-TRIM-01','default_severity':'Major','is_critical':0},
            {'item_checklist_id':'CHK-0002','series':'ISUZU Traga','station':'Trimming Cabin','part_code':'DRT-LH','check_item':'Celah & flush sesuai','method':'visual','spec_ref':'WI-TRIM-01','default_severity':'Major','is_critical':0},
            {'item_checklist_id':'CHK-0003','series':'ISUZU Traga','station':'Trimming Cabin','part_code':'SEAT','check_item':'Torque bolt seat sesuai','method':'torque','spec_ref':'WI-TRIM-05','default_severity':'Critical','is_critical':1},
        ])
        st.download_button('Save m_checklist.csv', sample.to_csv(index=False).encode('utf-8'), 'm_checklist.csv', 'text/csv')

with tab3:
    st.subheader('Master Defect (m_defect)')
    st.caption('Kolom: defect_code, defect_name, severity, category, example_note')
    up = st.file_uploader('Upload CSV m_defect', type=['csv'], key='mdef')
    if up is not None:
        df = pd.read_csv(up)
        db.import_master('m_defect', df.to_dict(orient='records'))
        st.success(f'Import m_defect: {len(df)} rows')
    if st.button('Download Template m_defect.csv'):
        sample = pd.DataFrame([
            {'defect_code':'TRIM-001','defect_name':'Misalignment panel','severity':'Major','category':'Fitting','example_note':'Panel door trim tidak rata'},
            {'defect_code':'CLP-002','defect_name':'Missing clip','severity':'Major','category':'Fastener','example_note':'Klip hilang di posisi A'},
            {'defect_code':'SFT-001','defect_name':'Torque out of spec','severity':'Critical','category':'Safety','example_note':'Bolt seat kurang torsi'},
        ])
        st.download_button('Save m_defect.csv', sample.to_csv(index=False).encode('utf-8'), 'm_defect.csv', 'text/csv')
