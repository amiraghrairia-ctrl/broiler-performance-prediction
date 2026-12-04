import streamlit as st
import pandas as pd
import numpy as np
from datetime import date

st.set_page_config(page_title="Smart Poultry Predictor", page_icon="🐔", layout="wide")
st.title("🐔 Smart Poultry Predictor")
st.caption("نظام أولي لمتابعة وتقدير الأداء الإنتاجي والاقتصادي لدجاج اللحم في الجزائر")

if "records" not in st.session_state:
    st.session_state.records = []

with st.sidebar:
    st.header("معلومات الدورة")
    farm = st.text_input("اسم المستثمرة", "مزرعة تجريبية")
    batch = st.text_input("رقم الدورة", "BATCH-001")
    n0 = st.number_input("عدد الكتاكيت عند البداية", 1, value=10000, step=100)
    w0 = st.number_input("وزن الكتكوت عند البداية (غ)", 1.0, value=42.0)
    target_age = st.number_input("عمر التسويق المستهدف (يوم)", 2, value=42)
    target_weight = st.number_input("الوزن المستهدف (كغ/طير)", 0.1, value=2.4)
    chick_price = st.number_input("سعر الكتكوت (دج)", 0.0, value=45.0)
    feed_price = st.number_input("سعر العلف (دج/كغ)", 0.0, value=85.0)
    sale_price = st.number_input("سعر البيع (دج/كغ حي)", 0.0, value=250.0)

st.subheader("إضافة قراءة")
with st.form("record"):
    a, b, c = st.columns(3)
    day = a.number_input("عمر القطيع (يوم)", 1, value=21)
    sample = b.number_input("عدد الطيور في العينة", 1, value=100)
    weight = c.number_input("متوسط الوزن (غ)", 1.0, value=850.0)

    d, e, f = st.columns(3)
    feed = d.number_input("العلف المستهلك التراكمي (كغ)", 0.0, value=14000.0)
    mortality = e.number_input("النفوق التراكمي (طير)", 0, value=150)
    culls = f.number_input("الاستبعاد التراكمي (طير)", 0, value=0)

    g, h = st.columns(2)
    other = g.number_input("التكاليف الأخرى التراكمية (دج)", 0.0, value=50000.0)
    note = h.text_input("ملاحظة")

    save = st.form_submit_button("حفظ القراءة")
    if save:
        if mortality + culls >= n0 or day > target_age:
            st.error("تحقق من عدد النفوق والاستبعاد والعمر.")
        elif st.session_state.records and day <= st.session_state.records[-1]["العمر (يوم)"]:
            st.error("أدخل القراءات بترتيب زمني، بعمر أكبر من القراءة السابقة.")
        else:
            st.session_state.records.append({
                "المزرعة": farm,
                "رقم الدورة": batch,
                "تاريخ التسجيل": str(date.today()),
                "العمر (يوم)": int(day),
                "عدد العينة": int(sample),
                "متوسط الوزن (غ)": float(weight),
                "العلف التراكمي (كغ)": float(feed),
                "النفوق التراكمي": int(mortality),
                "الاستبعاد التراكمي": int(culls),
                "التكاليف الأخرى التراكمية (دج)": float(other),
                "ملاحظة": note
            })
            st.success("تم حفظ القراءة في الجلسة الحالية.")

