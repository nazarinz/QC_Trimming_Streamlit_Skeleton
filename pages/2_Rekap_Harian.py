import streamlit as st
import pandas as pd
import altair as alt
from datetime import date
from utils import db
import io

st.title('📈 Rekap Harian')

db.init_db()
tanggal = st.date_input('Tanggal', value=date.today(), format='YYYY-MM-DD')

metrics = db.daily_metrics(str(tanggal))
colA, colB, colC, colD = st.columns(4)
colA.metric('Total Unit', metrics['total_units'])
colB.metric('PASS (FPY count)', metrics['pass_units'])
colC.metric('Total Defects (NG)', metrics['total_ng'])
colD.metric('FPY %', f"{metrics['fpy']}%")

top = db.daily_top_defects(str(tanggal), limit=10)
df_top = pd.DataFrame(top)
if not df_top.empty:
    st.subheader('Pareto — Top 10 Defects')
    chart = alt.Chart(df_top).mark_bar().encode(
        x=alt.X('cnt:Q', title='Count'),
        y=alt.Y('defect_code:N', sort='-x', title='Defect Code'),
        tooltip=['defect_code','defect_name','cnt']
    )
    st.altair_chart(chart, use_container_width=True)
else:
    st.info('Belum ada defect untuk tanggal ini.')

hdr, defects, det = db.daily_tables(str(tanggal))
st.markdown('### Detail Inspection Header')
st.dataframe(pd.DataFrame(hdr))

st.markdown('### Detail Defects')
st.dataframe(pd.DataFrame(defects))

st.markdown('### Detail Checklist')
st.dataframe(pd.DataFrame(det))

if st.button('⬇️ Export Daily Report (Excel)'):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
        pd.DataFrame([metrics]).to_excel(writer, index=False, sheet_name='Summary')
        if not df_top.empty:
            df_top.to_excel(writer, index=False, sheet_name='Pareto')
        pd.DataFrame(hdr).to_excel(writer, index=False, sheet_name='Inspection_Header')
        pd.DataFrame(defects).to_excel(writer, index=False, sheet_name='Defects')
        pd.DataFrame(det).to_excel(writer, index=False, sheet_name='Checklist')

    st.download_button(
        label='Download Daily Report',
        data=buffer.getvalue(),
        file_name=f'Daily_Report_{str(tanggal)}.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
