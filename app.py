st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif !important;
        color: #0F172A !important;
    }

    .stApp {
        background-color: #F8FAFC !important;
        color: #0F172A !important;
    }

    [data-testid="stSidebar"] {
        background-color: #EEF2F6 !important;
        color: #0F172A !important;
    }

    .hero-banner {
        background: linear-gradient(135deg, #047857 0%, #0284C7 100%);
        padding: 1.4rem 1.2rem;
        border-radius: 16px;
        color: #FFFFFF !important;
        text-align: center;
        margin-bottom: 1rem;
        box-shadow: 0 6px 18px rgba(2, 132, 199, 0.22);
    }

    .hero-banner h1, .hero-banner p {
        color: #FFFFFF !important;
        margin: 0.2rem 0;
    }

    .info-panel {
        background-color: #FFFFFF !important;
        border: 2px solid #0284C7 !important;
        border-radius: 14px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
        color: #0F172A !important;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.06);
    }

    /* خطر عالي: أحمر واضح جداً */
    .risk-high {
        background-color: #FEE2E2 !important;
        border: 1.5px solid #EF4444 !important;
        border-right: 7px solid #DC2626 !important;
        padding: 0.95rem 1.1rem;
        border-radius: 12px;
        margin-bottom: 0.75rem;
        color: #7F1D1D !important;
    }

    /* تنبيه متوسط: برتقالي/أصفر واضح جداً */
    .risk-med {
        background-color: #FEF3C7 !important;
        border: 1.5px solid #F59E0B !important;
        border-right: 7px solid #D97706 !important;
        padding: 0.95rem 1.1rem;
        border-radius: 12px;
        margin-bottom: 0.75rem;
        color: #78350F !important;
    }

    /* وضع آمن: أخضر واضح جداً */
    .risk-safe {
        background-color: #DCFCE7 !important;
        border: 1.5px solid #22C55E !important;
        border-right: 7px solid #16A34A !important;
        padding: 0.95rem 1.1rem;
        border-radius: 12px;
        margin-bottom: 0.75rem;
        color: #14532D !important;
    }

    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        background-color: #047857 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }

    .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        background-color: #065F46 !important;
        color: #FFFFFF !important;
    }
