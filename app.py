import sqlite3
from datetime import date, datetime, timedelta
import pandas as pd
import streamlit as st

# ==========================================
# 1. 頁面設定與緊湊交班視覺（CSS）
# ==========================================
st.set_page_config(
    page_title="永利救護車點班系統",
    page_icon="🚑",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 0.75rem;
        padding-bottom: 3.2rem;
        max-width: 760px;
    }
    .top-bar {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #f8fafc;
        padding: 12px 16px;
        border-radius: 12px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
    }
    .top-title {
        font-size: 1.05rem;
        font-weight: 700;
        line-height: 1.3;
    }
    .top-sub {
        font-size: 0.8rem;
        color: #cbd5e1;
        margin-top: 2px;
    }
    .badge-veh {
        background: #dc2626;
        color: #ffffff;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 999px;
        white-space: nowrap;
    }

    /* 緊湊小分頁列（強制單行、小字、低高度） */
    div[data-testid="stHorizontalBlock"]:has(.mini-tab-marker) {
        gap: 4px !important;
        flex-wrap: nowrap !important;
        margin-bottom: 8px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.mini-tab-marker) > div[data-testid="stColumn"] {
        min-width: 0 !important;
        flex: 1 1 0 !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.mini-tab-marker) button {
        padding: 4px 2px !important;
        min-height: 32px !important;
        height: 32px !important;
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        white-space: nowrap !important;
    }

    .item-row {
        border: 1px solid #e2e8f0;
        border-left: 4px solid #94a3b8;
        border-radius: 9px;
        padding: 8px 12px;
        margin-top: 8px;
        margin-bottom: 4px;
        background: #ffffff;
    }
    .item-row-ok {
        border-left-color: #16a34a;
        background: #f8fafc;
    }
    .item-row-restock {
        border-color: #f59e0b;
        border-left: 4px solid #d97706;
        background: #fffbeb;
    }
    .item-row-error {
        border-color: #dc2626;
        border-left: 4px solid #dc2626;
        background: #fef2f2;
    }
    .item-name {
        font-size: 0.96rem;
        font-weight: 700;
        color: #0f172a;
    }
    .item-meta {
        font-size: 0.8rem;
        color: #64748b;
    }
    .hist-card {
        border: 1px solid #e2e8f0;
        border-left: 4px solid #16a34a;
        border-radius: 10px;
        padding: 10px 12px;
        margin-bottom: 8px;
        background: #ffffff;
    }
    .hist-card-err {
        border-left: 4px solid #dc2626;
        background: #fef2f2;
    }
    .hist-head {
        font-weight: 700;
        font-size: 0.95rem;
        color: #0f172a;
    }
    .hist-sub {
        font-size: 0.8rem;
        color: #475569;
        margin-top: 2px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# 2. 資料庫與清點主檔（永利救護車）
# ==========================================
DB_PATH = "yongli_ems_check.db"
VEHICLES = ["永利91", "永利92"]

PAGES = [
    "第一頁：三合一包 & 外科包",
    "第二頁：生理監視器包 & 藥針包",
    "第三頁：車上後艙 & 特殊包",
    "第四頁：每日點班備忘錄",
]

TAB_SHORT_LABELS = ["第1頁", "第2頁", "第3頁", "第4頁", "送出"]

SEED_ITEMS = [
    # --- 第一頁 ---
    ("第一頁：三合一包 & 外科包", "三合一包(左)", "AMBU球", "1組"),
    ("第一頁：三合一包 & 外科包", "三合一包(左)", "自動給氧機", "1台"),
    ("第一頁：三合一包 & 外科包", "三合一包(中)", "氧氣鼻管", "1個"),
    ("第一頁：三合一包 & 外科包", "三合一包(中)", "成人呼吸面罩", "1個"),
    ("第一頁：三合一包 & 外科包", "三合一包(中)", "成人非再呼吸面罩", "1個"),
    ("第一頁：三合一包 & 外科包", "三合一包(中)", "呼吸道用藥", "1組"),
    ("第一頁：三合一包 & 外科包", "三合一包(中)", "氧氣鋼瓶", "1組"),
    ("第一頁：三合一包 & 外科包", "三合一包(中)", "小兒非再呼吸面罩", "1個"),
    ("第一頁：三合一包 & 外科包", "三合一包(中)", "小兒呼吸面罩", "1個"),
    ("第一頁：三合一包 & 外科包", "三合一包(中)", "口咽(100、90、80mm)", "各一個"),
    ("第一頁：三合一包 & 外科包", "三合一包(中)", "鼻咽(不限號數)", "2個"),
    ("第一頁：三合一包 & 外科包", "三合一包(右)", "喉罩呼吸道(3號)", "1組"),
    ("第一頁：三合一包 & 外科包", "三合一包(右)", "喉罩呼吸道(4號)", "1組"),
    ("第一頁：三合一包 & 外科包", "三合一包(右)", "喉罩呼吸道(5號)", "1組"),
    ("第一頁：三合一包 & 外科包", "呼吸道用藥", "氣霧面罩", "1個"),
    ("第一頁：三合一包 & 外科包", "呼吸道用藥", "VENTOLIN", "1瓶"),
    ("第一頁：三合一包 & 外科包", "呼吸道用藥", "20ml 食鹽水", "1瓶"),
    ("第一頁：三合一包 & 外科包", "呼吸道用藥", "BEROTEC吸入器", "1個"),
    ("第一頁：三合一包 & 外科包", "呼吸道用藥", "BEROTEC", "1瓶"),
    ("第一頁：三合一包 & 外科包", "外科小包(左)", "軟式護木", "2個"),
    ("第一頁：三合一包 & 外科包", "外科小包(中)", "3*3紗布", "至少10包"),
    ("第一頁：三合一包 & 外科包", "外科小包(中)", "4*4紗布", "至少10包"),
    ("第一頁：三合一包 & 外科包", "外科小包(中)", "清洗用食鹽水", "2瓶"),
    ("第一頁：三合一包 & 外科包", "外科小包(中)", "三角巾", "3條"),
    ("第一頁：三合一包 & 外科包", "外科小包(中)", "4吋彈性繃帶", "2條"),
    ("第一頁：三合一包 & 外科包", "外科小包(中)", "止血帶", "1條"),
    ("第一頁：三合一包 & 外科包", "外科小包(前)", "骨盆固定帶", "1組"),
    ("第一頁：三合一包 & 外科包", "外科小包(中袋)", "剪刀", "1支"),
    ("第一頁：三合一包 & 外科包", "外科小包(中袋)", "膠帶台/帶", "1台"),
    ("第一頁：三合一包 & 外科包", "外科小包(中袋)", "瞳孔筆", "1支"),
    ("第一頁：三合一包 & 外科包", "外科小包(後)", "半套隔離衣", "2件"),
    ("第一頁：三合一包 & 外科包", "外科小包(右)", "5x8紗布", "1包"),
    # --- 第二頁 ---
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(左)", "體溫計", "1台"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(左)", "血糖包", "1包"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(左)", "ETCO2", "1組"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(左)", "血壓計", "1條"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(左)", "血氧機", "1條"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(中)", "生理監視器", "1台"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(中)", "12LEAD", "1組"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(中)", "藥包", "1包"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(中)", "0.9NS", "1包"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(中)", "D5w", "1包"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(中)", "免針式輸液套", "2包"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(右)", "AED貼片", "2組"),
    ("第二頁：生理監視器包 & 藥針包", "生理監視器包(右)", "剪刀", "1把"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "針筒1cc", "1支"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "針筒3cc", "2支"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "針筒5cc", "2支"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "針筒10cc", "1支"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "針筒50cc", "1支"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "D50", "2支"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "bosmin", "5支"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "atropin", "3支"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "amiodarone", "3支"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "ticagrelor", "2顆"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "transamin", "4支"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "NTG", "1罐"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "aspirin", "3顆"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "100ML食鹽水", "1包"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "免針式輸液套", "1包"),
    ("第二頁：生理監視器包 & 藥針包", "藥包(TP)", "膠帶台", "1個"),
    ("第二頁：生理監視器包 & 藥針包", "針包", "opsite", "4片"),
    ("第二頁：生理監視器包 & 藥針包", "針包", "tonic", "1條"),
    ("第二頁：生理監視器包 & 藥針包", "針包", "酒棉", "12小片"),
    ("第二頁：生理監視器包 & 藥針包", "針包", "廢棄針筒", "1管"),
    ("第二頁：生理監視器包 & 藥針包", "針包", "16號針", "1支"),
    ("第二頁：生理監視器包 & 藥針包", "針包", "18號針", "1支"),
    ("第二頁：生理監視器包 & 藥針包", "針包", "20號針", "3支"),
    ("第二頁：生理監視器包 & 藥針包", "針包", "22號針", "3支"),
    ("第二頁：生理監視器包 & 藥針包", "針包", "24號針", "1支"),
    ("第二頁：生理監視器包 & 藥針包", "血糖包", "血糖機", "1台"),
    ("第二頁：生理監視器包 & 藥針包", "血糖包", "血糖試紙", "1罐(至少5片)"),
    ("第二頁：生理監視器包 & 藥針包", "血糖包", "酒精棉片", "12小片"),
    ("第二頁：生理監視器包 & 藥針包", "血糖包", "廢棄針筒", "1管"),
    ("第二頁：生理監視器包 & 藥針包", "血糖包", "安全採血針", "5支"),
    # --- 第三頁 ---
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "抽吸機", "1台"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "車裝氧大鋼瓶", "1瓶"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "備用大鋼瓶", "1瓶"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "小兒安全帶", "1捲"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "KED", "1組"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "搬運毯", "1組"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "掛氧", "1支"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "膠帶台", "1個"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "椅擔", "1台"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "長背板", "1組"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "抽氣式護木", "1組"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "燒燙傷包", "1包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "生產包", "1包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "插管包", "1包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "小兒包", "1包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "LUCAS包", "1包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 器材", "骨針包", "1包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "清洗用食鹽水", "2罐"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "紗布3*3", "至少10包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "紗布4*4", "至少10包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "紗布5*8", "2包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "止血帶", "3條"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "成人頸圈", "2個"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "兒童頸圈", "1個"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "0.9NS", "1包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "D5w /D10w", "1包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "免針式輸液套", "2包"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "鼻管", "1個"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "MASK", "1個"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "NRM", "1個"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "口罩", "1盒"),
    ("第三頁：車上後艙 & 特殊包", "車上後艙 耗材", "手套(後艙)", "2盒(L*1,M*1)"),
    ("第三頁：車上後艙 & 特殊包", "小兒包", "嬰兒AMBU", "1組"),
    ("第三頁：車上後艙 & 特殊包", "小兒包", "兒童AMBU", "1組"),
    ("第三頁：車上後艙 & 特殊包", "小兒包", "小兒NRM", "1包"),
    ("第三頁：車上後艙 & 特殊包", "小兒包", "小兒MASK", "1包"),
    ("第三頁：車上後艙 & 特殊包", "骨針包", "25mm", "1支"),
    ("第三頁：車上後艙 & 特殊包", "骨針包", "45mm", "1支"),
    ("第三頁：車上後艙 & 特殊包", "骨針包", "電鑽", "1支"),
    ("第三頁：車上後艙 & 特殊包", "骨針包", "10ml 注射液", "2支"),
    ("第三頁：車上後艙 & 特殊包", "LUCAS包", "電池", "1顆"),
    ("第三頁：車上後艙 & 特殊包", "LUCAS包", "短背板", "1片"),
    ("第三頁：車上後艙 & 特殊包", "LUCAS包", "固定帶(公母)", "2組"),
    ("第三頁：車上後艙 & 特殊包", "LUCAS包", "頸帶", "1條"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "葉片", "1片"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "葉片炳", "1個"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "Magill夾", "1支"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "垃圾袋", "1個"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "10cc針筒", "1支"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "tube6.5", "1個"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "tube7.0", "1個"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "tube7.5", "1個"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "tube8.0", "1個"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "EDD", "1顆"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "蛇管", "1包"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "固定帶", "1條"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "口咽", "3個"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "通條", "1條"),
    ("第三頁：車上後艙 & 特殊包", "插管包配置(TP)", "影像式喉頭鏡", "1組"),
    # --- 第四頁 ---
    ("第四頁：每日點班備忘錄", "每日點班備忘錄", "1. 行車紀錄器", "功能正常"),
]


