import streamlit as st
import pandas as pd
import numpy as np
import urllib.request
import urllib.parse
import json
from datetime import date

st.set_page_config(
    page_title="Smart Poultry Predictor | المتابعة الذكية والإنذار المبكر",
    page_icon="🐔",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ألوان زاهية ومشرقة (خلفية فاتحة، تدرجات أخضر زمردي وبرتقالي مشرق وأزرق سماوي)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif !important;
        background-color: #F4FBF6 !important;
        color: #102A1E !important;
    }

    .stApp {
        background: linear-gradient(180deg, #F2FBF5 0%, #FFFFFF 45%, #F7FBFF 100%) !important;
        direction: rtl;
        text-align: right;
    }

    /* إجبار الحقول والصناديق على ألوان فاتحة وزاهية */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #E8F8EE 0%, #F6FCF8 100%) !important;
        border-left: 2px solid #C8E6C9;
    }

    [data-testid="stForm"], [data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1.5px solid #D4EDDA !important;
        border-radius: 16px !important;
        padding: 1rem !important;
        box-shadow: 0 6px 18px rgba(22, 101, 52, 0.06) !important;
    }

    input, textarea, [data-baseweb="select"] > div, [data-baseweb="input"] > div {
        background-color: #F9FEFA !important;
        color: #102A1E !important;
        border-radius: 10px !important;
        border-color: #B7E4C7 !important;
    }

    .bright-header {
        background: linear-gradient(120deg, #00A86B 0%, #2ECC71 52%, #00B4D8 100%);
        padding: 1.6rem 1.4rem;
        border-radius: 20px;
        color: #FFFFFF !important;
        text-align: center;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 25px rgba(0, 168, 107, 0.22);
    }

    .bright-header h1 {
        color: #FFFFFF !important;
        font-weight: 800;
        font-size: 1.85rem;
        margin: 0;
        text-shadow: 0 2px 6px rgba(0,0,0,0.12);
    }

    .bright-header p {
        color: #FFFFFF !important;
        opacity: 0.96;
        margin-top: 0.45rem;
        font-size: 1rem;
        font-weight: 600;
    }

    .install-banner {
        background: linear-gradient(90deg, #FFF3CD 0%, #E0F7FA 100%);
        border: 1px solid #FFD166;
        border-right: 6px solid #FF8C00;
        border-radius: 14px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 1.1rem;
        color: #1B263B;
        font-size: 0.92rem;
    }

    .alert-danger-card {
        background: linear-gradient(90deg, #FFF5F5 0%, #FFE3E3 100%);
        border: 1px solid #FFA8A8;
        border-right: 6px solid #E63946;
        border-radius: 14px;
        padding: 1rem 1.1rem;
        margin-bottom: 0.85rem;
        color: #2B0B0E;
        box-shadow: 0 4px 12px rgba(230, 57, 70, 0.08);
    }

    .alert-warn-card {
        background: linear-gradient(90deg, #FFFBEB 0%, #FEF3C7 100%);
        border: 1px solid #FCD34D;
        border-right: 6px solid #F59E0B;
        border-radius: 14px;
        padding: 1rem 1.1rem;
        margin-bottom: 0.85rem;
        color: #291D04;
        box-shadow: 0 4px 12px rgba(245, 158, 11, 0.08);
    }

    .alert-ok-card {
        background: linear-gradient(90deg, #ECFDF5 0%, #D1FAE5 100%);
        border: 1px solid #6EE7B7;
        border-right: 6px solid #10B981;
        border-radius: 14px;
        padding: 1rem 1.1rem;
        margin-bottom: 0.85rem;
        color: #062E22;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.08);
    }

    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(90deg, #00A86B 0%, #0096C7 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        padding: 0.55rem 1rem !important;
        box-shadow: 0 4px 12px rgba(0, 150, 199, 0.22) !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #EBF7EF;
        padding: 6px;
        border-radius: 14px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 10px !important;
        font-weight: 700 !important;
        font-size: 0.84rem !important;
        padding: 8px 10px !important;
        color: #1B4332 !important;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #00A86B 0%, #2ECC71 100%) !important;
        color: #FFFFFF !important;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="bright-header">
    <h1>🐔 Smart Poultry Predictor</h1>
    <p>منصة زاهية لمتابعة دجاج اللحم يومياً • رصد الوفيات والمشاكل • إنذار مبكر وحلول فورية</p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="install-banner">
    📲 <b>تثبيت التطبيق على هاتف الفلاح:</b> افتحي القائمة <b>⋮</b> في المتصفح ثم اختاري <b>«إضافة إلى الشاشة الرئيسية» (Add to Home screen)</b> ليصبح التطبيق بأيقونة مستقلة على الهاتف وتصلكِ تنبيهاته الفورية.
</div>
""", unsafe_allow_html=True)

STANDARD_WEIGHTS = {
    1: 42, 7: 195, 14: 480, 21: 960, 28: 1580, 35: 2280, 42: 2950
}

def get_standard_weight(age: int) -> float:
    ages = sorted(STANDARD_WEIGHTS.keys())
    if age <= ages[0]:
        return float(STANDARD_WEIGHTS[ages[0]])
    if age >= ages[-1]:
        return float(STANDARD_WEIGHTS[ages[-1]])
    return float(np.interp(age, ages, [STANDARD_WEIGHTS[a] for a in ages]))

def ideal_temp_by_age(age: int) -> float:
    if age <= 3:
        return 32.5
    elif age <= 7:
        return 30.0
    elif age <= 14:
        return 27.5
    elif age <= 21:
        return 25.0
    elif age <= 28:
        return 22.5
    return 20.5

def send_telegram_alert(bot_token: str, chat_id: str, message_text: str):
    if not bot_token.strip() or not chat_id.strip():
        return False, "لم يتم إدخال رمز البوت أو معرف الدردشة."
    try:
        url = f"https://api.telegram.org/bot{bot_token.strip()}/sendMessage"
        payload = urllib.parse.urlencode({
            "chat_id": chat_id.strip(),
            "text": message_text
        }).encode("utf-8")
        req = urllib.request.Request(url, data=payload, method="POST")
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return bool(data.get("ok")), "تم إرسال الإشعار إلى هاتفكِ عبر Telegram بنجاح!"
    except Exception as exc:
        return False, f"تعذر إرسال الإشعار الخارجي: {exc}"

def evaluate_flock(df_sorted: pd.DataFrame, initial_chicks: int, chick_weight_g: float):
    alerts = []
    latest = df_sorted.iloc[-1]
    cur_age = int(latest["العمر (يوم)"])
    daily_mort = int(latest["الوفيات اليومية (طير)"])
    cum_mort = int(latest["الوفيات التراكمية (طير)"])
    alive_birds = max(1, int(latest["الطيور الحية"]))
    cur_w_g = float(latest["متوسط الوزن (غ)"])
    cum_feed_kg = float(latest["العلف التراكمي (كغ)"])
    temp_c = float(latest.get("الحرارة (°م)", ideal_temp_by_age(cur_age)))
    humidity_pct = float(latest.get("الرطوبة (%)", 60.0))
    notes = str(latest.get("ملاحظات ميدانية", "—")).strip()

    daily_mort_pct = (daily_mort / max(1, alive_birds + daily_mort)) * 100
    cum_mort_pct = (cum_mort / max(1, initial_chicks)) * 100
    prev_daily_mort = int(df_sorted.iloc[-2]["الوفيات اليومية (طير)"]) if len(df_sorted) >= 2 else 0

    # 1. إنذار الوفيات اليومية والتراكمية
    if daily_mort_pct >= 0.35 or (len(df_sorted) >= 2 and daily_mort >= max(10, prev_daily_mort * 2)):
        alerts.append((
            "danger",
            f"ارتفاع خطر في الوفيات اليومية ({daily_mort} طير / {daily_mort_pct:.2f}% في اليوم {cur_age})",
            "افحصي فوراً توزيع الطيور، درجة الحرارة، تجدد الهواء، وتوفر الماء النظيف؛ اعزلي الطيور الخاملة وراقبي الفضلات واستشيري طبيباً بيطارياً فوراً قبل تفاقم النفوق."
        ))
    elif cum_mort_pct >= 3.0:
        alerts.append((
            "warn",
            f"النفوق التراكمي مرتفع ({cum_mort_pct:.2f}% أي {cum_mort} طير)",
            "راجعي تسلسل الوفيات اليومية، حسنّي نظافة المشارب والمعالف، جففي الفرشة الرطبة، وتحققي من البرنامج الصحي والوقائي للقطيع."
        ))

    # 2. إنذار الحرارة والرطوبة
    target_t = ideal_temp_by_age(cur_age)
    if temp_c - target_t >= 3.0:
        alerts.append((
            "danger",
            f"إجهاد حراري محتمل: الحرارة {temp_c:.1f}°م أعلى من المثالية ({target_t:.1f}°م) لعمر {cur_age} يوم",
            "زيدي التهوية تدريجياً، شغّلي مراوح التبريد أو التهوية الدنيا/الانتقالية إن توفرت، وتأكدي من برودة ونظافة مياه الشرب لتفادي تراجع الشهية والنفوق."
        ))
    elif target_t - temp_c >= 3.0:
        alerts.append((
            "warn",
            f"انخفاض حرارة العنبر: الحرارة {temp_c:.1f}°م أقل من المثالية ({target_t:.1f}°م)",
            "ارفعـي التدفئة أو قللـي تيارات الهواء الباردة المباشرة، وراقبي تجمع الطيور تحت الحاضنات لتفادي مشاكل التنفس والبرد."
        ))

    if humidity_pct > 72.0:
        alerts.append((
            "warn",
            f"ارتفاع الرطوبة النسبية ({humidity_pct:.0f}%)",
            "زيدي التهوية لإخراج الرطوبة الزائدة وبدّلي أو قلّبي الفرشة المبللة؛ الرطوبة العالية ترفع خطر الكوكسيديا والأمونيا."
        ))

    # 3. إنذار الوزن والتحويل الغذائي
    std_w_g = get_standard_weight(cur_age)
    w_diff_pct = ((cur_w_g - std_w_g) / max(1.0, std_w_g)) * 100
    if w_diff_pct <= -12.0:
        alerts.append((
            "danger",
            f"تأخر واضح في الوزن ({cur_w_g:.0f} غ مقابل {std_w_g:.0f} غ مرجعي • {w_diff_pct:.1f}%)",
            "تحققي من وصول الماء لكل الطيور، اضبطي ارتفاع المعالف لتقليل الهدر، راجعي كثافة القطيع، وافحصي وجود أي أعراض هضمية أو تنفسية مبكرة."
        ))
    elif w_diff_pct <= -6.0:
        alerts.append((
            "warn",
            f"الوزن أقل من المنحنى القياسي ({cur_w_g:.0f} غ مقابل {std_w_g:.0f} غ • {w_diff_pct:.1f}%)",
            "راقبي استهلاك العلف اليومي وتوزيع المعالف والمشارب وعدّلي التهوية والحرارة لتدارك الفارق مبكراً."
        ))

    weight_gain_kg = max(0.5, (alive_birds * (cur_w_g / 1000.0)) - (initial_chicks * (chick_weight_g / 1000.0)))
    fcr = cum_feed_kg / weight_gain_kg
    if cur_age >= 14 and fcr > 1.85:
        alerts.append((
            "warn",
            f"ارتفاع معامل التحويل الغذائي التقريبي (FCR = {fcr:.2f})",
            "افحصي هدر العلف حول المعالف، تأكدي من سلامة العلف من الرطوبة أو التكتل، وراقبي جودة الفرشة والهضم."
        ))

    if notes and notes != "—":
        alerts.append((
            "warn",
            f"ملاحظة مسجلة في اليوم {cur_age}: {notes}",
            "اتخذي إجراءً وقائياً سريعاً بناءً على هذه الملاحظة قبل أن تؤثر على معدلات النمو أو الوفيات."
        ))

    if not alerts:
        alerts.append((
            "ok",
            "الأداء اليومي ممتاز والقطيع في وضع مستقر",
            "واصلي إدخال البيانات اليومية (الوفيات، العلف، الوزن، والحرارة) للحفاظ على المتابعة الاستباقية."
        ))

    return alerts

if "daily_log" not in st.session_state:
    st.session_state.daily_log = pd.DataFrame(columns=[
        "المزرعة", "رقم الدورة", "التاريخ", "العمر (يوم)",
        "الوفيات اليومية (طير)", "الوفيات التراكمية (طير)", "الطيور الحية",
        "علف اليوم (كغ)", "العلف التراكمي (كغ)", "متوسط الوزن (غ)",
        "الحرارة (°م)", "الرطوبة (%)", "ملاحظات ميدانية"
    ])

with st.sidebar:
    st.header("⚙️ بيانات الدورة والأسعار")
    farm_name = st.text_input("اسم المزرعة / الفلاح", value="مزرعة البركة")
    batch_id = st.text_input("رمز الدورة", value="BATCH-2026-01")
    strain = st.selectbox("السلالة", ["Ross 308", "Cobb 500", "Arbor Acres", "أخرى"])
    initial_chicks = st.number_input("عدد الكتاكيت الأولي", min_value=100, value=10000, step=500)
    chick_weight_g = st.number_input("وزن الكتكوت عند الوصول (غ)", min_value=30.0, value=42.0, step=1.0)
    target_age = st.number_input("عمر التسويق المستهدف (يوم)", min_value=30, max_value=60, value=42)
    target_weight_kg = st.number_input("الوزن المستهدف (كغ)", min_value=1.5, max_value=4.0, value=2.5, step=0.1)

    st.divider()
    st.subheader("💰 الأسعار (دج)")
    chick_price = st.number_input("سعر الكتكوت (دج)", min_value=10.0, value=135.0, step=5.0)
    feed_price_kg = st.number_input("سعر كغ العلف (دج)", min_value=20.0, value=88.0, step=1.0)
    other_costs = st.number_input("تكاليف أخرى (دج)", min_value=0.0, value=180000.0, step=10000.0)
    selling_price_kg = st.number_input("سعر بيع الكغ الحي (دج)", min_value=100.0, value=340.0, step=5.0)

    st.divider()
    st.subheader("🔔 إشعارات خارجية (Telegram)")
    enable_tg = st.checkbox("تفعيل إرسال الإنذارات إلى Telegram", value=False)
    tg_token = st.text_input("Bot Token", type="password", placeholder="123456:ABC-DEF...")
    tg_chat_id = st.text_input("Chat ID", placeholder="987654321")

tab1, tab2, tab3 = st.tabs(["📝 إدخال يومي", "🚨 الإنذارات والحلول", "📋 السجل و CSV"])

with tab1:
    st.subheader("➕ تسجيل بيانات اليوم (بما فيها الوفيات)")
    df_cur = st.session_state.daily_log
    next_age = min(65, int(df_cur["العمر (يوم)"].max()) + 1) if not df_cur.empty else 1
    last_w = float(df_cur.sort_values("العمر (يوم)").iloc[-1]["متوسط الوزن (غ)"]) if not df_cur.empty else chick_weight_g
    sug_temp = ideal_temp_by_age(next_age)

    with st.form("full_daily_form"):
        c1, c2, c3 = st.columns(3)
        age_val = c1.number_input("عمر القطيع (يوم)", min_value=1, max_value=65, value=next_age)
        mort_val = c2.number_input("الوفيات اليومية (طير)", min_value=0, max_value=int(initial_chicks), value=0, step=1)
        feed_val = c3.number_input("العلف المستهلك اليوم (كغ)", min_value=0.0, value=0.0, step=10.0)

        c4, c5, c6 = st.columns(3)
        weight_val = c4.number_input("متوسط الوزن اليوم (غ)", min_value=30.0, value=last_w, step=10.0)
        temp_val = c5.number_input("درجة الحرارة (°م)", min_value=10.0, max_value=45.0, value=float(sug_temp), step=0.5)
        hum_val = c6.number_input("الرطوبة النسبية (%)", min_value=20.0, max_value=100.0, value=60.0, step=1.0)

        note_val = st.text_input("ملاحظات أو أعراض ملاحظة اليوم", placeholder="مثال: نفوق مفاجئ، خمول، إسهال، حرارة عالية، أو كل شيء طبيعي")

        submitted = st.form_submit_button("💾 حفظ اليوم وفحص الإنذارات", use_container_width=True)
        if submitted:
            new_rec = pd.DataFrame([{
                "المزرعة": farm_name,
                "رقم الدورة": batch_id,
                "التاريخ": str(date.today()),
                "العمر (يوم)": int(age_val),
                "الوفيات اليومية (طير)": int(mort_val),
                "علف اليوم (كغ)": float(feed_val),
                "متوسط الوزن (غ)": float(weight_val),
                "الحرارة (°م)": float(temp_val),
                "الرطوبة (%)": float(hum_val),
                "ملاحظات ميدانية": note_val.strip() if note_val.strip() else "—"
            }])
            base_cols = ["المزرعة", "رقم الدورة", "التاريخ", "العمر (يوم)", "الوفيات اليومية (طير)", "علف اليوم (كغ)", "متوسط الوزن (غ)", "الحرارة (°م)", "الرطوبة (%)", "ملاحظات ميدانية"]
            prev_clean = df_cur[base_cols] if not df_cur.empty and set(base_cols).issubset(df_cur.columns) else pd.DataFrame(columns=base_cols)
            merged = pd.concat([prev_clean, new_rec], ignore_index=True)
            merged = merged.sort_values("العمر (يوم)").drop_duplicates(subset=["العمر (يوم)"], keep="last").reset_index(drop=True)
            merged["الوفيات التراكمية (طير)"] = merged["الوفيات اليومية (طير)"].cumsum()
            merged["الطيور الحية"] = (initial_chicks - merged["الوفيات التراكمية (طير)"]).clip(lower=0)
            merged["العلف التراكمي (كغ)"] = merged["علف اليوم (كغ)"].cumsum()
            st.session_state.daily_log = merged

            found_alerts = evaluate_flock(merged, int(initial_chicks), float(chick_weight_g))
            urgent = [a for a in found_alerts if a[0] in ("danger", "warn")]
            if urgent:
                st.toast(f"⚠️ تنبيه: تم رصد {len(urgent)} ملاحظة/مشكلة في اليوم {age_val}!", icon="🚨")
                if enable_tg:
                    txt = f"🐔 إنذار مبكر - {farm_name} ({batch_id}) - اليوم {age_val}:\n" + "\n".join([f"• {x[1]} -> الحل: {x[2]}" for x in urgent])
                    ok, info_msg = send_telegram_alert(tg_token, tg_chat_id, txt)
                    if ok:
                        st.success(info_msg)
                    else:
                        st.warning(info_msg)
            else:
                st.toast(f"✅ تم حفظ بيانات اليوم {age_val} والوضع مطمئن.", icon="✅")
            st.success(f"✅ تم حفظ بيانات اليوم {age_val} بنجاح!")

    st.divider()
    u1, u2 = st.columns(2)
    with u1:
        csv_up = st.file_uploader("📂 رفع ملف CSV لبيانات يومية", type=["csv"])
        if csv_up is not None:
            try:
                st.session_state.daily_log = pd.read_csv(csv_up)
                st.success("✅ تم تحميل ملف البيانات بنجاح.")
            except Exception as e:
                st.error(f"تعذر قراءة الملف: {e}")
    with u2:
        st.write("اختبار سريع مع إنذارات وحلول:")
        if st.button("🚀 تحميل مثال أيام متتالية مع تنبيهات", use_container_width=True):
            demo_df = pd.DataFrame([
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "التاريخ": str(date.today()), "العمر (يوم)": 1, "الوفيات اليومية (طير)": 14, "علف اليوم (كغ)": 135.0, "متوسط الوزن (غ)": 44.0, "الحرارة (°م)": 32.5, "الرطوبة (%)": 58.0, "ملاحظات ميدانية": "—"},
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "التاريخ": str(date.today()), "العمر (يوم)": 7, "الوفيات اليومية (طير)": 11, "علف اليوم (كغ)": 510.0, "متوسط الوزن (غ)": 185.0, "الحرارة (°م)": 30.0, "الرطوبة (%)": 61.0, "ملاحظات ميدانية": "—"},
                {"المزرعة": farm_name, "رقم الدورة": batch_id, "التاريخ": str(date.today()), "العمر (يوم)": 14, "الوفيات اليومية (طير)": 36, "علف اليوم (كغ)": 890.0, "متوسط الوزن (غ)": 410.0, "الحرارة (°م)": 31.5, "الرطوبة (%)": 76.0, "ملاحظات ميدانية": "حرارة مرتفعة وفرشة رطبة"},
            ])
            demo_df["الوفيات التراكمية (طير)"] = demo_df["الوفيات اليومية (طير)"].cumsum()
            demo_df["الطيور الحية"] = (initial_chicks - demo_df["الوفيات التراكمية (طير)"]).clip(lower=0)
            demo_df["العلف التراكمي (كغ)"] = demo_df["علف اليوم (كغ)"].cumsum()
            st.session_state.daily_log = demo_df
            st.rerun()

with tab2:
    df_a = st.session_state.daily_log
    if df_a.empty:
        st.info("أدخلي بيانات يوم واحد على الأقل من تبويب (إدخال يومي) أو حمّلي المثال التجريبي لعرض الإنذارات والحلول.")
    else:
        df_s = df_a.sort_values("العمر (يوم)").reset_index(drop=True)
        latest = df_s.iloc[-1]
        cur_age = int(latest["العمر (يوم)"])
        daily_mort = int(latest["الوفيات اليومية (طير)"])
        cum_mort = int(latest["الوفيات التراكمية (طير)"])
        alive_birds = max(1, int(latest["الطيور الحية"]))
        cur_w_g = float(latest["متوسط الوزن (غ)"])
        cum_feed_kg = float(latest["العلف التراكمي (كغ)"])
        cum_mort_pct = (cum_mort / max(1, initial_chicks)) * 100
        gain_kg = max(0.5, (alive_birds * (cur_w_g / 1000.0)) - (initial_chicks * (chick_weight_g / 1000.0)))
        fcr = cum_feed_kg / gain_kg

        st.subheader("🚨 إشعارات الإنذار المبكر والحلول المقترحة")
        for kind, heading, solution in evaluate_flock(df_s, int(initial_chicks), float(chick_weight_g)):
            css_cls = "alert-danger-card" if kind == "danger" else ("alert-warn-card" if kind == "warn" else "alert-ok-card")
            st.markdown(f"""
            <div class="{css_cls}">
                <div style="font-weight:800; font-size:1rem; margin-bottom:0.35rem;">{heading}</div>
                <div style="font-size:0.93rem;"><b>💡 الحل المقترح قبل التفاقم:</b> {solution}</div>
            </div>
            """, unsafe_allow_html=True)

        st.subheader(f"📊 مؤشرات اليوم {cur_age} ({strain})")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("الطيور الحية", f"{alive_birds:,}", f"وفيات اليوم: {daily_mort}")
        m2.metric("النفوق التراكمي", f"{cum_mort_pct:.2f}%", f"إجمالي الوفيات: {cum_mort}")
        m3.metric("متوسط الوزن", f"{cur_w_g:.0f} غ", f"المرجع: {get_standard_weight(cur_age):.0f} غ")
        m4.metric("FCR التقريبي", f"{fcr:.2f}", f"علف تراكمي: {cum_feed_kg:,.0f} كغ")

        st.subheader("📈 الرسوم البيانية اليومية")
        g1, g2 = st.columns(2)
        with g1:
            st.caption("الوفيات اليومية (طير)")
            st.bar_chart(df_s.set_index("العمر (يوم)")["الوفيات اليومية (طير)"], color="#E63946")
        with g2:
            st.caption("الوزن الفعلي مقابل المرجعي (غ)")
            w_df = df_s[["العمر (يوم)", "متوسط الوزن (غ)"]].copy()
            w_df["الوزن القياسي (غ)"] = w_df["العمر (يوم)"].apply(get_standard_weight)
            st.line_chart(w_df.set_index("العمر (يوم)"), color=["#00A86B", "#FF9F1C"])

        if len(df_s) >= 2:
            deg = 2 if len(df_s) >= 3 else 1
            pred_w_g = max(cur_w_g, float(np.poly1d(np.polyfit(df_s["العمر (يوم)"], df_s["متوسط الوزن (غ)"], deg))(target_age)))
            pred_f_kg = max(cum_feed_kg, float(np.poly1d(np.polyfit(df_s["العمر (يوم)"], df_s["العلف التراكمي (كغ)"], deg))(target_age)))
            est_birds = max(1, int(alive_birds * (1 - 0.0015 * max(0, target_age - cur_age))))
            est_meat_kg = est_birds * (pred_w_g / 1000.0)
            total_cost = (initial_chicks * chick_price) + (pred_f_kg * feed_price_kg) + other_costs
            margin = (est_meat_kg * selling_price_kg) - total_cost

            st.subheader(f"💰 التقدير الاقتصادي عند عمر {target_age} يوم")
            e1, e2, e3 = st.columns(3)
            e1.metric("الوزن المتوقع", f"{pred_w_g/1000:.2f} كغ")
            e2.metric("العلف المتوقع", f"{pred_f_kg:,.0f} كغ")
            e3.metric("الهامش الربحي التقديري", f"{margin:,.0f} دج")

with tab3:
    st.subheader("📋 سجل المتابعة اليومية")
    df_out = st.session_state.daily_log
    if df_out.empty:
        st.info("لا توجد قراءات مسجلة في الجلسة الحالية.")
    else:
        st.dataframe(df_out, use_container_width=True)
        b1, b2 = st.columns(2)
        b1.download_button(
            "📥 تنزيل السجل بصيغة CSV",
            data=df_out.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"{batch_id}_full_daily_log.csv",
            mime="text/csv",
            use_container_width=True
        )
        if b2.button("🗑️ مسح سجل الجلسة", use_container_width=True):
            st.session_state.daily_log = st.session_state.daily_log.iloc[0:0]
            st.rerun()