</style>
""", unsafe_allow_html=True)
import streamlit as st
import pandas as pd
import numpy as np
from datetime import date

st.set_page_config(
    page_title="Smart Poultry Predictor | المتابعة الأسبوعية والإنذار المبكر",
    page_icon="🐔",
    layout="wide",
    initial_sidebar_state="expanded"
)

UI_TEXT = {
    "العربية": {
        "title": "🐔 Smart Poultry Predictor",
        "subtitle": "واجهة شاملة لمعلومات الدورة • تسجيل حسب أيام الأسبوع • مقارنة بين الأيام وكشف الخطر مبكراً",
        "lang_label": "🌐 اختر اللغة / Language",
        "farmer_label": "👨‍🌾 اسم الفلاح / المستثمرة",
        "breed_label": "🐓 نوع الدجاج (السلالة)",
        "batch_label": "🏷️ رمز الدورة",
        "chicks_label": "🐣 عدد الكتاكيت الأولي",
        "chick_w_label": "⚖️ وزن الكتكوت عند الوصول (غ)",
        "target_age_label": "🎯 عمر البيع المستهدف (يوم)",
        "target_w_label": "🎯 الوزن المستهدف (كغ)",
        "overview_title": "📌 واجهة المعلومات الشاملة للدورة",
        "week_day_title": "📅 التسجيل اليومي (أيام الأسبوع / عمر القطيع)",
        "weekday_label": "يوم الأسبوع",
        "weekdays": ["السبت", "الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة"],
        "age_label": "عمر القطيع (يوم)",
        "mort_label": "الوفيات اليومية (طير)",
        "feed_label": "العلف المستهلك اليوم (كغ)",
        "weight_label": "متوسط الوزن اليوم (غ)",
        "temp_label": "درجة الحرارة (°م)",
        "hum_label": "الرطوبة (%)",
        "note_label": "ملاحظات اليوم",
        "save_btn": "💾 حفظ بيانات اليوم ومقارنتها بالأيام السابقة",
        "alerts_title": "🚨 مقارنة الأيام وكشف الخطر قبل التفاقم",
        "log_title": "📋 سجل الأيام وملف CSV"
    },
    "Français": {
        "title": "🐔 Smart Poultry Predictor",
        "subtitle": "Vue complète de l'élevage • Saisie par jours de la semaine • Comparaison inter-jours & alerte précoce",
        "lang_label": "🌐 Choisir la langue / Language",
        "farmer_label": "👨‍🌾 Nom de l'éleveur / Ferme",
        "breed_label": "🐓 Type / Souche de poulet",
        "batch_label": "🏷️ Code de la bande",
        "chicks_label": "🐣 Nombre initial de poussins",
        "chick_w_label": "⚖️ Poids poussin J0 (g)",
        "target_age_label": "🎯 Âge cible de vente (jours)",
        "target_w_label": "🎯 Poids cible (kg)",
        "overview_title": "📌 Tableau complet des informations de la bande",
        "week_day_title": "📅 Saisie journalière (Jours de la semaine)",
        "weekday_label": "Jour de la semaine",
        "weekdays": ["Samedi", "Dimanche", "Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"],
        "age_label": "Âge de la bande (jour)",
        "mort_label": "Mortalité du jour (sujets)",
        "feed_label": "Aliment consommé du jour (kg)",
        "weight_label": "Poids moyen du jour (g)",
        "temp_label": "Température (°C)",
        "hum_label": "Humidité (%)",
        "note_label": "Observations du jour",
        "save_btn": "💾 Enregistrer le jour et comparer aux jours précédents",
        "alerts_title": "🚨 Comparaison entre jours et détection des risques",
        "log_title": "📋 Journal des jours et export CSV"
    },
    "English": {
        "title": "🐔 Smart Poultry Predictor",
        "subtitle": "Complete flock overview • Day-of-week logging • Day-to-day comparison & early risk warning",
        "lang_label": "🌐 Select Language / اللغة",
        "farmer_label": "👨‍🌾 Farmer / Farm Name",
        "breed_label": "🐓 Chicken Type / Breed",
        "batch_label": "🏷️ Flock / Batch ID",
        "chicks_label": "🐣 Initial Chicks Count",
        "chick_w_label": "⚖️ Day-0 Chick Weight (g)",
        "target_age_label": "🎯 Target Harvest Age (days)",
        "target_w_label": "🎯 Target Weight (kg)",
        "overview_title": "📌 Complete Flock Information Overview",
        "week_day_title": "📅 Daily Entry (Days of the Week)",
        "weekday_label": "Day of the Week",
        "weekdays": ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        "age_label": "Flock Age (day)",
        "mort_label": "Daily Mortality (birds)",
        "feed_label": "Daily Feed Consumed (kg)",
        "weight_label": "Current Avg Weight (g)",
        "temp_label": "Temperature (°C)",
        "hum_label": "Humidity (%)",
        "note_label": "Daily Notes",
        "save_btn": "💾 Save Day & Compare with Previous Days",
        "alerts_title": "🚨 Day-to-Day Comparison & Early Risk Alerts",
        "log_title": "📋 Daily Log & CSV Export"
    }
}

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif !important;
        background-color: #F3FBF6 !important;
        color: #102A1E !important;
    }

    .stApp {
        background: linear-gradient(180deg, #F1FAF4 0%, #FFFFFF 45%, #F4FAFF 100%) !important;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #E6F7EC 0%, #F7FCF9 100%) !important;
    }

    .hero-banner {
        background: linear-gradient(120deg, #00A86B 0%, #2ECC71 55%, #00B4D8 100%);
        padding: 1.4rem 1.2rem;
        border-radius: 18px;
        color: #FFFFFF !important;
        text-align: center;
        margin-bottom: 1rem;
        box-shadow: 0 8px 22px rgba(0, 168, 107, 0.2);
    }

    .hero-banner h1, .hero-banner p {
        color: #FFFFFF !important;
        margin: 0.2rem 0;
    }

    .info-panel {
        background-color: #FFFFFF;
        border: 1.5px solid #C8E6C9;
        border-radius: 16px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 14px rgba(16, 42, 30, 0.05);
    }

    .risk-high {
        background-color: #FFF0F0;
        border-right: 6px solid #E63946;
        padding: 0.95rem 1.1rem;
        border-radius: 12px;
        margin-bottom: 0.75rem;
        color: #2B0B0E;
    }

    .risk-med {
        background-color: #FFFBEB;
        border-right: 6px solid #F59E0B;
        padding: 0.95rem 1.1rem;
        border-radius: 12px;
        margin-bottom: 0.75rem;
        color: #291D04;
    }

    .risk-safe {
        background-color: #ECFDF5;
        border-right: 6px solid #10B981;
        padding: 0.95rem 1.1rem;
        border-radius: 12px;
        margin-bottom: 0.75rem;
        color: #062E22;
    }

    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(90deg, #00A86B 0%, #0096C7 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)

BREED_CURVES = {
    "Ross 308": {1: 42, 7: 195, 14: 485, 21: 965, 28: 1590, 35: 2295, 42: 2970},
    "Cobb 500": {1: 43, 7: 190, 14: 475, 21: 945, 28: 1560, 35: 2250, 42: 2910},
    "Arbor Acres": {1: 42, 7: 185, 14: 465, 21: 930, 28: 1530, 35: 2210, 42: 2860},
    "محلي / أخرى": {1: 40, 7: 170, 14: 420, 21: 830, 28: 1360, 35: 1950, 42: 2500},
}

def get_breed_weight(breed: str, age: int) -> float:
    curve = BREED_CURVES.get(breed, BREED_CURVES["Ross 308"])
    ages = sorted(curve.keys())
    if age <= ages[0]:
        return float(curve[ages[0]])
    if age >= ages[-1]:
        return float(curve[ages[-1]])
    return float(np.interp(age, ages, [curve[a] for a in ages]))

def compare_days_and_warn(df_sorted: pd.DataFrame, breed: str, initial_chicks: int, lang: str):
    warnings_list = []
    latest = df_sorted.iloc[-1]
    cur_age = int(latest["العمر (يوم)"])
    cur_day_name = str(latest["يوم الأسبوع"])
    cur_mort = int(latest["الوفيات اليومية (طير)"])
    cur_feed = float(latest["علف اليوم (كغ)"])
    cur_w = float(latest["متوسط الوزن (غ)"])
    cur_temp = float(latest["الحرارة (°م)"])
    cur_hum = float(latest["الرطوبة (%)"])
    std_w = get_breed_weight(breed, cur_age)

    if len(df_sorted) >= 2:
        prev = df_sorted.iloc[-2]
        prev_day_name = str(prev["يوم الأسبوع"])
        prev_mort = int(prev["الوفيات اليومية (طير)"])
        prev_feed = float(prev["علف اليوم (كغ)"])
        prev_w = float(prev["متوسط الوزن (غ)"])

        # 1. مقارنة الوفيات بين اليوم الحالي واليوم السابق
        if cur_mort >= max(12, prev_mort * 2) and cur_mort > prev_mort:
            warnings_list.append((
                "high",
                f"قفزة خطيرة في الوفيات: {cur_mort} طير ({cur_day_name} - يوم {cur_age}) مقابل {prev_mort} طير ({prev_day_name})",
                "افحص فوراً التهوية والحرارة وتوزيع القطيع والماء النظيف، واعزل الطيور الخاملة واستشر طبيباً بيطارياً قبل اتساع الخطر."
            ))
        elif cur_mort > prev_mort and cur_mort >= 5:
            warnings_list.append((
                "med",
                f"زيادة في الوفيات مقارنة باليوم السابق ({cur_mort} مقابل {prev_mort} طير)",
                "راقب سلوك القطيع والفرشة والفضلات، وتأكد من عدم وجود تزاحم أو تيارات هواء باردة."
            ))

        # 2. مقارنة استهلاك العلف بين الأيام
        if prev_feed > 0 and cur_feed < prev_feed * 0.85:
            warnings_list.append((
                "med",
                f"تراجع ملحوظ في استهلاك العلف اليومي ({cur_feed:.0f} كغ مقابل {prev_feed:.0f} كغ في اليوم السابق)",
                "تحقق من توفر العلف الطازج، ضغط الماء، درجة الحرارة (ارتفاع الحرارة يقلل الشهية)، أو بداية خمول مرضي."
            ))

        # 3. مقارنة النمو بين الأيام
        if cur_w < prev_w and cur_age > 1:
            warnings_list.append((
                "high",
                f"تراجع متوسط الوزن المسجل مقارنة بالقراءة السابقة ({cur_w:.0f} غ مقابل {prev_w:.0f} غ)",
                "راجع طريقة أخذ العينة (عدد الطيور وتجانسها)، وتأكد من شرب الماء والعلف ومعالجة أي إجهاد أو جفاف مبكراً."
            ))

    # 4. مقارنة الوزن بالمعيار القياسي للسلالة
    if cur_w < std_w * 0.88:
        warnings_list.append((
            "high",
            f"تأخر كبير عن منحنى السلالة ({breed}): الوزن {cur_w:.0f} غ مقابل {std_w:.0f} غ لليوم {cur_age}",
            "راجع كثافة القطيع، ارتفاع المعالف والمشارب، جودة العلف، وحالة الجهاز الهضمي والتنفسي."
        ))
    elif cur_w < std_w * 0.94:
        warnings_list.append((
            "med",
            f"الوزن أقل من معيار السلالة ({breed}) قليلاً ({cur_w:.0f} غ مقابل {std_w:.0f} غ)",
            "حسّن المتابعة اليومية للعلف والماء والتهوية لتفادي تراكم الفارق نحو نهاية الدورة."
        ))

    # 5. مقارنة الحرارة والرطوبة
    if cur_temp > 33.0 and cur_age > 7:
        warnings_list.append((
            "high",
            f"حرارة مرتفعة ({cur_temp:.1f}°م) قد تسبب إجهاداً حرارياً",
            "زيد التهوية أو التبريد تدريجياً ووفّر مياهاً باردة ونظيفة لتقليل خطر النفوق الحراري."
        ))
    if cur_hum > 72.0:
        warnings_list.append((
            "med",
            f"رطوبة مرتفعة ({cur_hum:.0f}%)",
            "حسّن التهوية وقلّب أو بدّل الفرشة الرطبة لتفادي مشاكل التنفس والكوكسيديا."
        ))

    if not warnings_list:
        warnings_list.append((
            "safe",
            "المقارنة بين الأيام مطمئنة ولا يوجد خطر ظاهر حالياً",
            "استمر في التسجيل اليومي لجميع العناصر لمتابعة أي تغير مبكر."
        ))

    return warnings_list

if "weekly_log" not in st.session_state:
    st.session_state.weekly_log = pd.DataFrame(columns=[
        "الفلاح", "السلالة", "رمز الدورة", "التاريخ", "يوم الأسبوع",
        "العمر (يوم)", "الوفيات اليومية (طير)", "الوفيات التراكمية (طير)",
        "الطيور الحية", "علف اليوم (كغ)", "العلف التراكمي (كغ)",
        "متوسط الوزن (غ)", "الحرارة (°م)", "الرطوبة (%)", "ملاحظات اليوم"
    ])

# واجهة البداية: اختيار اللغة والمعلومات الأساسية في القائمة الجانبية + ملخص شامل في الصفحة الرئيسية
with st.sidebar:
    lang = st.selectbox("🌐 اختر اللغة / Language", ["العربية", "Français", "English"])
    t = UI_TEXT[lang]
    st.divider()
    farmer_name = st.text_input(t["farmer_label"], value="أميرة / مزرعة النور")
    breed = st.selectbox(t["breed_label"], list(BREED_CURVES.keys()))
    batch_code = st.text_input(t["batch_label"], value="FLOCK-2026-01")
    initial_chicks = st.number_input(t["chicks_label"], min_value=100, value=10000, step=500)
    chick_weight_g = st.number_input(t["chick_w_label"], min_value=30.0, value=42.0, step=1.0)
    target_age = st.number_input(t["target_age_label"], min_value=30, max_value=60, value=42)
    target_weight_kg = st.number_input(t["target_w_label"], min_value=1.5, max_value=4.0, value=2.5, step=0.1)

t = UI_TEXT[lang]
if lang != "العربية":
    st.markdown("<style>.stApp { direction: ltr; text-align: left; }</style>", unsafe_allow_html=True)

st.markdown(f"""
<div class="hero-banner">
    <h1>{t["title"]}</h1>
    <p>{t["subtitle"]}</p>
