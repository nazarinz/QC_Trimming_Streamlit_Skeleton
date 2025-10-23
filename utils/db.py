from __future__ import annotations
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'data'
DB_DIR = DATA_DIR / 'db'
DB_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DB_DIR / 'qc.db'

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH.as_posix(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript('''
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS m_part (
  part_code TEXT PRIMARY KEY,
  part_name TEXT,
  is_active INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS m_checklist (
  item_checklist_id TEXT PRIMARY KEY,
  series TEXT,
  station TEXT,
  part_code TEXT,
  check_item TEXT,
  method TEXT,
  spec_ref TEXT,
  default_severity TEXT,
  is_critical INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS m_defect (
  defect_code TEXT PRIMARY KEY,
  defect_name TEXT,
  severity TEXT,
  category TEXT,
  example_note TEXT
);

CREATE TABLE IF NOT EXISTS t_inspection_hdr (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  inspection_code TEXT UNIQUE,
  tanggal TEXT,
  shift TEXT,
  inspector TEXT,
  vin TEXT,
  series TEXT,
  station TEXT,
  start_time TEXT,
  end_time TEXT,
  fpy_status TEXT,
  remark TEXT,
  created_at TEXT
);

CREATE TABLE IF NOT EXISTS t_inspection_det (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  inspection_code TEXT,
  item_checklist_id TEXT,
  part_code TEXT,
  check_item TEXT,
  result_ok_ng TEXT,
  note TEXT
);

CREATE TABLE IF NOT EXISTS t_defect (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  inspection_code TEXT,
  part_code TEXT,
  defect_code TEXT,
  severity TEXT,
  desc TEXT,
  photo_path TEXT,
  action_initial TEXT,
  owner TEXT,
  status TEXT,
  due_date TEXT,
  closed_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_hdr_date ON t_inspection_hdr(tanggal);
CREATE INDEX IF NOT EXISTS idx_hdr_code ON t_inspection_hdr(inspection_code);
CREATE INDEX IF NOT EXISTS idx_defect_hdr ON t_defect(inspection_code);
''')
    conn.commit()
    conn.close()

def _next_seq_for_day(conn: sqlite3.Connection, ymd: str) -> int:
    cur = conn.cursor()
    like_prefix = f'INS-{ymd}-%'
    cur.execute('SELECT COUNT(*) FROM t_inspection_hdr WHERE inspection_code LIKE ?', (like_prefix,))
    cnt = cur.fetchone()[0]
    return (cnt or 0) + 1

def create_inspection_hdr(
    tanggal: str, shift: str, inspector: str, vin: str, series: str, station: str,
    start_time: str, end_time: Optional[str], fpy_status: str, remark: str
) -> str:
    conn = get_conn()
    try:
        seq = _next_seq_for_day(conn, tanggal.replace('-', ''))
        code = f'INS-{tanggal.replace('-', '')}-{seq:04d}'
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn.execute(
            'INSERT INTO t_inspection_hdr '
            '(inspection_code, tanggal, shift, inspector, vin, series, station, start_time, end_time, fpy_status, remark, created_at) '
            'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
            (code, tanggal, shift, inspector, vin, series, station, start_time, end_time, fpy_status, remark, now)
        )
        conn.commit()
        return code
    finally:
        conn.close()

def add_inspection_detail(inspection_code: str, rows: List[Dict[str, Any]]):
    conn = get_conn()
    try:
        conn.executemany(
            'INSERT INTO t_inspection_det '
            '(inspection_code, item_checklist_id, part_code, check_item, result_ok_ng, note) '
            'VALUES (:inspection_code, :item_checklist_id, :part_code, :check_item, :result_ok_ng, :note)',
            rows
        )
        conn.commit()
    finally:
        conn.close()

def add_defects(inspection_code: str, rows: List[Dict[str, Any]]):
    conn = get_conn()
    try:
        conn.executemany(
            'INSERT INTO t_defect '
            '(inspection_code, part_code, defect_code, severity, desc, photo_path, action_initial, owner, status, due_date, closed_at) '
            'VALUES (:inspection_code, :part_code, :defect_code, :severity, :desc, :photo_path, :action_initial, :owner, :status, :due_date, :closed_at)',
            rows
        )
        conn.commit()
    finally:
        conn.close()

def get_checklist(series: str, station: str):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute('SELECT * FROM m_checklist WHERE series=? AND station=? ORDER BY part_code, item_checklist_id', (series, station))
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

def list_defects():
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute('SELECT * FROM m_defect ORDER BY defect_code')
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

def import_master(table: str, rows: List[Dict[str, Any]]):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(f'DELETE FROM {table}')
        if table == 'm_part':
            cur.executemany('INSERT INTO m_part(part_code, part_name, is_active) VALUES (:part_code, :part_name, :is_active)', rows)
        elif table == 'm_checklist':
            cur.executemany('INSERT INTO m_checklist(item_checklist_id, series, station, part_code, check_item, method, spec_ref, default_severity, is_critical) VALUES (:item_checklist_id, :series, :station, :part_code, :check_item, :method, :spec_ref, :default_severity, :is_critical)', rows)
        elif table == 'm_defect':
            cur.executemany('INSERT INTO m_defect(defect_code, defect_name, severity, category, example_note) VALUES (:defect_code, :defect_name, :severity, :category, :example_note)', rows)
        conn.commit()
    finally:
        conn.close()

def daily_metrics(tanggal: str) -> dict:
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute('SELECT COUNT(*) FROM t_inspection_hdr WHERE tanggal=?', (tanggal,))
        total_units = cur.fetchone()[0] or 0
        cur.execute("SELECT COUNT(*) FROM t_inspection_hdr WHERE tanggal=? AND fpy_status='PASS'", (tanggal,))
        pass_units = cur.fetchone()[0] or 0
        cur.execute('SELECT COUNT(*) FROM t_defect WHERE inspection_code IN (SELECT inspection_code FROM t_inspection_hdr WHERE tanggal=?)', (tanggal,))
        total_ng = cur.fetchone()[0] or 0
        cur.execute("SELECT COUNT(*) FROM t_defect WHERE status='open' AND inspection_code IN (SELECT inspection_code FROM t_inspection_hdr WHERE tanggal=?)", (tanggal,))
        open_ng = cur.fetchone()[0] or 0
        fpy = (pass_units / total_units * 100.0) if total_units else 0.0
        return dict(total_units=total_units, pass_units=pass_units, total_ng=total_ng, open_ng=open_ng, fpy=round(fpy, 2))
    finally:
        conn.close()

def daily_top_defects(tanggal: str, limit: int = 10):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(
            'SELECT d.defect_code, COALESCE(m.defect_name, "") AS defect_name, COUNT(*) AS cnt '
            'FROM t_defect d '
            'JOIN t_inspection_hdr h ON h.inspection_code = d.inspection_code '
            'LEFT JOIN m_defect m ON m.defect_code = d.defect_code '
            'WHERE h.tanggal = ? '
            'GROUP BY d.defect_code, m.defect_name '
            'ORDER BY cnt DESC '
            'LIMIT ?'
        , (tanggal, limit))
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

def daily_tables(tanggal: str):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute('SELECT * FROM t_inspection_hdr WHERE tanggal=? ORDER BY inspection_code', (tanggal,))
        hdr = [dict(r) for r in cur.fetchall()]
        cur.execute('SELECT d.* FROM t_defect d WHERE d.inspection_code IN (SELECT inspection_code FROM t_inspection_hdr WHERE tanggal=?) ORDER BY d.inspection_code', (tanggal,))
        defects = [dict(r) for r in cur.fetchall()]
        cur.execute('SELECT det.* FROM t_inspection_det det WHERE det.inspection_code IN (SELECT inspection_code FROM t_inspection_hdr WHERE tanggal=?) ORDER BY det.inspection_code', (tanggal,))
        det = [dict(r) for r in cur.fetchall()]
        return hdr, defects, det
    finally:
        conn.close()

def monthly_top_defects(year: int, month: int, limit: int = 15):
    ym = f'{year:04d}-{month:02d}'
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(
            'SELECT d.defect_code, COALESCE(m.defect_name, "") AS defect_name, COUNT(*) AS cnt '
            'FROM t_defect d '
            'JOIN t_inspection_hdr h ON h.inspection_code = d.inspection_code '
            'LEFT JOIN m_defect m ON m.defect_code = d.defect_code '
            'WHERE substr(h.tanggal, 1, 7) = ? '
            'GROUP BY d.defect_code, m.defect_name '
            'ORDER BY cnt DESC '
            'LIMIT ?'
        , (ym, limit))
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

def monthly_daily_fpy(year: int, month: int):
    ym = f'{year:04d}-{month:02d}'
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(
            'SELECT tanggal, '
            'SUM(CASE WHEN fpy_status="PASS" THEN 1 ELSE 0 END) AS pass_units, '
            'COUNT(*) AS total_units '
            'FROM t_inspection_hdr '
            'WHERE substr(tanggal, 1, 7) = ? '
            'GROUP BY tanggal '
            'ORDER BY tanggal'
        , (ym,))
        rows = [dict(r) for r in cur.fetchall()]
        for r in rows:
            r['fpy'] = round((r['pass_units']/r['total_units']*100.0) if r['total_units'] else 0.0, 2)
        return rows
    finally:
        conn.close()
