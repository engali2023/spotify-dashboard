import streamlit as st
import pandas as pd
import plotly.express as px

# اعداد الصفحة
st.set_page_config(page_title="لوحة تحليل بيانات Spotify", page_icon="🎵", layout="wide")
st.title("🎵 تحليل خصائص وتوجهات الأغاني على Spotify")
st.markdown("تم تطوير هذه اللوحة كجزء من التحدي النهائي لمعسكر تحليل البيانات.")

# تحميل البيانات النظيفة باستخدام الذاكرة المؤقتة (Cache)
@st.cache_data
def load_data():
  
    return pd.read_csv('cleaned_dataset.csv')

try:
    df = load_data()
except FileNotFoundError:
    st.error("⚠️ الرجاء التاكد من وجود ملف cleaned_dataset.csv.قم بتنظيف البيانات وحفظها اولا.")
    st.stop()

#القائمة الجانبية (Sidebar) للفلاتر
st.sidebar.header("أدوات التصفية")
if 'track_genre' in df.columns:
    genres = df['track_genre'].dropna().unique().tolist()
    selected_genre = st.sidebar.selectbox("اختر نوع الموسيقى:", ["الكل"] + genres)
    
    #تطبيق الفلتر
    if selected_genre != "الكل":
        filtered_df = df[df['track_genre'] == selected_genre]
    else:
        filtered_df = df
else:
    filtered_df = df

#مؤشرات الاداء KPIs
col1, col2, col3 = st.columns(3)
col1.metric("hجمالي الأغاني", f"{len(filtered_df):,}")

if 'popularity' in filtered_df.columns:
    col2.metric("متوسط الشعبية (Popularity)", f"{filtered_df['popularity'].mean():.1f}/100")

if 'duration_min' in filtered_df.columns:
    col3.metric("متوسط مدة الاغنية", f"{filtered_df['duration_min'].mean():.2f} دقيقة")

st.divider()

# 5. الرسوم البيانية التفاعلية باستخدام Plotly
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.subheader("⚡ العلاقة بين الطاقة والشعبية")
    if 'energy' in filtered_df.columns and 'popularity' in filtered_df.columns:
        # ناخذ عينة من البيانات
        sample_df = filtered_df.head(1000) 
        fig_scatter = px.scatter(
            sample_df, 
            x="energy", 
            y="popularity", 
            color="track_genre" if 'track_genre' in sample_df.columns and selected_genre == "الكل" else None,
            hover_data=['track_name', 'artists'] if 'track_name' in sample_df.columns else None
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    else:
        st.warning("الاعمدة المطلوبة غير متوفرة.")

with row1_col2:
    st.subheader("📊 توزيع الخصائص الصوتية")
    features = ['danceability', 'energy', 'valence', 'acousticness']
    available_features = [f for f in features if f in filtered_df.columns]
    
    if available_features:
        avg_features = filtered_df[available_features].mean().reset_index()
        avg_features.columns = ['الخاصية', 'المتوسط']
        
        fig_bar = px.bar(
            avg_features, 
            x='الخاصية', 
            y='المتوسط', 
            color='الخاصية',
            text_auto='.2f'
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.warning("خصائص الصوت غير متوفرة.")

# 6. جدول عرض البيانات
st.subheader("📋 عينة من البيانات بعد التنظيف")
display_cols = [c for c in ['track_name', 'artists', 'popularity', 'track_genre', 'duration_min'] if c in filtered_df.columns]
st.dataframe(filtered_df[display_cols].head(15), use_container_width=True)

