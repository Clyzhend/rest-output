import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import base64

st.set_page_config(page_title="🤰ICP妊娠期肝内胆汁淤积症孕期管理路径", page_icon="🤰", layout="wide")
st.title("🤰ICP妊娠期肝内胆汁淤积症孕期临床管理路径（院内版）")

DATA_FILE = "icp_records_path.csv"

def init_data():
    try:
        df = pd.read_csv(DATA_FILE, parse_dates=["记录时间", "下次复查时间"])
    except:
        df = pd.DataFrame(columns=[
            "patient_id", "patient_name",
            "gestational_age", "gravida_para",
            "itch_symptom", "tba_value", "alt_value",
            "risk_level", "fetal_status",
            "next_review_time",
            "suggest_conclusion",
            "记录时间"
        ])
    return df

def save_data(df):
    df.to_csv(DATA_FILE, index=False, encoding="utf-8-sig")

df = init_data()

# 患者基础信息录入板块
st.subheader("📝 孕妇基础信息录入")
col1, col2, col3 = st.columns(3)
with col1:
    patient_id = st.text_input("住院号/门诊号")
    patient_name = st.text_input("孕妇姓名")
with col2:
    # 修复点：min → min_value，max → max_value
    ga_weeks = st.number_input("当前孕周(周)", min_value=12, max_value=42, value=30)
    gp = st.text_input("孕产史（如G2P1）", value="G1P0")
with col3:
    itch_symptom = st.radio("是否存在皮肤瘙痒", ["无", "有（手掌、足底瘙痒为主）"])

# ICP生化指标录入
st.subheader("🧪 实验室指标")
col_a, col_b = st.columns(2)
with col_a:
    tba_value = st.number_input("总胆汁酸TBA(μmol/L)", min_value=0.1, max_value=100.0, value=8.0)
with col_b:
    alt_value = st.number_input("ALT谷丙转氨酶(U/L)", min_value=5, max_value=600, value=30)

# 胎儿情况评估
st.subheader("👶胎儿宫内状况评估")
fetal_status = st.radio("胎心监护及胎动情况", ["正常", "胎动减少", "NST异常"])

# 路径判断逻辑
st.subheader("📋 ICP风险分级与临床处置")
conclusion = ""
# ICP分级标准参考：TBA＜10轻度；10~40中度；＞40重度
if tba_value < 10 and itch_symptom=="无":
    st.success("✅ 暂不符合ICP，常规产检随访")
    conclusion = "总胆汁酸正常，无瘙痒症状，常规产检，4周后复查胆汁酸"
    next_time = datetime.now()+timedelta(weeks=4)
elif 10 <= tba_value <= 40:
    st.warning("⚠️ ICP轻度，予熊去氧胆酸治疗，加强胎动监测")
    conclusion = "轻度ICP，药物治疗，每日自数胎动，1周后复查胆汁酸+肝功能"
    next_time = datetime.now()+timedelta(weeks=1)
else:
    st.error("🚨 ICP重度，胎儿宫内缺氧高风险，密切监护，产科评估终止妊娠时机")
    conclusion = "重度ICP，立即产科专科评估，完善胎心监护，3天内复查生化指标"
    next_time = datetime.now()+timedelta(days=3)

# 胎儿异常叠加判断
if fetal_status != "正常":
    st.error("🚨 胎儿状态异常，紧急产科评估！")
    conclusion = conclusion + " 【重要】胎儿情况异常，立即汇报产科医师"

st.info(f"临床处置结论：{conclusion}")
st.write(f"建议下次复查时间：{next_time.strftime('%Y-%m-%d %H:%M')}")

# 保存记录按钮
if st.button("💾保存本次记录"):
    new_row = pd.DataFrame({
        "patient_id":[patient_id],
        "patient_name":[patient_name],
        "gestational_age":[ga_weeks],
        "gravida_para":[gp],
        "itch_symptom":[itch_symptom],
        "tba_value":[tba_value],
        "alt_value":[alt_value],
        "fetal_status":[fetal_status],
        "next_review_time":[next_time],
        "suggest_conclusion":[conclusion],
        "记录时间":[datetime.now()]
    })
    df = pd.concat([df,new_row],ignore_index=True)
    save_data(df)
    st.success("记录保存成功！")

# 查看历史记录
st.subheader("📖历史监测记录")
st.dataframe(df)

# 导出csv
@st.cache_data
def get_download_link(df):
    csv = df.to_csv(index=False,encoding="utf-8-sig")
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="ICP孕期管理记录.csv">📥导出CSV表格</a>'
    return href
st.markdown(get_download_link(df),unsafe_allow_html=True)
