import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Hotel Dashboard", layout="wide")

df = pd.read_csv("hotel_bookings.csv")

# تنظيف مهم لتجنب مشاكل الرسوم
df = df.dropna(subset=["hotel", "is_canceled", "adr"])

# ======================
# 🎯 TITLE
# ======================
st.title("🏨 Hotel Dashboard")

# ======================
# 📊 KPIs
# ======================
col1, col2, col3 = st.columns(3)

col1.metric("Total Bookings", len(df))
col2.metric("Cancellation Rate", f"{df['is_canceled'].mean()*100:.2f}%")
col3.metric("Avg Revenue (ADR)", f"{df['adr'].mean():.2f}")

st.divider()

# ======================
# 🎛️ FILTERS
# ======================
hotel_filter = st.sidebar.multiselect(
    "Select Hotel Type",
    df["hotel"].unique(),
    default=df["hotel"].unique()
)

df = df[df["hotel"].isin(hotel_filter)]

# ======================
# 📊 1) Cancellation Risk (ألوان أوضح)
# ======================
risk = df.groupby("hotel")["is_canceled"].mean().reset_index()

fig1 = px.bar(
    risk,
    x="hotel",
    y="is_canceled",
    text_auto=".2%",
    color="hotel",
    color_discrete_sequence=["#FF4B4B", "#1F77B4"],  # 🔥 ألوان قوية
    title="⚠️ Cancellation Risk by Hotel"
)

fig1.update_layout(height=500, title_font_size=22)

st.plotly_chart(fig1, use_container_width=True)

st.info(" Insight: الفندق الأعلى إلغاء يحتاج تحسين سياسة الحجز أو الأسعار.")

# ======================
# 📊 2) Monthly Bookings (ألوان واضحة)
# ======================
month_order = ["January","February","March","April","May","June",
               "July","August","September","October","November","December"]

monthly = df["arrival_date_month"].value_counts().reindex(month_order).reset_index()
monthly.columns = ["month", "bookings"]

fig2 = px.line(
    monthly,
    x="month",
    y="bookings",
    markers=True,
    line_shape="spline",
    color_discrete_sequence=["#00C49F"],  # أخضر احترافي
    title="📅 Monthly Booking Trends"
)

fig2.update_layout(height=500, title_font_size=22)

st.plotly_chart(fig2, use_container_width=True)

st.info(" Insight:  الأشهر العالية =  تعني فرصة رفع الأسعار وزيادة الارباح(Dynamic Pricing).")

st.subheader("⚠️ Risky Booking Patterns")

fig = px.box(
    df,
    x="is_canceled",
    y="lead_time",
    color="is_canceled",
    color_discrete_sequence=["#2ECC71", "#E74C3C"],
    title="⚠️ Do Early Bookings Lead to More Cancellations?"
)

fig.update_layout(height=500, title_font_size=20)

st.plotly_chart(fig, use_container_width=True)

st.info("""
Insight:
الحجوزات التي يتم عملها قبل فترة طويلة (Lead Time عالي) غالبًا تكون أكثر عرضة للإلغاء.
هذا يعني أن الحجز المبكر بدون تأكيد قوي مثل دفع مقدم يعتبر خطر على الفندق.
""")

# ======================
# 📊 3) Countries (لو موجودة)
# ======================
if "country" in df.columns:
    top_countries = df["country"].value_counts().nlargest(10).reset_index()
    top_countries.columns = ["country", "bookings"]

    fig3 = px.bar(
        top_countries,
        x="country",
        y="bookings",
        color="bookings",
        color_continuous_scale="Viridis",
        title="🌍 Top Countries Booking Hotels"
    )

    fig3.update_layout(height=500, title_font_size=22)

    st.plotly_chart(fig3, use_container_width=True)

    st.info(" Insight: التركيز على التسويق على الدول الأعلى طلباً.")

# ======================
#  FINAL DECISION SUMMARY
# ======================
st.subheader(" Decision Summary")

st.write("""
📌 **Focus on peak months for revenue increase:**
بعض الأشهر يكون فيها عدد الحجوزات أعلى من غيرها، وهذا يعتبر موسم ذروة.
في هذه الفترة يمكن للفندق رفع الأسعار وزيادة الأرباح بدون التأثير على الطلب.

---

🌍 **Target top countries for marketing:**
هناك دول معينة تأتي منها أغلب الحجوزات.
التركيز على هذه الدول في الإعلانات والعروض يساعد في زيادة عدد العملاء بأقل تكلفة تسويقية.

---

⚠️ **Remove risky booking patterns:**
بعض سلوكيات الحجز مثل الحجز المبكر جدًا أو بدون تأكيد مالي تؤدي إلى إلغاءات كثيرة.
تقليل هذه الأنماط يساعد في تقليل الخسائر وزيادة استقرار الحجوزات.
""")
