import streamlit as st
import pandas as pd
import numpy as np
from datetime import date

# إعدادات الصفحة
st.set_page_config(
    page_title="Smart Poultry Predictor | نظام دعم القرار للدواجن",
    page_icon="🐔",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# تنسيق CSS مخصص للألوان والبطاقات والاتجاه من اليمين لليسار
st.markdown("""
<style>
    .main {
        direction: rtl;
        text-align: right;
    }
    .header-box {
        background: linear-gradient(135deg, #1B5E20 0%, #388E3C 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(27, 94, 32, 0.2);
    }
    .header-box h1 {
        color: white !important;
        margin: 0;
        font-size: 1.8rem;
    }
    .header-box p {
        color: #E8F5E9;
        margin-top: 0.4rem;
        font-size: 1rem;
    }
    .metric-card {
        background-color: #FFFFFF;
        border-right: 5px solid #2E7D32;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        margin-bottom: 0.8rem;
    }
    .metric-card-warn {
        border-right-color: #F57C00;
    }
    .metric-card-good {
        border-right-color: #1565C0;
    }
    .metric-title {
        color: #555;
        font-size: 0.85rem;
        margin-bottom: 0.2rem;
    }
    .metric-value {
        color: #1B2E1E;
        font-size: 1.5rem;
        font-weight: bold;
    }
    .stButton>button {
        border-radius: 10px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# الترويسة الملونة
st.markdown("""
<div class="header-box">
    <h1>🐔 Smart Poultry Predictor</h1>
    <p>نظام ذكي لدعم القرار والتنبؤ بالأداء الإنتاجي والاقتصادي لدورات دجاج اللحم في الجزائر</p>
</div>
""", unsafe_allow_html=True)

# منحنى مرجعي قياسي تقريبي (العمر بالأيام : الوزن بالغرام)
STANDARD_WEIGHTS = {
    7: 195, 14: 480, 21: 960, 28: 1580, 35: 2280, 42: 2950
}

def get_standard_weight(age):
    ages = sorted(STANDARD_WEIGHTS.keys())
    if age <= ages[0]:
        return STANDARD_WEIGHTS[ages[0]] * (age / ages[0])
    if age >= ages[-1]:
        return STANDARD_WEIGHTS[ages[-1]]
    return float(np.interp(age, ages, [STANDARD_WEIGHTS[a] for a in ages]))

# تهيئة سجل الجلسة
if "records" not in st.session_state:
    st.session_state.records = pd.DataFrame(columns=[
        "المزرعة", "رقم الدورة", "تاريخ التسجيل", "العمر (يوم)",
        "عدد الطيور في العينة", "متوسط الوزن (غ)", "العلف التراكمي (كغ)", "النفوق التراكمي (طير)"
    ])

# القائمة الجانبية لإعدادات الدورة والأسعار
with st.sidebar:
    st.header("⚙️ إعدادات الدورة والأسعار")
    farm_name = st.text_input("اسم المزرعة / المربي", value="مزرعة الأمل - عنابة")
    batch_id = st.text_input("رمز الدورة", value="BATCH-2026-01")
    strain = st.selectbox("السلالة", ["Ross 308", "Cobb 500", "Arbor Acres", "أخرى"])
    initial_chicks = st.number_input("عدد الكتاكيت الأولي", min_value=100, value=10000, step=500)
    chick_weight_g = st.number_input("وزن الكتكوت يوم الوصول (غ)", min_value=30.0, value=42.0, step=1.0)
    target_age = st.number_input("عمر البيع المستهدف (يوم)", min_value=30, max_value=60, value=42)
    target_weight_kg = st.number_input("الوزن المستهدف عند البيع (كغ)", min_value=1.5, max_value=4.0, value=2.5, step=0.1)
    
    st.divider()
    st.subheader("💰 المعطيات الاقتصادية (دج)")
    chick_price = st.number_input("سعر الكتكوت الواحد (دج)", min_value=10.0, value=135.0, step=5.0)
    feed_price_kg = st.number_input("سعر الكغ الواحد من العلف (دج)", min_value=20.0, value=88.0, step=1.0)
    other_costs = st.number_input("تكاليف أخرى (أدوية، تدفئة، عمالة) دج", min_value=0.0, value=180000.0, step=10000.0)
    selling_price_kg = st.number_input("سعر بيع الكغ الحي المتوقع (دج)", min_value=100.0, value=340.0, step=5.0)

# تقسيم الواجهة إلى 3 تبويبات منظمة
tab1, tab2, tab3 = st.tabs(["📝 إدخال / رفع البيانات", "📊 التحليل والتنبؤ الذكي", "📋 سجل الدورة والتصدير"])

with tab1:
    col_input, col_upload = st.columns([1.2, 1])
    
    with col_input:
        st.subheader("➕ إضافة قراءة دورية جديدة")
        with st.form("add_reading_form"):
            c1, c2 = st.columns(2)
            age_days = c1.number_input("عمر القطيع (يوم)", min_value=1, max_value=65, value=21)
            sample_size = c2.number_input("حجم عينة الوزن (طير)", min_value=10, value=100, step=10)
            
            c3, c4 = st.columns(2)
            avg_weight_g = c3.number_input("متوسط الوزن الحالي (غ)", min_value=40.0, value=920.0, step=10.0)
            cum_feed_kg = c4.number_input("العلف المستهلك التراكمي (كغ)", min_value=0.0, value=14200.0, step=100.0)
            
            cum_mortality = st.number_input("النفوق التراكمي حتى اليوم (طير)", min_value=0, max_value=int(initial_chicks), value=140, step=5)
            
            submitted = st.form_submit_button("💾 حفظ القراءة في السجل", type="primary", use_container_width=True)
            if submitted:
                new_row = pd.DataFrame([{
                    "المزرعة": farm_name,
                    "رقم الدورة": batch_id,
                    "تاريخ التسجيل": str(date.today()),
                    "العمر (يوم)": int(age_days),
                    "عدد الطيور في العينة": int(sample_size),
                    "متوسط الوزن (غ)": float(avg_weight_g),
                    "العلف التراكمي (كغ)": float(cum_feed_kg),
                    "النفوق التراكمي (طير)": int(cum_mortality)
                }])
                st.session_state.records = pd.concat([st.session_state.records, new_row], ignore_index=True)
                st.session_state.records = st.session_state.records.sort_values("العمر (يوم)").reset_index(drop=True)
                st.success(f"✅ تم حفظ قراءة اليوم {age_days} بنجاح!")

    with col_upload:
        st.subheader("📂 رفع ملف CSV أو تحميل مثال")
        uploaded_file = st.file_uploader("ارفع ملف CSV لبيانات دورة سابقة", type=["csv"])
        if uploaded_file is not None:
            try:
                df_up = pd.read_csv(uploaded_file)
                st.session_state.records = df_up
                st.success("✅ تم استيراد البيانات من الملف بنجاح!")
            except Exception as e:
                st.error(f"تعذر قراءة الملف: {e}")
        
        st.info("💡 يمكنك تجربة التطبيق فوراً بتحميل بيانات دورة افتراضية متكاملة:")
        if st.button("🚀 تحميل بيانات دورة تجريبية", use_container_width=True):
            st.session_state.records = pd.DataFrame([
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "تاريخ التسجيل": str(date.today()), "العمر (يوم)": 7, "عدد الطيور في العينة": 100, "متوسط الوزن (غ)": 190.0, "العلف التراكمي (كغ)": 1650.0, "النفوق التراكمي (طير)": 45},
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "تاريخ التسجيل": str(date.today()), "العمر (يوم)": 14, "عدد الطيور في العينة": 100, "متوسط الوزن (غ)": 475.0, "العلف التراكمي (كغ)": 5800.0, "النفوق التراكمي (طير)": 85},
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "تاريخ التسجيل": str(date.today()), "العمر (يوم)": 21, "عدد الطيور في العينة": 100, "متوسط الوزن (غ)": 940.0, "العلف التراكمي (كغ)": 13900.0, "النفوق التراكمي (طير)": 120},
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "تاريخ التسجيل": str(date.today()), "العمر (يوم)": 28, "عدد الطيور في العينة": 100, "متوسط الوزن (غ)": 1550.0, "العلف التراكمي (كغ)": 24800.0, "النفوق التراكمي (طير)": 155},
            ])
            st.rerun()

with tab2:
    df = st.session_state.records
    if df.empty:
        st.warning("⚠️ لا توجد قراءات مسجلة بعد. أضف قراءة من تبويب (إدخال / رفع البيانات) أو اضغط على تحميل بيانات تجريبية.")
    else:
        latest = df.iloc[-1]
        cur_age = int(latest["العمر (يوم)"])
        cur_weight_kg = latest["متوسط الوزن (غ)"] / 1000.0
        alive_birds = max(1, initial_chicks - int(latest["النفوق التراكمي (طير)"]))
        mortality_pct = (latest["النفوق التراكمي (طير)"] / initial_chicks) * 100
        
        total_biomass_kg = alive_birds * cur_weight_kg
        initial_biomass_kg = initial_chicks * (chick_weight_g / 1000.0)
        weight_gain_kg = max(1.0, total_biomass_kg - initial_biomass_kg)
        fcr = latest["العلف التراكمي (كغ)"] / weight_gain_kg
        std_w_g = get_standard_weight(cur_age)
        weight_diff_g = latest["متوسط الوزن (غ)"] - std_w_g

        st.subheader(f"📌 المؤشرات الحالية للقطيع (العمر: {cur_age} يوم | السلالة: {strain})")
        m1, m2, m3, m4 = st.columns(4)
        
        with m1:
            card_class = "metric-card" if weight_diff_g >= -30 else "metric-card metric-card-warn"
            st.markdown(f'<div class="{card_class}"><div class="metric-title">متوسط الوزن الحالي</div><div class="metric-value">{cur_weight_kg:.3f} كغ</div><small>المرجع القياسي: {std_w_g/1000:.3f} كغ</small></div>', unsafe_allow_html=True)
        with m2:
            fcr_class = "metric-card" if fcr <= 1.75 else "metric-card metric-card-warn"
            st.markdown(f'<div class="{fcr_class}"><div class="metric-title">معامل التحويل (FCR)</div><div class="metric-value">{fcr:.2f}</div><small>الهدف: أقل من 1.75</small></div>', unsafe_allow_html=True)
        with m3:
            mort_class = "metric-card" if mortality_pct <= 3.0 else "metric-card metric-card-warn"
            st.markdown(f'<div class="{mort_class}"><div class="metric-title">نسبة النفوق التراكمي</div><div class="metric-value">{mortality_pct:.2f}%</div><small>المتبقي: {alive_birds:,} طير</small></div>', unsafe_allow_html=True)
        with m4:
            adg = (latest["متوسط الوزن (غ)"] - chick_weight_g) / max(1, cur_age)
            st.markdown(f'<div class="metric-card metric-card-good"><div class="metric-title">متوسط الزيادة اليومية (GMQ)</div><div class="metric-value">{adg:.1f} غ/يوم</div><small>منذ بداية الدورة</small></div>', unsafe_allow_html=True)

        # الرسم البياني لمقارنة الوزن الفعلي بالوزن القياسي
        st.subheader("📈 منحنى تطور الوزن مقارنة بالمعيار القياسي للسلالة")
        chart_df = df[["العمر (يوم)", "متوسط الوزن (غ)"]].copy()
        chart_df["الوزن القياسي المرجعي (غ)"] = chart_df["العمر (يوم)"].apply(get_standard_weight)
        chart_df = chart_df.set_index("العمر (يوم)")
        st.line_chart(chart_df, color=["#2E7D32", "#FFA000"])

        # التقدير الاقتصادي والإنتاجي لنهاية الدورة
        st.subheader(f"🔮 التوقعات الإنتاجية والاقتصادية عند عمر {target_age} يوم")
        if len(df) >= 2:
            # انحدار متعدد الحدود من الدرجة الثانية إذا توفرت 3 نقاط فأكثر، وإلا خطي
            deg = 2 if len(df) >= 3 else 1
            poly_w = np.poly1d(np.polyfit(df["العمر (يوم)"], df["متوسط الوزن (غ)"], deg))
            pred_weight_g = max(latest["متوسط الوزن (غ)"], float(poly_w(target_age)))
            
            poly_f = np.poly1d(np.polyfit(df["العمر (يوم)"], df["العلف التراكمي (كغ)"], deg))
            pred_feed_kg = max(latest["العلف التراكمي (كغ)"], float(poly_f(target_age)))
        else:
            daily_g = (latest["متوسط الوزن (غ)"] - chick_weight_g) / max(1, cur_age)
            pred_weight_g = chick_weight_g + daily_g * target_age
            daily_f = latest["العلف التراكمي (كغ)"] / max(1, cur_age)
            pred_feed_kg = daily_f * target_age

        pred_weight_kg = pred_weight_g / 1000.0
        est_final_alive = max(1, int(alive_birds * (1 - 0.001 * max(0, target_age - cur_age))))
        est_total_live_kg = est_final_alive * pred_weight_kg
        
        total_cost = (initial_chicks * chick_price) + (pred_feed_kg * feed_price_kg) + other_costs
        cost_per_kg = total_cost / max(1.0, est_total_live_kg)
        est_revenue = est_total_live_kg * selling_price_kg
        est_margin = est_revenue - total_cost

        e1, e2, e3, e4 = st.columns(4)
        e1.metric("الوزن المتوقع عند البيع", f"{pred_weight_kg:.2f} كغ", f"{pred_weight_kg - target_weight_kg:+.2f} كغ عن الهدف")
        e2.metric("إجمالي العلف المتوقع", f"{pred_feed_kg:,.0f} كغ")
        e3.metric("تكلفة إنتاج الكغ الحي", f"{cost_per_kg:.2f} دج")
        e4.metric("الهامش الربحي التقديري", f"{est_margin:,.0f} دج", "ربح متوقع" if est_margin > 0 else "خسارة متوقعة")

        # توصيات دعم القرار
        if pred_weight_kg < target_weight_kg:
            st.warning(f"⚠️ **تنبيه دعم القرار:** الوزن المتوقع ({pred_weight_kg:.2f} كغ) أقل من الهدف ({target_weight_kg:.2f} كغ). يُنصح بمراجعة جودة العلف، معدل استهلاك الماء، وضبط التهوية ودرجة الحرارة.")
        else:
            st.success(f"✅ **مؤشر إيجابي:** القطيع يسير وفق المنحنى المطلوب لتحقيق الوزن المستهدف ({target_weight_kg:.2f} كغ) بهامش ربح تقديري إيجابي.")

with tab3:
    st.subheader("📋 سجل القراءات المسجلة للدورة")
    if df.empty:
        st.info("الجدول فارغ حالياً.")
    else:
        st.dataframe(df, use_container_width=True)
        c_dl, c_clr = st.columns(2)
        csv_data = df.to_csv(index=False).encode("utf-8-sig")
        c_dl.download_button(
            label="📥 تنزيل السجل بصيغة CSV (متوافق مع Excel)",
            data=csv_data,
            file_name=f"{batch_id}_records.csv",
            mime="text/csv",
            type="primary",
            use_container_width=True
        )
        if c_clr.button("🗑️ مسح جميع قراءات الجلسة", use_container_width=True):
            st.session_state.records = st.session_state.records.iloc[0:0]
            st.rerun()
