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
        "save_btn
