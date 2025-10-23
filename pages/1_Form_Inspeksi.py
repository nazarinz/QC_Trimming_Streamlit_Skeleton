import streamlit as st
from datetime import datetime, date
from pathlib import Path
from utils import db

st.title('📋 Form Inspeksi — Trimming Cabin')

db.init_db()

with st.form('frm_inspeksi', clear_on_submit=False):
    col1, col2, col3 = st.columns(3)
    tanggal = col1.date_input('Tanggal', value=date.today(), format='YYYY-MM-DD')
    shift = col2.selectbox('Shift', ['1','2','3'])
    inspector = col3.text_input('Inspector', value='', placeholder='Nama Inspector')

    col4, col5, col6 = st.columns(3)
    vin = col4.text_input('VIN / Chassis No.', placeholder='Scan/ketik VIN')
    series = col5.text_input('Series/Model', value='ISUZU Traga')
    station = col6.text_input('Station', value='Trimming Cabin')

    st.markdown('### ⏱️ Waktu')
    col7, col8 = st.columns(2)
    start_time = col7.time_input('Mulai', value=datetime.now().time().replace(microsecond=0))
    end_time = col8.time_input('Selesai (opsional)')

    st.markdown('### ✅ Checklist')
    checklist = db.get_checklist(series=series, station=station)
    if not checklist:
        st.warning('Checklist belum tersedia untuk series/station ini. Import dari halaman **Master Data**.', icon='⚠️')

    result_rows = []
    defect_rows = []
    defect_master = db.list_defects()
    defect_options = [f"{d['defect_code']} — {d['defect_name']}" for d in defect_master]
    upload_photos = {}

    for idx, row in enumerate(checklist):
        with st.expander(f"[{row['part_code']}] {row['check_item']}"):
            ok_ng = st.radio('Hasil', ['OK','NG'], horizontal=True, key=f'okng_{idx}')
            note = st.text_input('Catatan (opsional)', value='', key=f'note_{idx}')
            result_rows.append(dict(
                item_checklist_id=row['item_checklist_id'],
                part_code=row['part_code'],
                check_item=row['check_item'],
                result_ok_ng=ok_ng,
                note=note
            ))

            if ok_ng == 'NG':
                sel = st.selectbox('Defect', options=['- Pilih -'] + defect_options, key=f'defect_{idx}')
                severity = st.selectbox('Severity', options=['Critical','Major','Minor'], index=1, key=f'sev_{idx}')
                action_initial = st.selectbox('Aksi awal', options=['rework','hold','scrap'], key=f'act_{idx}')
                owner = st.text_input('PIC Perbaikan', value='', key=f'owner_{idx}')
                due_date = st.date_input('Due Date (opsional)', value=date.today(), key=f'due_{idx}')
                desc = st.text_area('Deskripsi singkat (opsional)', value='', key=f'desc_{idx}')
                colp1, colp2 = st.columns(2)
                cam = colp1.camera_input('Ambil foto (opsional)', key=f'cam_{idx}')
                up = colp2.file_uploader('Upload foto (opsional)', type=['jpg','jpeg','png'], key=f'up_{idx}')
                upload_photos[idx] = cam or up
                defect_rows.append(dict(
                    idx=idx,
                    part_code=row['part_code'],
                    defect_code=sel.split(' — ')[0] if sel and sel != '- Pilih -' else '',
                    severity=severity,
                    desc=desc,
                    action_initial=action_initial,
                    owner=owner,
                    due_date=due_date.strftime('%Y-%m-%d') if due_date else None
                ))

    remark = st.text_area('Catatan umum inspeksi (opsional)', value='')
    submitted = st.form_submit_button('💾 Simpan Inspeksi')

if submitted:
    if not vin or not inspector:
        st.error('VIN dan Inspector wajib diisi.', icon='🚫')
        st.stop()

    has_ng = any(r.get('result_ok_ng') == 'NG' for r in result_rows)
    fpy_status = 'FAIL' if has_ng else 'PASS'

    code = db.create_inspection_hdr(
        tanggal=str(tanggal),
        shift=shift,
        inspector=inspector,
        vin=vin,
        series=series,
        station=station,
        start_time=start_time.strftime('%H:%M:%S') if start_time else '',
        end_time=end_time.strftime('%H:%M:%S') if end_time else None,
        fpy_status=fpy_status,
        remark=remark
    )

    for r in result_rows:
        r['inspection_code'] = code
    db.add_inspection_detail(code, result_rows)

    save_defects = []
    up_root = Path(__file__).resolve().parent.parent / 'uploads' / str(tanggal).replace('-', '/')
    up_root.mkdir(parents=True, exist_ok=True)

    for d in defect_rows:
        if not d.get('defect_code'):
            continue
        photo_path = None
        idx = d['idx']
        file_obj = upload_photos.get(idx)
        if file_obj is not None:
            ext = '.jpg'
            if hasattr(file_obj, 'name') and file_obj.name:
                tail = file_obj.name.split('.')[-1].lower()
                if tail in ['jpg','jpeg','png']:
                    ext = '.' + tail
            fname = f"{code}_{d['part_code']}_{d['defect_code']}_{datetime.now().strftime('%H%M%S')}{ext}"
            fpath = up_root / fname
            fpath.write_bytes(file_obj.getbuffer())
            photo_path = fpath.as_posix()

        save_defects.append(dict(
            inspection_code=code,
            part_code=d['part_code'],
            defect_code=d['defect_code'],
            severity=d['severity'],
            desc=d.get('desc',''),
            photo_path=photo_path,
            action_initial=d.get('action_initial',''),
            owner=d.get('owner',''),
            status='open',
            due_date=d.get('due_date'),
            closed_at=None
        ))

    if save_defects:
        db.add_defects(code, save_defects)

    st.success(f'Berhasil simpan inspeksi: {code} — FPY={fpy_status}')
    st.balloons()