def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            page_name TEXT NOT NULL,
            bag_name TEXT NOT NULL,
            item_name TEXT NOT NULL,
            standard_qty TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS draft_checks (
            check_date TEXT NOT NULL,
            vehicle TEXT NOT NULL,
            item_id INTEGER NOT NULL,
            status TEXT,
            note TEXT DEFAULT '',
            updated_at TEXT NOT NULL,
            PRIMARY KEY (check_date, vehicle, item_id)
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS page_confirmations (
            check_date TEXT NOT NULL,
            vehicle TEXT NOT NULL,
            page_name TEXT NOT NULL,
            confirmed_by_role TEXT NOT NULL,
            confirmed_by_name TEXT NOT NULL,
            confirmed_at TEXT NOT NULL,
            PRIMARY KEY (check_date, vehicle, page_name)
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS inspection_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_code TEXT UNIQUE NOT NULL,
            check_date TEXT NOT NULL,
            vehicle TEXT NOT NULL,
            inspector_role TEXT NOT NULL,
            inspector_name TEXT NOT NULL,
            total_items INTEGER NOT NULL,
            checked_items INTEGER NOT NULL,
            error_count INTEGER NOT NULL,
            restock_count INTEGER NOT NULL,
            summary_note TEXT DEFAULT '',
            submitted_at TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS inspection_details (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            page_name TEXT NOT NULL,
            bag_name TEXT NOT NULL,
            item_name TEXT NOT NULL,
            standard_qty TEXT NOT NULL,
            status TEXT NOT NULL,
            note TEXT DEFAULT '',
            FOREIGN KEY (session_id) REFERENCES inspection_sessions(id)
        )
        """
    )
    cur.execute("SELECT COUNT(*) FROM items")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO items (page_name, bag_name, item_name, standard_qty) VALUES (?, ?, ?, ?)",
            SEED_ITEMS,
        )
    conn.commit()
    conn.close()


def upsert_draft_item(check_date, vehicle, item_id, status=None, note=None):
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        """
        INSERT INTO draft_checks (check_date, vehicle, item_id, status, note, updated_at)
        VALUES (?, ?, ?, ?, COALESCE(?, ''), ?)
        ON CONFLICT(check_date, vehicle, item_id) DO UPDATE SET
            status = COALESCE(?, draft_checks.status),
            note = COALESCE(?, draft_checks.note),
            updated_at = ?
        """,
        (check_date, vehicle, item_id, status, note, now_str, status, note, now_str),
    )
    conn.commit()
    conn.close()


def confirm_page(check_date, vehicle, page_name, role, name):
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        """
        INSERT INTO page_confirmations (check_date, vehicle, page_name, confirmed_by_role, confirmed_by_name, confirmed_at)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(check_date, vehicle, page_name) DO UPDATE SET
            confirmed_by_role = excluded.confirmed_by_role,
            confirmed_by_name = excluded.confirmed_by_name,
            confirmed_at = excluded.confirmed_at
        """,
        (check_date, vehicle, page_name, role, name, now_str),
    )
    conn.commit()
    conn.close()


def load_confirmed_pages(check_date, vehicle):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT page_name FROM page_confirmations WHERE check_date = ? AND vehicle = ?",
        (check_date, vehicle),
    )
    pages = {r[0] for r in cur.fetchall()}
    conn.close()
    return pages


def load_draft_df(check_date, vehicle):
    conn = get_conn()
    df = pd.read_sql_query(
        """
        SELECT
            i.id, i.page_name, i.bag_name, i.item_name, i.standard_qty,
            d.status, d.note, d.updated_at
        FROM items i
        LEFT JOIN draft_checks d
            ON i.id = d.item_id AND d.check_date = ? AND d.vehicle = ?
        ORDER BY i.id ASC
        """,
        conn,
        params=(check_date, vehicle),
    )
    conn.close()
    return df


def clear_draft_and_confirmations(check_date, vehicle):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM draft_checks WHERE check_date = ? AND vehicle = ?", (check_date, vehicle))
    cur.execute("DELETE FROM page_confirmations WHERE check_date = ? AND vehicle = ?", (check_date, vehicle))
    conn.commit()
    conn.close()


def submit_inspection_session(check_date, vehicle, role, name, summary_note=""):
    df = load_draft_df(check_date, vehicle)
    total_items = len(df)
    checked_items = int(df["status"].notna().sum())
    error_count = int((df["status"] == "缺貨異常").sum())
    restock_count = int((df["status"] == "補齊").sum())
    now_dt = datetime.now()
    now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")
    code = f"{vehicle}-{now_dt.strftime('%Y%m%d-%H%M%S')}"

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO inspection_sessions (
            session_code, check_date, vehicle, inspector_role, inspector_name,
            total_items, checked_items, error_count, restock_count, summary_note, submitted_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            code, check_date, vehicle, role, name,
            total_items, checked_items, error_count, restock_count,
            summary_note.strip(), now_str,
        ),
    )
    session_id = cur.lastrowid

    detail_rows = [
        (
            session_id,
            r["page_name"],
            r["bag_name"],
            r["item_name"],
            r["standard_qty"],
            r["status"] if pd.notna(r["status"]) else "未檢點",
            r["note"] if pd.notna(r["note"]) else "",
        )
        for _, r in df.iterrows()
    ]
    cur.executemany(
        """
        INSERT INTO inspection_details (
            session_id, page_name, bag_name, item_name, standard_qty, status, note
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        detail_rows,
    )
    conn.commit()
    conn.close()
    return code, session_id


def query_sessions(start_date, end_date, vehicle, role, name_kw, only_error):
    conn = get_conn()
    sql = """
        SELECT
            id, session_code, check_date, vehicle, inspector_role, inspector_name,
            total_items, checked_items, error_count, restock_count, summary_note, submitted_at
        FROM inspection_sessions
        WHERE check_date BETWEEN ? AND ?
    """
    params = [str(start_date), str(end_date)]
    if vehicle != "全部":
        sql += " AND vehicle = ?"
        params.append(vehicle)
    if role != "全部":
        sql += " AND inspector_role = ?"
        params.append(role)
    if name_kw.strip():
        sql += " AND inspector_name LIKE ?"
        params.append(f"%{name_kw.strip()}%")
    if only_error:
        sql += " AND error_count > 0"
    sql += " ORDER BY id DESC"
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df


def load_session_details(session_id):
    conn = get_conn()
    df = pd.read_sql_query(
        """
        SELECT page_name, bag_name, item_name, standard_qty, status, note
        FROM inspection_details
        WHERE session_id = ?
        ORDER BY id ASC
        """,
        conn,
        params=(int(session_id),),
    )
    conn.close()
    return df


init_db()

# ==========================================
# 3. 簡單登入（警消／志工 + 姓名）
# ==========================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "wizard_step" not in st.session_state:
    st.session_state.wizard_step = 0
if "draft_epoch" not in st.session_state:
    st.session_state.draft_epoch = 0
if "last_submitted_code" not in st.session_state:
    st.session_state.last_submitted_code = None
if "confirm_bypass_page" not in st.session_state:
    st.session_state.confirm_bypass_page = None

if not st.session_state.logged_in:
    st.markdown(
        """
        <div class="top-bar">
            <div>
                <div class="top-title">🚑 永利救護車點班系統</div>
                <div class="top-sub">請選擇身分別並輸入姓名開始交班清點</div>
            </div>
            <div class="badge-veh">永利分隊</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.form("login_form", border=True):
        role = st.radio("身分別", ["警消", "志工"], horizontal=True)
        name = st.text_input("姓名", placeholder="請輸入您的姓名")
        vehicle = st.selectbox("點班車輛", VEHICLES)
        if st.form_submit_button("開始點班", type="primary", use_container_width=True):
            if not name.strip():
                st.error("請輸入姓名！")
            else:
                st.session_state.logged_in = True
                st.session_state.role = role
                st.session_state.name = name.strip()
                st.session_state.vehicle = vehicle
                st.session_state.wizard_step = 0
                st.session_state.confirm_bypass_page = None
                st.rerun()
    st.stop()

# ==========================================
# 4. 頂部列（含直接切車）與主模式切換
# ==========================================
today_str = date.today().strftime("%Y-%m-%d")
vehicle = st.session_state.vehicle
role = st.session_state.role
name = st.session_state.name
epoch = st.session_state.draft_epoch

col_hdr, col_veh, col_out = st.columns([4.2, 1.8, 1.2])
with col_hdr:
    st.markdown(
        f"""
        <div class="top-bar">
            <div>
                <div class="top-title">永利救護車點班｜{today_str}</div>
                <div class="top-sub">{role}：{name}</div>
            </div>
            <div class="badge-veh">{vehicle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_veh:
    picked_veh = st.selectbox(
        "切車",
        VEHICLES,
        index=VEHICLES.index(vehicle),
        label_visibility="collapsed",
    )
    if picked_veh != vehicle:
        st.session_state.vehicle = picked_veh
        st.session_state.wizard_step = 0
        st.session_state.confirm_bypass_page = None
        st.rerun()
with col_out:
    if st.button("登出", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

mode = st.radio(
    "主功能",
    ["點班作業", "歷史紀錄查詢"],
    horizontal=True,
    label_visibility="collapsed",
)

# ==========================================
# 5A. 點班作業（進度條即時同步 + 緊湊小分頁 + 固定展開防跳動）
# ==========================================
if mode == "點班作業":
    if st.session_state.last_submitted_code:
        st.success(f"已送出並封存點班單 **{st.session_state.last_submitted_code}**，當次選取已清空。")
        st.session_state.last_submitted_code = None

    confirmed_pages = load_confirmed_pages(today_str, vehicle)
    df_draft = load_draft_df(today_str, vehicle)

    total_cnt = len(df_draft)
    checked_cnt = int(df_draft["status"].notna().sum())
    err_cnt = int((df_draft["status"] == "缺貨異常").sum())
    rst_cnt = int((df_draft["status"] == "補齊").sum())
    ratio = checked_cnt / total_cnt if total_cnt else 0.0

    st.progress(
        ratio,
        text=f"整體進度：{checked_cnt}/{total_cnt}（{int(ratio * 100)}%）｜已確認 {len(confirmed_pages)}/4 頁｜異常 {err_cnt}｜補齊 {rst_cnt}",
    )

    tab_cols = st.columns(5)
    tab_cols[0].markdown('<span class="mini-tab-marker"></span>', unsafe_allow_html=True)
    for idx, short_lbl in enumerate(TAB_SHORT_LABELS):
        done_mark = "✓" if (idx < 4 and PAGES[idx] in confirmed_pages) else ""
        label = f"{done_mark}{short_lbl}"
        btn_type = "primary" if idx == st.session_state.wizard_step else "secondary"
        if tab_cols[idx].button(label, key=f"tab_{idx}", type=btn_type, use_container_width=True):
            st.session_state.wizard_step = idx
            st.session_state.confirm_bypass_page = None
            st.rerun()

    step = st.session_state.wizard_step

    def render_page_nav_buttons(current_step, current_page, unfilled_cnt, pos_tag):
        if st.session_state.confirm_bypass_page == current_page and unfilled_cnt > 0:
            st.warning(f"本頁還有 **{unfilled_cnt}** 項未檢點，確定仍要標記完成並前往下一頁嗎？")
            c_stay, c_go = st.columns(2)
            if c_stay.button("先補齊", key=f"stay_{pos_tag}_{current_step}", use_container_width=True):
                st.session_state.confirm_bypass_page = None
                st.rerun()
            if c_go.button("仍要確認前往", key=f"go_{pos_tag}_{current_step}", type="primary", use_container_width=True):
                confirm_page(today_str, vehicle, current_page, role, name)
                st.session_state.confirm_bypass_page = None
                st.session_state.wizard_step += 1
                st.rerun()
            return

        c_prev, c_next = st.columns([1, 2])
        with c_prev:
            if current_step > 0 and st.button("上一頁", key=f"prev_{pos_tag}_{current_step}", use_container_width=True):
                st.session_state.confirm_bypass_page = None
                st.session_state.wizard_step -= 1
                st.rerun()
        with c_next:
            next_txt = "確定本頁 → 下一頁" if current_step < 3 else "確定本頁 → 送出"
            if st.button(next_txt, key=f"next_{pos_tag}_{current_step}", type="primary", use_container_width=True):
                if unfilled_cnt > 0:
                    st.session_state.confirm_bypass_page = current_page
                    st.rerun()
                else:
                    confirm_page(today_str, vehicle, current_page, role, name)
                    st.session_state.confirm_bypass_page = None
                    st.session_state.wizard_step += 1
                    st.rerun()

    if step < 4:
        current_page = PAGES[step]
        page_df = df_draft[df_draft["page_name"] == current_page]
        unfilled_cnt = int(page_df["status"].isna().sum())

        st.markdown(f"**{current_page}**")
        render_page_nav_buttons(step, current_page, unfilled_cnt, "top")

        for bag_name, bag_df in page_df.groupby("bag_name", sort=False):
            bag_checked = int(bag_df["status"].notna().sum())
            done_icon = "✅ " if bag_checked == len(bag_df) else ""

            with st.expander(f"{done_icon}{bag_name}（{bag_checked}/{len(bag_df)}）", expanded=True):
                for _, row in bag_df.iterrows():
                    item_id = int(row["id"])
                    curr_status = row["status"] if pd.notna(row["status"]) else None
                    curr_note = row["note"] if pd.notna(row["note"]) else ""

                    if curr_status == "缺貨異常":
                        row_cls = "item-row item-row-error"
                    elif curr_status == "補齊":
                        row_cls = "item-row item-row-restock"
                    elif curr_status == "正常":
                        row_cls = "item-row item-row-ok"
                    else:
                        row_cls = "item-row"

                    st.markdown(
                        f"""
                        <div class="{row_cls}">
                            <div class="item-name">{row['item_name']}</div>
                            <div class="item-meta">標準：{row['standard_qty']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    choice = st.segmented_control(
                        label=f"seg_{item_id}",
                        options=["正常", "補齊", "缺貨異常"],
                        default=curr_status,
                        key=f"seg_{epoch}_{vehicle}_{today_str}_{item_id}",
                        label_visibility="collapsed",
                    )
                    if choice and choice != curr_status:
                        upsert_draft_item(today_str, vehicle, item_id, status=choice)
                        st.rerun()

                    if choice in ("補齊", "缺貨異常") or curr_note:
                        note_key = f"note_{epoch}_{vehicle}_{today_str}_{item_id}"

                        def _on_note_change(iid=item_id, k=note_key):
                            upsert_draft_item(today_str, vehicle, iid, note=st.session_state[k])

                        st.text_input(
                            "異常／補齊備註",
                            value=curr_note,
                            key=note_key,
                            on_change=_on_note_change,
                            placeholder="例：缺 1 組、效期剩 15 天",
                        )

        st.divider()
        render_page_nav_buttons(step, current_page, unfilled_cnt, "bot")

    else:
        st.markdown("**確認並送出點班單**")
        missing_pages = [p for p in PAGES if p not in confirmed_pages]
        if missing_pages:
            st.warning("尚未按「確定」的分頁：" + "、".join(p.split("：")[0] for p in missing_pages))
        if checked_cnt < total_cnt:
            st.info(f"尚有 {total_cnt - checked_cnt} 項未檢點，送出時將以「未檢點」封存。")

        ab_df = df_draft[df_draft["status"].isin(["缺貨異常", "補齊"])]
        if not ab_df.empty:
            st.dataframe(
                ab_df[["bag_name", "item_name", "standard_qty", "status", "note"]],
                use_container_width=True,
                hide_index=True,
            )

        summary_note = st.text_area(
            "交班總結備註（選填）",
            key=f"summary_{epoch}_{vehicle}_{today_str}",
            placeholder="例：已通知承辦人補氧氣鋼瓶",
        )

        c_back, c_sub = st.columns([1, 2])
        with c_back:
            if st.button("返回第 4 頁", use_container_width=True):
                st.session_state.wizard_step = 3
                st.rerun()
        with c_sub:
            if st.button("送出點班紀錄並清空", type="primary", use_container_width=True):
                code, _ = submit_inspection_session(today_str, vehicle, role, name, summary_note)
                clear_draft_and_confirmations(today_str, vehicle)
                st.session_state.draft_epoch += 1
                st.session_state.wizard_step = 0
                st.session_state.confirm_bypass_page = None
                st.session_state.last_submitted_code = code
                st.rerun()

# ==========================================
# 5B. 歷史紀錄查詢（手機卡片摘要 + 明細檢視／匯出）
# ==========================================
else:
    st.markdown("**歷史點班紀錄查詢**")

    f1, f2, f3 = st.columns(3)
    start_d = f1.date_input("開始日期", value=date.today() - timedelta(days=14))
    end_d = f2.date_input("結束日期", value=date.today())
    f_vehicle = f3.selectbox("車輛", ["全部"] + VEHICLES)

    f4, f5, f6 = st.columns([1, 1.5, 1.5])
    f_role = f4.selectbox("身分別", ["全部", "警消", "志工"])
    f_name = f5.text_input("點班人姓名", placeholder="關鍵字")
    with f6:
        st.write("")
        f_only_err = st.checkbox("僅看有異常")

    sessions_df = query_sessions(start_d, end_d, f_vehicle, f_role, f_name, f_only_err)

    if sessions_df.empty:
        st.info("查無符合條件的歷史點班紀錄。")
    else:
        for _, r in sessions_df.iterrows():
            card_cls = "hist-card hist-card-err" if r["error_count"] > 0 else "hist-card"
            flag = f"🔴 異常 {int(r['error_count'])}" if r["error_count"] > 0 else "🟢 無異常"
            st.markdown(
                f"""
                <div class="{card_cls}">
                    <div class="hist-head">{r['session_code']} ｜ {flag}</div>
                    <div class="hist-sub">
                        {r['check_date']} · {r['vehicle']} · {r['inspector_role']} {r['inspector_name']}
                        · 已檢點 {int(r['checked_items'])}/{int(r['total_items'])} · 補齊 {int(r['restock_count'])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        selected_code = st.selectbox("選擇單號查看明細", options=sessions_df["session_code"].tolist())
        sel_row = sessions_df[sessions_df["session_code"] == selected_code].iloc[0]
        detail_df = load_session_details(int(sel_row["id"]))

        if sel_row["summary_note"]:
            st.info(f"交班總結備註：{sel_row['summary_note']}")

        filter_opt = st.radio("明細篩選", ["全部品項", "僅看異常／補齊"], horizontal=True)
        show_df = (
            detail_df[detail_df["status"].isin(["缺貨異常", "補齊"])]
            if filter_opt == "僅看異常／補齊"
            else detail_df
        )

        st.dataframe(
            show_df.rename(
                columns={
                    "page_name": "分頁",
                    "bag_name": "包包位置",
                    "item_name": "品項",
                    "standard_qty": "標準數量",
                    "status": "狀態",
                    "note": "備註",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            label=f"匯出 {selected_code} 明細 (CSV)",
            data=detail_df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"{selected_code}_明細.csv",
            mime="text/csv",
            use_container_width=True,
        )