</div>
""", unsafe_allow_html=True)

# الواجهة الشاملة التي تجمع جميع المعلومات قبل بدء تسجيل العناصر
df_cur = st.session_state.weekly_log
latest_mort_cum = int(df_cur.sort_values("العمر (يوم)").iloc[-1]["الوفيات التراكمية (طير)"]) if not df_cur.empty else 0
alive_now = max(0, int(initial_chicks) - latest_mort_cum)
last_age_now = int(df_cur.sort_values("العمر (يوم)").iloc[-1]["العمر (يوم)"]) if not df_cur.empty else 0
last_w_now = float(df_cur.sort_values("العمر (يوم)").iloc[-1]["متوسط الوزن (غ)"]) if not df_cur.empty else float(chick_weight_g)
last_feed_cum = float(df_cur.sort_values("العمر (يوم)").iloc[-1]["العلف التراكمي (كغ)"]) if not df_cur.empty else 0.0

st.markdown(f'<div class="info-panel"><h3>{t["overview_title"]}</h3>', unsafe_allow_html=True)
o1, o2, o3, o4 = st.columns(4)
o1.metric(t["farmer_label"], farmer_name)
o2.metric(t["breed_label"], breed)
o3.metric("🐣 الطيور الحية / الأولي", f"{alive_now:,} / {int(initial_chicks):,}")
o4.metric("📅 آخر عمر / وزن", f"يوم {last_age_now} • {last_w_now:.0f} غ")
st.markdown("</div>", unsafe_allow_html=True)

# قسم تسجيل العناصر حسب أيام الأسبوع
st.subheader(t["week_day_title"])
next_age_sug = min(65, last_age_now + 1) if not df_cur.empty else 1
default_weekday_idx = (next_age_sug - 1) % 7

with st.form("weekly_day_form"):
    c1, c2, c3 = st.columns(3)
    selected_weekday = c1.selectbox(t["weekday_label"], t["weekdays"], index=default_weekday_idx)
    age_input = c2.number_input(t["age_label"], min_value=1, max_value=65, value=next_age_sug)
    mort_input = c3.number_input(t["mort_label"], min_value=0, max_value=int(initial_chicks), value=0, step=1)

    c4, c5, c6 = st.columns(3)
    feed_input = c4.number_input(t["feed_label"], min_value=0.0, value=0.0, step=10.0)
    weight_input = c5.number_input(t["weight_label"], min_value=30.0, value=last_w_now, step=10.0)
    temp_input = c6.number_input(t["temp_label"], min_value=10.0, max_value=45.0, value=25.0, step=0.5)

    c7, c8 = st.columns([1, 2])
    hum_input = c7.number_input(t["hum_label"], min_value=20.0, max_value=100.0, value=60.0, step=1.0)
    note_input = c8.text_input(t["note_label"], placeholder="مثال: نفوق، حرارة، تهوية، أو وضع طبيعي")

    submitted = st.form_submit_button(t["save_btn"], use_container_width=True)
    if submitted:
        new_row = pd.DataFrame([{
            "الفلاح": farmer_name,
            "السلالة": breed,
            "رمز الدورة": batch_code,
            "التاريخ": str(date.today()),
            "يوم الأسبوع": selected_weekday,
            "العمر (يوم)": int(age_input),
            "الوفيات اليومية (طير)": int(mort_input),
            "علف اليوم (كغ)": float(feed_input),
            "متوسط الوزن (غ)": float(weight_input),
            "الحرارة (°م)": float(temp_input),
            "الرطوبة (%)": float(hum_input),
            "ملاحظات اليوم": note_input.strip() if note_input.strip() else "—"
        }])
        core_cols = ["الفلاح", "السلالة", "رمز الدورة", "التاريخ", "يوم الأسبوع", "العمر (يوم)", "الوفيات اليومية (طير)", "علف اليوم (كغ)", "متوسط الوزن (غ)", "الحرارة (°م)", "الرطوبة (%)", "ملاحظات اليوم"]
        old_clean = df_cur[core_cols] if not df_cur.empty and set(core_cols).issubset(df_cur.columns) else pd.DataFrame(columns=core_cols)
        merged = pd.concat([old_clean, new_row], ignore_index=True)
        merged = merged.sort_values("العمر (يوم)").drop_duplicates(subset=["العمر (يوم)"], keep="last").reset_index(drop=True)
        merged["الوفيات التراكمية (طير)"] = merged["الوفيات اليومية (طير)"].cumsum()
        merged["الطيور الحية"] = (int(initial_chicks) - merged["الوفيات التراكمية (طير)"]).clip(lower=0)
        merged["العلف التراكمي (كغ)"] = merged["علف اليوم (كغ)"].cumsum()
        st.session_state.weekly_log = merged
        st.rerun()

# قسم المقارنة بين الأيام وكشف الخطر والحلول
st.subheader(t["alerts_title"])
df_after = st.session_state.weekly_log
if df_after.empty:
    st.info("أدخلي أول يوم أعلاه ليبدأ التطبيق بمقارنة الأيام وكشف أي خطر مبكر.")
else:
    df_s = df_after.sort_values("العمر (يوم)").reset_index(drop=True)
    for sev, msg, fix in compare_days_and_warn(df_s, breed, int(initial_chicks), lang):
        cls_name = "risk-high" if sev == "high" else ("risk-med" if sev == "med" else "risk-safe")
        st.markdown(f"""
        <div class="{cls_name}">
            <div style="font-weight:800;">{msg}</div>
            <div style="margin-top:0.25rem;"><b>الحل:</b> {fix}</div>
        </div>
        """, unsafe_allow_html=True)

    # جدول مقارنة سريعة بين الأيام
    st.subheader(t["log_title"])
    st.dataframe(df_s, use_container_width=True)
    st.download_button(
        "📥 تحميل السجل CSV",
        data=df_s.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"{batch_code}_weekly_log.csv",
        mime="text/csv"
    )


