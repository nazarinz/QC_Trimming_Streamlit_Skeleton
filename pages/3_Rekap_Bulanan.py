import streamlit as st
import pandas as pd
import altair as alt
from utils import db
import io

st.title('📊 Rekap Bulanan')

db.init_db()
col1, col2 = st.columns(2)
year = col1.number_input('Tahun', min_value=2020, max_value=2100, value=pd.Timestamp.today().year, step=1)
month = col2.number_input('Bulan', min_value=1, max_value=12, value=pd.Timestamp.today().month, step=1)

trend = db.monthly_daily_fpy(int(year), int(month))
df_trend = pd.DataFrame(trend)
if not df_trend.empty:
    st.subheader('Trend FPY Harian (bulan terpilih)')
    chart = alt.Chart(df_trend).mark_line(point=True).encode(
        x=alt.X('tanggal:T', title='Tanggal'),
        y=alt.Y('fpy:Q', title='FPY %'),
        tooltip=['tanggal','pass_units','total_units','fpy']
    )
    st.altair_chart(chart, use_container_width=True)
else:
    st.info('Belum ada data FPY untuk bulan ini.')

pareto = db.monthly_top_defects(int(year), int(month), limit=15)
df_pareto = pd.DataFrame(pareto)
if not df_pareto.empty:
    st.subheader('Pareto Bulanan — Top 15 Defects')
    chart2 = alt.Chart(df_pareto).mark_bar().encode(
        x=alt.X('cnt:Q', title='Count'),
        y=alt.Y('defect_code:N', sort='-x', title='Defect Code'),
        tooltip=['defect_code','defect_name','cnt']
    )
    st.altair_chart(chart2, use_container_width=True)
else:
    st.info('Belum ada defect bulan ini.')

if st.button('⬇️ Export Monthly Report (Excel)'):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
        if not df_trend.empty:
            df_trend.to_excel(writer, index=False, sheet_name='FPY_Trend_Daily')
        if not df_pareto.empty:
            df_pareto.to_excel(writer, index=False, sheet_name='Pareto_Monthly')

    st.download_button(
        label='Download Monthly Report',
        data=buffer.getvalue(),
        file_name=f'Monthly_Report_{int(year)}_{int(month):02d}.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
