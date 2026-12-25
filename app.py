import sqlite3
from datetime import datetime
import pandas as pd
import streamlit as st

# ==========================================
# 1. 頁面設定與手機端樣式微調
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
    .item-card {
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 10px;
        background-color: #ffffff;
    }
    .item-card-error {
        border: 2px solid #dc2626;
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 10px;
        background-color: #fef2f2;
    }
    .item-card-restock {
        border: 1.5px solid #d97706;
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 10px;
        background-color: #fffbeb;
    }
    .item-title {
        font-weight: 700;
        font-size: 1.02rem;
        color: #0f172a;
        margin-bottom: 2px;
    }
    .item-qty {
        font-size: 0.85rem;
        color: #64748b;
        margin-bottom: 6px;
    }
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# 2. 資料庫初始化（完整匯入「永利救護車包包器耗材清點」）
# ==========================================
DB_PATH = "yongli_ems_check.db"

SEED_ITEMS = [
    # --- 第一頁：三合一包 & 呼吸道用藥 & 外科小包 ---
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
    # --- 第二頁：生理監視器包 & 藥包 & 針包 & 血糖包 ---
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
    # --- 第三頁：車上後艙 & 特殊包 ---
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
    # --- 第四頁：每日點班備忘錄 ---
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
        CREATE TABLE IF NOT EXISTS check_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            check_date TEXT NOT NULL,
            vehicle TEXT NOT NULL,
            item_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            note TEXT DEFAULT '',
            inspector_role TEXT NOT NULL,
            inspector_name TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            UNIQUE(check_date, vehicle, item_id)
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


def save_check_status(check_date, vehicle, item_id, status, role, name, note=""):
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        """
        INSERT INTO check_logs (check_date, vehicle, item_id, status, note, inspector_role, inspector_name, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(check_date, vehicle, item_id) DO UPDATE SET
            status=excluded.status,
            note=excluded.note,
            inspector_role=excluded.inspector_role,
            inspector_name=excluded.inspector_name,
            updated_at=excluded.updated_at
        """,
        (check_date, vehicle, item_id, status, note, role, name, now_str),
    )
    conn.commit()
    conn.close()


def load_items_with_status(check_date, vehicle):
    conn = get_conn()
    query = """
        SELECT
            i.id,
            i.page_name,
            i.bag_name,
            i.item_name,
            i.standard_qty,
            l.status,
            l.note,
            l.inspector_role,
            l.inspector_name,
            l.updated_at
        FROM items i
        LEFT JOIN check_logs l
            ON i.id = l.item_id AND l.check_date = ? AND l.vehicle = ?
        ORDER BY i.id ASC
    """
    df = pd.read_sql_query(query, conn, params=(check_date, vehicle))
    conn.close()
    return df


init_db()

# ==========================================
# 3. 簡單登入畫面（只需選取警消/志工＋姓名）
# ==========================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("🚑 永利救護車點班系統")
    st.caption("請先選擇身分別並輸入姓名後開始清點")

    with st.form("login_form", border=True):
        role = st.radio(
            "身分別",
            options=["警消", "志工"],
            horizontal=True,
        )
        name = st.text_input("姓名", placeholder="請輸入您的姓名（例：王小明）")
        vehicle = st.selectbox("點班車輛", ["永利91", "永利92"])
        submitted = st.form_submit_button("開始點班", type="primary", use_container_width=True)

        if submitted:
            if not name.strip():
                st.error("請輸入姓名！")
            else:
                st.session_state.logged_in = True
                st.session_state.role = role
                st.session_state.name = name.strip()
                st.session_state.vehicle = vehicle
                st.rerun()
    st.stop()

# ==========================================
# 4. 登入後主畫面
# ==========================================
today_str = datetime.now().strftime("%Y-%m-%d")

header_l, header_r = st.columns([3, 1])
with header_l:
    st.markdown(f"### 🚑 永利救護車點班（{st.session_state.vehicle}）")
    st.caption(
        f"📅 {today_str} ｜ 登入者：**{st.session_state.name}**（{st.session_state.role}）"
    )
with header_r:
    if st.button("登出", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

df_all = load_items_with_status(today_str, st.session_state.vehicle)
total_cnt = len(df_all)
checked_cnt = df_all["status"].notna().sum()
error_cnt = (df_all["status"] == "缺貨異常").sum()

c1, c2, c3 = st.columns(3)
c1.metric("已清點", f"{checked_cnt}/{total_cnt}")
c2.metric("進度", f"{int(checked_cnt / total_cnt * 100)}%" if total_cnt else "0%")
c3.metric("缺貨異常", int(error_cnt))

st.divider()

# ==========================================
# 5. 分頁與局部刷新 Fragment（避免整頁重跑卡頓）
# ==========================================
page_options = [
    "第一頁：三合一包 & 外科包",
    "第二頁：生理監視器包 & 藥針包",
    "第三頁：車上後艙 & 特殊包",
    "第四頁：每日點班備忘錄",
    "📊 異常總覽與匯出",
]
selected_page = st.selectbox("切換檢點分頁", page_options, label_visibility="collapsed")


@st.fragment
def render_bag_section(bag_name, bag_df, check_date, vehicle, role, name):
    with st.expander(f"🎒 {bag_name}（共 {len(bag_df)} 項）", expanded=True):
        for _, row in bag_df.iterrows():
            item_id = int(row["id"])
            current_status = row["status"] if pd.notna(row["status"]) else None

            if current_status == "缺貨異常":
                card_cls = "item-card-error"
            elif current_status == "補齊":
                card_cls = "item-card-restock"
            else:
                card_cls = "item-card"

            st.markdown(
                f"""
                <div class="{card_cls}">
                    <div class="item-title">{row['item_name']}</div>
                    <div class="item-qty">標準：{row['standard_qty']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            choice = st.segmented_control(
                label=f"status_{item_id}",
                options=["正常", "補齊", "缺貨異常"],
                default=current_status,
                key=f"seg_{vehicle}_{check_date}_{item_id}",
                label_visibility="collapsed",
            )

            if choice and choice != current_status:
                save_check_status(check_date, vehicle, item_id, choice, role, name)
                st.toast(f"已更新：{row['item_name']} → {choice}")
                st.rerun(scope="fragment")


if selected_page == "📊 異常總覽與匯出":
    st.subheader("今日異常／補齊紀錄")
    abnormal_df = df_all[df_all["status"].isin(["缺貨異常", "補齊"])]
    if abnormal_df.empty:
        st.success("目前沒有任何缺貨異常或待補齊紀錄。")
    else:
        st.dataframe(
            abnormal_df[
                ["page_name", "bag_name", "item_name", "standard_qty", "status", "inspector_role", "inspector_name", "updated_at"]
            ].rename(
                columns={
                    "page_name": "分頁",
                    "bag_name": "包包位置",
                    "item_name": "品項",
                    "standard_qty": "標準數量",
                    "status": "狀態",
                    "inspector_role": "身分別",
                    "inspector_name": "點班人",
                    "updated_at": "更新時間",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    csv_data = df_all.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="📥 匯出今日完整點班表 (CSV)",
        data=csv_data,
        file_name=f"永利救護車點班_{st.session_state.vehicle}_{today_str}.csv",
        mime="text/csv",
        use_container_width=True,
    )
else:
    page_df = df_all[df_all["page_name"] == selected_page]
    for bag_name, bag_df in page_df.groupby("bag_name", sort=False):
        render_bag_section(
            bag_name,
            bag_df,
            today_str,
            st.session_state.vehicle,
            st.session_state.role,
            st.session_state.name,
        )