records = st.session_state.records
if records:
    df = pd.DataFrame(records)
    r = df.iloc[-1]
    alive = int(n0 - r["النفوق التراكمي"] - r["الاستبعاد التراكمي"])
    avg_kg = r["متوسط الوزن (غ)"] / 1000
    gain = alive * avg_kg - n0 * w0 / 1000
    fcr = r["العلف التراكمي (كغ)"] / gain if gain > 0 else np.nan
    mort_pct = r["النفوق التراكمي"] / n0 * 100

    st.divider()
    st.subheader("المؤشرات الحالية")
    x1, x2, x3, x4 = st.columns(4)
    x1.metric("متوسط الوزن", f"{avg_kg:.3f} كغ")
    x2.metric("FCR التقريبي", f"{fcr:.2f}" if np.isfinite(fcr) else "غير متاح")
    x3.metric("النفوق", f"{mort_pct:.2f}%")
    x4.metric("الطيور الحية", f"{alive:,}")

    left = max(0, target_age - int(r["العمر (يوم)"]))
    if len(df) >= 2:
        prev = df.iloc[-2]
        span = r["العمر (يوم)"] - prev["العمر (يوم)"]
        gain_day = (r["متوسط الوزن (غ)"] - prev["متوسط الوزن (غ)"]) / span
        feed_day = (r["العلف التراكمي (كغ)"] - prev["العلف التراكمي (كغ)"]) / span
    else:
        gain_day = r["متوسط الوزن (غ)"] / max(1, r["العمر (يوم)"])
        feed_day = r["العلف التراكمي (كغ)"] / max(1, r["العمر (يوم)"])

    pred_w = max(0, (r["متوسط الوزن (غ)"] + gain_day * left) / 1000)
    pred_feed = max(0, r["العلف التراكمي (كغ)"] + feed_day * left)
    pred_biomass = alive * pred_w
    total_cost = n0 * chick_price + pred_feed * feed_price + r["التكاليف الأخرى التراكمية (دج)"]
    cost_kg = total_cost / pred_biomass if pred_biomass > 0 else np.nan
    revenue = pred_biomass * sale_price
    margin = revenue - total_cost

    st.subheader("تقدير نهاية الدورة — استرشادي")
    p1, p2, p3, p4 = st.columns(4)
    p1.metric("الوزن المتوقع", f"{pred_w:.2f} كغ/طير")
    p2.metric("العلف المتوقع", f"{pred_feed:,.0f} كغ")
    p3.metric("تكلفة الكغ الحي", f"{cost_kg:,.2f} دج" if np.isfinite(cost_kg) else "غير متاح")
    p4.metric("الهامش التقديري", f"{margin:,.0f} دج")

    st.warning("التنبؤ هنا استقراء خطي بسيط من آخر قراءتين، وليس نموذج ذكاء اصطناعي مدرّبًا بعد.")
    if mort_pct > 3:
        st.error("النفوق التراكمي تجاوز 3%: راجعي سجلات النفوق والظروف البيئية واستشيري الطبيب البيطري.")
    if pred_w < target_weight:
        st.warning("الوزن المتوقع أقل من الهدف المدخل: تحققي من عينة الوزن والعلف والماء والحرارة والتهوية.")

    st.subheader("تطور الوزن")
    st.line_chart(df.set_index("العمر (يوم)")[["متوسط الوزن (غ)"]])
    st.subheader("سجل القراءات")
    st.dataframe(df, use_container_width=True)
    st.download_button("تنزيل السجل CSV", df.to_csv(index=False).encode("utf-8-sig"), file_name=f"{batch}.csv", mime="text/csv")
    if st.button("مسح قراءات الجلسة"):
        st.session_state.records = []
        st.rerun()
else:
    st.info("أضيفي أول قراءة أو حمّلي المثال الافتراضي لتجربة الحسابات.")
    if st.button("تحميل مثال افتراضي"):
        st.session_state.records = [
            {"المزرعة": farm, "رقم الدورة": batch, "تاريخ التسجيل": str(date.today()), "العمر (يوم)": 7, "عدد العينة": 100, "متوسط الوزن (غ)": 190.0, "العلف التراكمي (كغ)": 1800.0, "النفوق التراكمي": 35, "الاستبعاد التراكمي": 0, "التكاليف الأخرى التراكمية (دج)": 15000.0, "ملاحظة": "مثال افتراضي"},
            {"المزرعة": farm, "رقم الدورة": batch, "تاريخ التسجيل": str(date.today()), "العمر (يوم)": 14, "عدد العينة": 100, "متوسط الوزن (غ)": 480.0, "العلف التراكمي (كغ)": 6500.0, "النفوق التراكمي": 80, "الاستبعاد التراكمي": 0, "التكاليف الأخرى التراكمية (دج)": 30000.0, "ملاحظة": "مثال افتراضي"},
            {"المزرعة": farm, "رقم الدورة": batch, "تاريخ التسجيل": str(date.today()), "العمر (يوم)": 21, "عدد العينة": 100, "متوسط الوزن (غ)": 850.0, "العلف التراكمي (كغ)": 14000.0, "النفوق التراكمي": 150, "الاستبعاد التراكمي": 0, "التكاليف الأخرى التراكمية (دج)": 50000.0, "ملاحظة": "مثال افتراضي"}
        ]
        st.rerun()
