import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide", page_title="💣 Sales & Marketing Intelligence")

st.title("💣 Sales & Marketing Intelligence Dashboard")

# ======================
# DATA (Embedded)
# ======================
df = pd.read_excel(r'C:\Users\Rana\Downloads\01KP0QV49HDWJ95AFDJB4TGREB (1).xlsx')



df["Date"] = pd.to_datetime(df["Date"])
df["Month"] = df["Date"].dt.month_name()

# ======================
# FEATURE ENGINEERING
# ======================
df["ROI"] = df["Revenue"] / df["Ad Spend"]
df["Conv Rate"] = df["Conversions"] / df["Ad Spend"]

# ======================
# SIDEBAR
# ======================
st.sidebar.header("🔎 Filters")

channel = st.sidebar.multiselect("Channel", df["Channel"].unique(), default=df["Channel"].unique())
product = st.sidebar.multiselect("Product", df["Product Category"].unique(), default=df["Product Category"].unique())

df = df[df["Channel"].isin(channel)]
df = df[df["Product Category"].isin(product)]

# ======================
# KPIs
# ======================
total_rev = df["Revenue"].sum()
total_spend = df["Ad Spend"].sum()
roi = total_rev / total_spend if total_spend != 0 else 0
avg_order = df["Revenue"].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric("💰 Total Revenue", f"${total_rev:,.0f}")
col2.metric("💸 Ad Spend", f"${total_spend:,.0f}")
col3.metric("📊 ROI", f"{roi:.2f}x")
col4.metric("🧾 Avg Revenue / Order", f"${avg_order:.2f}")

st.divider()

# ======================
# PRODUCT PERFORMANCE
# ======================
st.subheader("📦 Product Performance")

prod = df.groupby("Product Category")["Revenue"].sum().reset_index()
fig1 = px.bar(prod, x="Product Category", y="Revenue", color="Revenue")
st.plotly_chart(fig1, use_container_width=True)

# ======================
# MARKETING IMPACT
# ======================
st.subheader("📢 Marketing Impact (ROI vs Spend)")

fig2 = px.scatter(
    df,
    x="Ad Spend",
    y="Revenue",
    size="Conversions",
    color="Channel",
    hover_name="Product Category"
)
st.plotly_chart(fig2, use_container_width=True)

# ======================
# SEASONAL ANALYSIS
# ======================
st.subheader("📅 Seasonal Trends")

season = df.groupby("Month")["Revenue"].sum().reset_index()
fig3 = px.line(season, x="Month", y="Revenue", markers=True)
st.plotly_chart(fig3, use_container_width=True)

# ======================
# CUSTOMER BEHAVIOR
# ======================
st.subheader("🔁 Customer Behavior")

cust = df["Customer Segment"].value_counts().reset_index()
cust.columns = ["Type","Count"]

fig4 = px.pie(cust, names="Type", values="Count")
st.plotly_chart(fig4, use_container_width=True)

# ======================
# CHANNEL ROI TABLE
# ======================
st.subheader("📊 Channel ROI Analysis")

channel_perf = df.groupby("Channel").agg({
    "Revenue":"sum",
    "Ad Spend":"sum"
}).reset_index()

channel_perf["ROI"] = channel_perf["Revenue"] / channel_perf["Ad Spend"]

st.dataframe(channel_perf.sort_values("ROI", ascending=False))

# ======================
# SMART INSIGHTS
# ======================
st.subheader("🧠 Smart Business Insights")

best_product = prod.sort_values("Revenue", ascending=False).iloc[0]["Product Category"]
best_channel = channel_perf.sort_values("ROI", ascending=False).iloc[0]["Channel"]

st.success(f"🔥 Best Product → {best_product}")
st.success(f"🚀 Best Marketing Channel → {best_channel}")

if roi < 1:
    st.error("⚠️ You are losing money on ads!")

if "Returning" in df["Customer Segment"].values:
    st.info("💡 Returning customers detected → build loyalty programs")

peak_month = season.sort_values("Revenue", ascending=False).iloc[0]["Month"]
st.warning(f"📈 Peak Sales Month → {peak_month}")

# ======================
# RAW DATA
# ======================
with st.expander("📄 Show Data"):
    st.dataframe(df)
