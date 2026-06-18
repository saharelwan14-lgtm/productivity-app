import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os

# إعدادات الصفحة الأساسية والتصميم المعتمد
st.set_page_config(page_title="نظام الإنتاجية المطور", layout="wide")

# تطبيق ستايل الألوان المتوافق لضمان ثبات الواجهة والأبعاد
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    h1, h2, h3, h4 { color: #2e7d32; font-family: 'Arial', sans-serif; text-align: right; }
    .stProgress > div > div > div > div { background-color: #4caf50; }
    div[data-testid="stMetricValue"] { color: #2e7d32; font-weight: bold; }
    p { text-align: right; direction: rtl; }
    </style>
""", unsafe_allow_html=True)

st.title("🎯 نظام المتابعة الرقمي المتكامل")
st.write("تم تفعيل الحفظ التلقائي الآمن؛ بياناتك وأسماء عاداتك محفوظة بالكامل.")

# --- نظام إدارة قاعدة البيانات المحلية (JSON) المحمي ضد الأخطاء والصفحات البيضاء ---
DATA_FILE = "database_v2.json"

def load_data():
    # القيم الافتراضية النقية لأول مرة تشغيل
    default_habits = ["استيقاظ 🌄", "صلوات 🕌", "برمجة 💻", "حفظ 📖", "تعلم حر 🚀"]
    days = ["السبت", "الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة"]
    default_habits_state = {
        day: [
            (day in ["السبت", "الإثنين", "الأربعاء", "الجمعة"]), 
            True,                                               
            (day not in ["الخميس", "الجمعة"]),                  
            (day in ["السبت", "الثلاثاء", "الجمعة"]),           
            (day in ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس"]) 
        ] for day in days
    }
    default_tasks = [
        {"المهمة": "مذاكرة الأسبوع الثالث في كورس CS50", "تاريخ الاستحقاق": "2026-06-25", "الأولوية": "عالية 🔥", "الحالة": "قيد التنفيذ"},
        {"المهمة": "حل شيت ميكانيكا (ثالثة ثانوي - درس العزوم)", "تاريخ الاستحقاق": "2026-06-20", "الأولوية": "عالية 🔥", "الحالة": "تمت بنجاح"},
        {"المهمة": "تحديث كود الباكيند ومراجعة أخطاء الـ Terminal", "تاريخ الاستحقاق": "2026-06-19", "الأولوية": "متوسطة ⚡", "الحالة": "تمت بنجاح"},
        {"المهمة": "تطوير وصف خدمات جيج الداتا إنتري على خمسات", "تاريخ الاستحقاق": "2026-06-24", "الأولوية": "منخفضة 💤", "الحالة": "لم تبدأ"}
    ]
    
    # حماية كاملة: لو الملف تالف أو فيه مشكلة فك تشفير، لا تظهر صفحة بيضاء
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content: # التأكد من أن الملف ليس فارغاً
                    return json.loads(content)
        except Exception as e:
            # في حالة حدوث أي خطأ يتم تجاوز الملف التالف تلقائياً لمنع الصفحة البيضاء
            pass
            
    return {
        "custom_habits": default_habits,
        "habits_state": default_habits_state,
        "tasks": default_tasks
    }

def save_data():
    try:
        data_to_save = {
            "custom_habits": st.session_state.custom_habits,
            "habits_state": st.session_state.habits_state,
            "tasks": st.session_state.tasks_df.to_dict(orient="records")
        }
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data_to_save, f, ensure_ascii=False, indent=4)
    except:
        pass

# تحميل وتثبيت البيانات في الذاكرة الحالية
if "db_loaded" not in st.session_state:
    db = load_data()
    st.session_state.custom_habits = db["custom_habits"]
    st.session_state.habits_state = db["habits_state"]
    st.session_state.tasks_df = pd.DataFrame(db["tasks"])
    st.session_state.db_loaded = True

habits = st.session_state.custom_habits
days = ["السبت", "الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة"]

def update_tasks_live():
    if "tasks_editor" in st.session_state and st.session_state.tasks_editor:
        edited_rows = st.session_state.tasks_editor.get("edited_rows", {})
        for row_idx, changes in edited_rows.items():
            if "الحالة" in changes:
                st.session_state.tasks_df.at[row_idx, "الحالة"] = changes["الحالة"]
        save_data()

# تبويبات النظام الأساسية
tab1, tab2 = st.tabs(["📊 لوحة التحكم ومتابع العادات", "📋 مدير المهام والإعدادات"])

# ---------------------------------------------------------
# التبويب الأول: متابع العادات والتحليل
# ---------------------------------------------------------
with tab1:
    st.header("📆 جدول العادات الأسبوعي المطور")
    
    cols_days = st.columns(len(days))
    for i, day in enumerate(days):
        with cols_days[i]:
            st.markdown(f"<h4 style='text-align: center;'>{day}</h4>", unsafe_allow_html=True)
            for h_idx, habit in enumerate(habits):
                current_val = st.session_state.habits_state[day][h_idx]
                new_val = st.checkbox(habit, value=current_val, key=f"chk_{day}_{h_idx}")
                if new_val != current_val:
                    st.session_state.habits_state[day][h_idx] = new_val
                    save_data()
            
            day_completed = sum(st.session_state.habits_state[day])
            day_total = len(habits)
            day_percentage = (day_completed / day_total) * 100 if day_total > 0 else 0
            st.markdown(f"<p style='text-align: center; font-weight: bold; color: #2e7d32;'>إنجاز اليوم: {day_completed}/{day_total}<br>({day_percentage:.0f}%)</p>", unsafe_allow_html=True)
            st.progress(day_completed / day_total if day_total > 0 else 0)

    total_possible_habits = len(habits) * len(days)
    total_completed_habits = sum([sum(v) for v in st.session_state.habits_state.values()])
    total_not_completed = total_possible_habits - total_completed_habits
    progress_percent = (total_completed_habits / total_possible_habits) * 100 if total_possible_habits > 0 else 0

    st.markdown("---")
    st.subheader("📈 إحصائيات الأسبوع العامة")
    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    with metric_col1: st.metric(label="عدد العادات الإجمالي", value=len(habits))
    with metric_col2: st.metric(label="إجمالي العادات المنجزة", value=total_completed_habits)
    with metric_col3: st.metric(label="المتبقي هذا الأسبوع", value=total_not_completed)
    with metric_col4: st.metric(label="نسبة الالتزام الأسبوعية", value=f"{progress_percent:.1f}%")

    st.markdown("---")
    st.subheader("📊 نظام الأسهم ومراقبة الأداء الأسبوعي")
    arrow_cols = st.columns(len(habits))
    
    chart_data = []
    for h_idx, habit in enumerate(habits):
        count = sum([st.session_state.habits_state[day][h_idx] for day in days])
        chart_data.append({"العادة": habit, "الأيام المنجزة": count})
        
        if count >= 4:
            arrow_icon = "🔼 صعود"
            delta_color = "normal"
            delta_val = f"+{count} أيام"
        else:
            arrow_icon = "🔽 هبوط"
            delta_color = "inverse"
            delta_val = f"- {7 - count} أيام"
        with arrow_cols[h_idx]:
            st.metric(label=f"مؤشر {habit}", value=arrow_icon, delta=delta_val, delta_color=delta_color)

    st.markdown("---")
    st.subheader("📊 شريط التحليل الأفقي التفاعلي لكل عادة (Analysis)")
    df_chart = pd.DataFrame(chart_data)
    fig = px.bar(df_chart, x="الأيام المنجزة", y="العادة", orientation='h', color_discrete_sequence=['#4caf50'])
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, xaxis_title="الأيام المنجزة this week", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------
# التبويب الثاني: مدير المهام والإعدادات (موقع الدائرة الحمراء)
# ---------------------------------------------------------
with tab2:
    st.header("📋 جدول إدارة المهام اليومية والمشاريع")
    st.markdown("#### ⚙️ لوحة الإعدادات الذكية وإضافة المهام:")
    
    with st.form("main_config_form", clear_on_submit=False):
        st.markdown("**➕ إضافة مهمة جديدة للجدول:**")
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            new_task_text = st.text_input("وصف المهمة الجديدة:")
        with col2:
            new_task_priority = st.selectbox("الأولوية:", ["عالية 🔥", "متوسطة ⚡", "منخفضة 💤"])
        with col3:
            new_task_date = st.date_input("تاريخ الاستحقاق:")
            
        st.markdown("---")
        st.markdown("**🔄 خيار تغيير أسماء العادات الخمسة الحاليين (اكتب الاسم الجديد هنا وسيتم حفظه فوراً):**")
        h_cols = st.columns(5)
        updated_habits = []
        for i in range(5):
            with h_cols[i]:
                h_name = st.text_input(f"العادة {i+1}:", value=st.session_state.custom_habits[i], key=f"h_edit_{i}")
                updated_habits.append(h_name)
                
        submit_button = st.form_submit_button("حفظ التغييرات وتحديث البيانات بالكامل 💾")
        
        if submit_button:
            st.session_state.custom_habits = updated_habits
            
            if new_task_text:
                new_row = pd.DataFrame([{
                    "المهمة": new_task_text,
                    "تاريخ الاستحقاق": str(new_task_date),
                    "الأولوية": new_task_priority,
                    "الحالة": "لم تبدأ"
                }])
                st.session_state.tasks_df = pd.concat([st.session_state.tasks_df, new_row], ignore_index=True)
            
            save_data()
            st.success("تمت مزامنة البيانات وحفظها بنجاح!")
            st.rerun()

    df_current_tasks = st.session_state.tasks_df
    total_tasks = len(df_current_tasks)
    completed_tasks = len(df_current_tasks[df_current_tasks["الحالة"] == "تمت بنجاح"])
    not_completed_tasks = total_tasks - completed_tasks
    tasks_progress_percent = (completed_tasks / total_tasks) * 100 if total_tasks > 0 else 0

    st.markdown("---")
    t_col1, t_col2, t_col3, t_col4 = st.columns(4)
    with t_col1: st.metric(label="إجمالي المهام (Total Tasks)", value=total_tasks)
    with t_col2: st.metric(label="المهام التي نُفذت (Completed)", value=completed_tasks)
    with t_col3: st.metric(label="المهام المتبقية (Not Completed)", value=not_completed_tasks)
    with t_col4: st.metric(label="النسبة المئوية للمهام", value=f"{tasks_progress_percent:.1f}%")
        
    st.progress(tasks_progress_percent / 100)
    
    st.markdown("---")
    st.markdown("#### 📄 الجدول التفاعلي الخيارات:")
    
    st.data_editor(
        st.session_state.tasks_df,
        column_config={
            "الحالة": st.column_config.SelectboxColumn(
                "الحالة",
                help="اختر حالة المهمة",
                options=["لم تبدأ", "قيد التنفيذ", "تمت بنجاح"],
                required=True,
            )
        },
        use_container_width=True,
        key="tasks_editor",
        on_change=update_tasks_live
    )