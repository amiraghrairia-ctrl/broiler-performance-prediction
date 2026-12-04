import streamlit as st
import pandas as pd
import numpy as np
from datetime import date

st.set_page_config(
    page_title="Smart Poultry Predictor | المتابعة اليومية والإنذار المبكر",
    page_icon="🐔",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    .main {
        direction: rtl;
        text-align: right;
    }
    .header-box {
        background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 60%, #43A047 100%);
        padding: 1.4rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 1.2rem;
        box-shadow: 0 4px 12px rgba(27, 94, 32, 0.2);
    }
    .header-box h1 {
        color: white !important;
        margin: 0;
        font-size: 1.7rem;
    }
    .header-box p {
        color: #E8F5E9;
        margin-top: 0.35rem;
        font-size: 0.95rem;
    }
    .metric-card {
        background-color: #FFFFFF;
        border-right: 5px solid #2E7D32;
        padding: 0.95rem;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        margin-bottom: 0.7rem;
    }
    .metric-card-warn {
        border-right-color: #EF6C00;
    }
    .metric-card-danger {
        border-right-color: #C62828;
    }
    .metric-title {
        color: #555;
        font-size: 0.85rem;
    }
    .metric-value {
        color: #1B2E1E;
        font-size: 1.4rem;
        font-weight: bold;
    }
    .alert-box {
        background-color: #FFF8E1;
        border-right: 5px solid #F57C00;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 0.8rem;
        color: #1B2E1E;
    }
    .danger-box {
        background-color: #FFEBEE;
        border-right: 5px solid #C62828;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 0.8rem;
        color: #1B2E1E;
    }
    .ok-box {
        background-color: #E8F5E9;
        border-right: 5px solid #2E7D32;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 0.8rem;
        color: #1B2E1E;
    }
    .stTabs [data-baseweb="tab"] {
        font-size: 0.85rem !important;
        padding-left: 8px !important;
        padding-right: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="header-box">
    <h1>🐔 Smart Poultry Predictor</h1>
    <p>متابعة يومية للقطيع والوفيات ونظام إنذار مبكر واقتراح حلول قبل تفاقم المشاكل</p>
</div>
""", unsafe_allow_html=True)

STANDARD_WEIGHTS = {
    1: 42, 7: 195, 14: 480, 21: 960, 28: 1580, 35: 2280, 42: 2950
}

def get_standard_weight(age):
    ages = sorted(STANDARD_WEIGHTS.keys())
    if age <= ages[0]:
        return float(STANDARD_WEIGHTS[ages[0]])
    if age >= ages[-1]:
        return float(STANDARD_WEIGHTS[ages[-1]])
    return float(np.interp(age, ages, [STANDARD_WEIGHTS[a] for a in ages]))

def generate_early_warnings(df_sorted, initial_chicks, chick_weight_g, target_weight_kg):
    alerts = []
    latest = df_sorted.iloc[-1]
    cur_age = int(latest["العمر (يوم)"])
    daily_mort = int(latest["الوفيات اليومية (طير)"])
    cum_mort = int(latest["الوفيات التراكمية (طير)"])
    alive_birds = max(1, initial_chicks - cum_mort)

    daily_mort_rate = (daily_mort / max(1, alive_birds + daily_mort)) * 100
    cum_mort_rate = (cum_mort / max(1, initial_chicks)) * 100

    # 1. فحص الوفيات اليومية والتراكمية
    prev_daily_mort = int(df_sorted.iloc[-2]["الوفيات اليومية (طير)"]) if len(df_sorted) >= 2 else 0
    if daily_mort_rate >= 0.35 or (len(df_sorted) >= 2 and daily_mort >= max(10, prev_daily_mort * 2)):
        alerts.append((
            "danger",
            f"ارتفاع ملحوظ في الوفيات اليومية ({daily_mort} طير / {daily_mort_rate:.2f}% في اليوم {cur_age})",
            "افحص فوراً درجة الحرارة والتهوية وتوزيع الطيور في العنبر، تأكد من توفر الماء النظيف، راقب شكل الفضلات والتنفس، واعزل الحالات الخاملة مع استشارة طبيب بيطري قبل اتساع الحالة."
        ))
    elif cum_mort_rate >= 3.0:
        alerts.append((
            "warn",
            f"النفوق التراكمي بلغ {cum_mort_rate:.2f}% ({cum_mort} طير)",
            "راجع سجل الوفيات اليومية لمعرفة هل المشكلة مستمرة أم مرتبطة بيوم معين، وشدد على النظافة، جودة الفرشة، وبرنامج الوقاية والمتابعة البيطرية."
        ))

    # 2. فحص الوزن مقارنة بالمعيار القياسي
    cur_w_g = float(latest["متوسط الوزن (غ)"])
    std_w_g = get_standard_weight(cur_age)
    diff_pct = ((cur_w_g - std_w_g) / max(1.0, std_w_g)) * 100
    if diff_pct <= -12.0:
        alerts.append((
            "danger",
            f"تأخر واضح في الوزن ({cur_w_g:.0f} غ مقابل {std_w_g:.0f} غ مرجعي، بفارق {diff_pct:.1f}%)",
            "قد يكون هناك نقص في استهلاك العلف أو الماء، أو تزاحم على المعالف/المشارب، أو اضطراب هضمي/تنفسي. افحص ضغط الماء، ارتفاع المعالف، كثافة القطيع، وجودة العلف."
        ))
    elif diff_pct <= -6.0:
        alerts.append((
            "warn",
            f"الوزن أقل من المعيار قليلاً ({cur_w_g:.0f} غ مقابل {std_w_g:.0f} غ، بفارق {diff_pct:.1f}%)",
            "راقب استهلاك العلف اليومي وتوزيع المشارب والمعالف، واضبط حرارة وتهوية العنبر لتفادي تحول التأخر البسيط إلى فجوة كبيرة في نهاية الدورة."
        ))

    # 3. فحص معامل التحويل الغذائي FCR التقريبي
    cum_feed_kg = float(latest["العلف التراكمي (كغ)"])
    weight_gain_kg = max(0.5, (alive_birds * (cur_w_g / 1000.0)) - (initial_chicks * (chick_weight_g / 1000.0)))
    fcr = cum_feed_kg / weight_gain_kg
    if cur_age >= 14 and fcr > 1.85:
        alerts.append((
            "warn",
            f"ارتفاع معامل التحويل الغذائي التقريبي (FCR = {fcr:.2f})",
            "راجع عدم هدر العلف على الأرضية أو الفرشة، تأكد من صلاحية العلف وخلوه من الرطوبة/التكتل، وراقب الحالة الهضمية والفرشة (رطوبة الفرشة تزيد مشاكل التحويل)."
        ))

    # 4. فحص الملاحظات الميدانية المدخلة إن وجدت
    notes = str(latest.get("ملاحظات ميدانية", "")).strip()
    if notes and notes != "—":
        lower_notes = notes.lower()
        if any(k in lower_notes for k in ["إسهال", "اسهال", "حرارة", "حر", "برد", "نهجان", "خمول", "عطس", "رطوبة"]):
            alerts.append((
                "warn",
                f"ملاحظة ميدانية مسجلة في اليوم {cur_age}: {notes}",
                "بما أنكِ سجلتِ ملاحظة ميدانية اليوم، عالج السبب مباشرة قبل أن يظهر أثره في الوزن أو الوفيات (ضبط التهوية/الحرارة، تجفيف الفرشة، أو الفحص البيطري)."
            ))

    if not alerts:
        alerts.append((
            "ok",
            "الوضع العام للقطيع مطمئن حتى الآن",
            "استمري في تسجيل القراءات والوفيات يومياً بدقة للحفاظ على الرقابة المبكرة ومتابعة الوصول إلى الوزن المستهدف."
        ))

    return alerts

if "daily_records" not in st.session_state:
    st.session_state.daily_records = pd.DataFrame(columns=[
        "المزرعة", "رقم الدورة", "التاريخ", "العمر (يوم)",
        "الوفيات اليومية (طير)", "الوفيات التراكمية (طير)", "الطيور الحية",
        "علف اليوم (كغ)", "العلف التراكمي (كغ)", "متوسط الوزن (غ)", "ملاحظات ميدانية"
    ])

with st.sidebar:
    st.header("⚙️ إعدادات الدورة والأسعار")
    farm_name = st.text_input("اسم المزرعة / المستثمرة", value="مزرعة الأمل")
    batch_id = st.text_input("رمز الدورة", value="BATCH-2026-01")
    strain = st.selectbox("السلالة", ["Ross 308", "Cobb 500", "Arbor Acres", "أخرى"])
    initial_chicks = st.number_input("عدد الكتاكيت الأولي", min_value=100, value=10000, step=500)
    chick_weight_g = st.number_input("وزن الكتكوت يوم الوصول (غ)", min_value=30.0, value=42.0, step=1.0)
    target_age = st.number_input("عمر البيع المستهدف (يوم)", min_value=30, max_value=60, value=42)
    target_weight_kg = st.number_input("الوزن المستهدف عند البيع (كغ)", min_value=1.5, max_value=4.0, value=2.5, step=0.1)

    st.divider()
    st.subheader("💰 المعطيات الاقتصادية (دج)")
    chick_price = st.number_input("سعر الكتكوت (دج)", min_value=10.0, value=135.0, step=5.0)
    feed_price_kg = st.number_input("سعر كغ العلف (دج)", min_value=20.0, value=88.0, step=1.0)
    other_costs = st.number_input("تكاليف أخرى (دج)", min_value=0.0, value=180000.0, step=10000.0)
    selling_price_kg = st.number_input("سعر بيع الكغ الحي (دج)", min_value=100.0, value=340.0, step=5.0)

tab1, tab2, tab3 = st.tabs(["📝 إدخال يومي", "🚨 الإنذار والتحليل", "📋 السجل و CSV"])

with tab1:
    st.subheader("➕ تسجيل بيانات اليوم")
    existing_df = st.session_state.daily_records
    next_age = int(existing_df["العمر (يوم)"].max()) + 1 if not existing_df.empty else 1
    prev_cum_mort = int(existing_df.sort_values("العمر (يوم)").iloc[-1]["الوفيات التراكمية (طير)"]) if not existing_df.empty else 0
    prev_cum_feed = float(existing_df.sort_values("العمر (يوم)").iloc[-1]["العلف التراكمي (كغ)"]) if not existing_df.empty else 0.0
    prev_weight = float(existing_df.sort_values("العمر (يوم)").iloc[-1]["متوسط الوزن (غ)"]) if not existing_df.empty else chick_weight_g

    with st.form("daily_entry_form"):
        c1, c2 = st.columns(2)
        age_day = c1.number_input("عمر القطيع (يوم)", min_value=1, max_value=65, value=min(65, next_age))
        daily_mort = c2.number_input("الوفيات اليومية (طير)", min_value=0, max_value=int(initial_chicks), value=0, step=1)

        c3, c4 = st.columns(2)
        daily_feed_kg = c3.number_input("العلف المستهلك اليوم (كغ)", min_value=0.0, value=0.0, step=10.0)
        avg_weight_g = c4.number_input("متوسط الوزن الحالي (غ)", min_value=30.0, value=float(prev_weight), step=10.0)

        field_note = st.text_input("ملاحظات ميدانية (حرارة، تهوية، فرشة، فضلات، خمول...)", placeholder="مثال: ارتفاع حرارة منتصف النهار أو زيادة شرب الماء")

        save_day = st.form_submit_button("💾 حفظ بيانات اليوم وتشغيل الفحص", type="primary", use_container_width=True)
        if save_day:
            new_entry = pd.DataFrame([{
                "المزرعة": farm_name,
                "رقم الدورة": batch_id,
                "التاريخ": str(date.today()),
                "العمر (يوم)": int(age_day),
                "الوفيات اليومية (طير)": int(daily_mort),
                "علف اليوم (كغ)": float(daily_feed_kg),
                "متوسط الوزن (غ)": float(avg_weight_g),
                "ملاحظات ميدانية": field_note.strip() if field_note.strip() else "—"
            }])
            combined = pd.concat([existing_df[["المزرعة", "رقم الدورة", "التاريخ", "العمر (يوم)", "الوفيات اليومية (طير)", "علف اليوم (كغ)", "متوسط الوزن (غ)", "ملاحظات ميدانية"]], new_entry], ignore_index=True)
            combined = combined.sort_values("العمر (يوم)").drop_duplicates(subset=["العمر (يوم)"], keep="last").reset_index(drop=True)
            combined["الوفيات التراكمية (طير)"] = combined["الوفيات اليومية (طير)"].cumsum()
            combined["الطيور الحية"] = (initial_chicks - combined["الوفيات التراكمية (طير)"]).clip(lower=0)
            combined["العلف التراكمي (كغ)"] = combined["علف اليوم (كغ)"].cumsum()
            st.session_state.daily_records = combined
            st.success(f"✅ تم حفظ بيانات اليوم {age_day} وتحديث الحسابات والإنذارات!")

    st.divider()
    col_u1, col_u2 = st.columns(2)
    with col_u1:
        up_file = st.file_uploader("📂 رفع ملف CSV لبيانات يومية", type=["csv"])
        if up_file is not None:
            try:
                st.session_state.daily_records = pd.read_csv(up_file)
                st.success("✅ تم تحميل الملف بنجاح.")
            except Exception as e:
                st.error(f"خطأ في قراءة الملف: {e}")

    with col_u2:
        st.write("تجربة سريعة لأيام متتالية مع ظهور إنذار:")
        if st.button("🚀 تحميل مثال أيام متتالية (1 إلى 10)", use_container_width=True):
            demo = pd.DataFrame([
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "التاريخ": str(date.today()), "العمر (يوم)": 1, "الوفيات اليومية (طير)": 12, "علف اليوم (كغ)": 130.0, "متوسط الوزن (غ)": 45.0, "ملاحظات ميدانية": "—"},
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "التاريخ": str(date.today()), "العمر (يوم)": 3, "الوفيات اليومية (طير)": 10, "علف اليوم (كغ)": 240.0, "متوسط الوزن (غ)": 85.0, "ملاحظات ميدانية": "—"},
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "التاريخ": str(date.today()), "العمر (يوم)": 7, "الوفيات اليومية (طير)": 9, "علف اليوم (كغ)": 490.0, "متوسط الوزن (غ)": 185.0, "ملاحظات ميدانية": "—"},
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "التاريخ": str(date.today()), "العمر (يوم)": 10, "الوفيات اليومية (طير)": 28, "علف اليوم (كغ)": 620.0, "متوسط الوزن (غ)": 270.0, "ملاحظات ميدانية": "حرارة مرتفعة وفرشة رطبة"},
            ])
            demo["الوفيات التراكمية (طير)"] = demo["الوفيات اليومية (طير)"].cumsum()
            demo["الطيور الحية"] = (initial_chicks - demo["الوفيات التراكمية (طير)"]).clip(lower=0)
            demo["العلف التراكمي (كغ)"] = demo["علف اليوم (كغ)"].cumsum()
            st.session_state.daily_records = demo
            st.rerun()

with tab2:
    df = st.session_state.daily_records
    if df.empty:
        st.info("أدخلي بيانات يوم واحد على الأقل من تبويب (إدخال يومي) أو حمّلي المثال التجريبي لتفعيل الإنذار والتحليل.")
    else:
        df_s = df.sort_values("العمر (يوم)").reset_index(drop=True)
        latest = df_s.iloc[-1]
        cur_age = int(latest["العمر (يوم)"])
        daily_mort = int(latest["الوفيات اليومية (طير)"])
        cum_mort = int(latest["الوفيات التراكمية (طير)"])
        alive_birds = max(1, int(latest["الطيور الحية"]))
        cur_w_g = float(latest["متوسط الوزن (غ)"])
        cum_feed_kg = float(latest["العلف التراكمي (كغ)"])
        cum_mort_pct = (cum_mort / max(1, initial_chicks)) * 100

        weight_gain_kg = max(0.5, (alive_birds * (cur_w_g / 1000.0)) - (initial_chicks * (chick_weight_g / 1000.0)))
        fcr = cum_feed_kg / weight_gain_kg

        st.subheader("🚨 نظام الإنذار المبكر والحلول المقترحة")
        for level, title_txt, sol_txt in generate_early_warnings(df_s, initial_chicks, chick_weight_g, target_weight_kg):
            box_cls = "danger-box" if level == "danger" else ("alert-box" if level == "warn" else "ok-box")
            st.markdown(f"""
            <div class="{box_cls}">
                <strong>{title_txt}</strong><br>
                <span><b>الحل المقترح:</b> {sol_txt}</span>
            </div>
            """, unsafe_allow_html=True)

        st.subheader(f"📌 ملخص اليوم {cur_age}")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("الطيور الحية", f"{alive_birds:,}", f"وفيات اليوم: {daily_mort}")
        k2.metric("النفوق التراكمي", f"{cum_mort_pct:.2f}%", f"إجمالي: {cum_mort} طير")
        k3.metric("متوسط الوزن", f"{cur_w_g:.0f} غ", f"المرجع: {get_standard_weight(cur_age):.0f} غ")
        k4.metric("FCR التقريبي", f"{fcr:.2f}", f"علف تراكمي: {cum_feed_kg:,.0f} كغ")

        st.subheader("📉 تطور الوفيات اليومية والوزن")
        c_left, c_right = st.columns(2)
        with c_left:
            st.caption("الوفيات اليومية (طير)")
            st.bar_chart(df_s.set_index("العمر (يوم)")["الوفيات اليومية (طير)"])
        with c_right:
            st.caption("متوسط الوزن الفعلي مقابل المرجعي (غ)")
            w_chart = df_s[["العمر (يوم)", "متوسط الوزن (غ)"]].copy()
            w_chart["المرجعي (غ)"] = w_chart["العمر (يوم)"].apply(get_standard_weight)
            st.line_chart(w_chart.set_index("العمر (يوم)"))

        if len(df_s) >= 2:
            deg = 2 if len(df_s) >= 3 else 1
            pred_w_g = max(cur_w_g, float(np.poly1d(np.polyfit(df_s["العمر (يوم)"], df_s["متوسط الوزن (غ)"], deg))(target_age)))
            pred_f_kg = max(cum_feed_kg, float(np.poly1d(np.polyfit(df_s["العمر (يوم)"], df_s["العلف التراكمي (كغ)"], deg))(target_age)))
            est_final_birds = max(1, int(alive_birds * (1 - 0.0015 * max(0, target_age - cur_age))))
            est_meat_kg = est_final_birds * (pred_w_g / 1000.0)
            total_cost = (initial_chicks * chick_price) + (pred_f_kg * feed_price_kg) + other_costs
            est_margin = (est_meat_kg * selling_price_kg) - total_cost

            st.subheader(f"🔮 تقدير نهاية الدورة (اليوم {target_age})")
            p1, p2, p3 = st.columns(3)
            p1.metric("الوزن المتوقع", f"{pred_w_g/1000:.2f} كغ")
            p2.metric("العلف المتوقع", f"{pred_f_kg:,.0f} كغ")
            p3.metric("الهامش التقديري", f"{est_margin:,.0f} دج")

with tab3:
    st.subheader("📋 السجل اليومي الكامل")
    df_t = st.session_state.daily_records
    if df_t.empty:
        st.info("لا توجد بيانات محفوظة في الجلسة الحالية.")
    else:
        st.dataframe(df_t, use_container_width=True)
        col_b1, col_b2 = st.columns(2)
        col_b1.download_button(
            "📥 تنزيل السجل اليومي CSV",
            data=df_t.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"{batch_id}_daily_log.csv",
            mime="text/csv",
            type="primary",
            use_container_width=True
        )
        if col_b2.button("🗑️ مسح سجل الجلسة", use_container_width=True):
            st.session_state.daily_records = st.session_state.daily_records.iloc[0:0]
            st.rerun()


# تهيئة سجل الجلسة
