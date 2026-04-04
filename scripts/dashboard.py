import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

# Page config
st.set_page_config(
    page_title="UK Housing Market Analysis 2024",
    page_icon="🏠",
    layout="wide"
)

# Title
st.title("🏠 UK Housing Market Analysis 2024")
st.markdown("**Analysis of 918,427 real property sales across England & Wales**")
st.markdown("---")

# Load data from SQLite database
@st.cache_data
def load_data():
    conn = sqlite3.connect('/Users/rashmithareddy/Desktop/uk-housing-analysis/data/housing.db')
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()
    return df

df = load_data()

# Sidebar filters
st.sidebar.header("🔍 Filter Data")
property_types = ['All'] + sorted(df['property_type'].dropna().unique().tolist())
selected_type = st.sidebar.selectbox("Property Type", property_types)

counties = ['All'] + sorted(df['county'].dropna().unique().tolist())
selected_county = st.sidebar.selectbox("County", counties)

# Apply filters
filtered_df = df.copy()
if selected_type != 'All':
    filtered_df = filtered_df[filtered_df['property_type'] == selected_type]
if selected_county != 'All':
    filtered_df = filtered_df[filtered_df['county'] == selected_county]

# KPI Cards
st.subheader("📊 Key Statistics")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Sales", f"{len(filtered_df):,}")
with col2:
    st.metric("Average Price", f"£{filtered_df['price'].mean():,.0f}")
with col3:
    st.metric("Median Price", f"£{filtered_df['price'].median():,.0f}")
with col4:
    st.metric("Highest Price", f"£{filtered_df['price'].max():,.0f}")

st.markdown("---")

# Chart 1 - Average price by property type
st.subheader("💰 Average Price by Property Type")
avg_by_type = filtered_df.groupby('property_type')['price'].mean().sort_values(ascending=False)
fig1, ax1 = plt.subplots(figsize=(10, 5))
colors = ['#2ecc71', '#3498db', '#e74c3c', '#f39c12', '#9b59b6']
bars = ax1.bar(avg_by_type.index, avg_by_type.values, color=colors[:len(avg_by_type)], edgecolor='black', linewidth=0.5)
for bar, value in zip(bars, avg_by_type.values):
    ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 2000,
             f'£{value:,.0f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
ax1.set_ylabel('Average Price (£)')
ax1.set_xlabel('Property Type')
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'£{x:,.0f}'))
plt.tight_layout()
st.pyplot(fig1)

st.markdown("---")

# Chart 2 - Monthly trend
st.subheader("📈 Monthly Price Trend")
month_names = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',
               7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
monthly_avg = filtered_df.groupby('month')['price'].mean()
monthly_avg.index = monthly_avg.index.map(month_names)
fig2, ax2 = plt.subplots(figsize=(12, 5))
ax2.plot(monthly_avg.index, monthly_avg.values, color='#2c3e50',
         linewidth=2.5, marker='o', markersize=8, markerfacecolor='#e74c3c')
ax2.fill_between(range(len(monthly_avg)), monthly_avg.values, alpha=0.1, color='#2c3e50')
ax2.set_ylabel('Average Price (£)')
ax2.set_xlabel('Month')
ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'£{x:,.0f}'))
ax2.grid(axis='y', alpha=0.3)
plt.tight_layout()
st.pyplot(fig2)

st.markdown("---")

# Chart 3 - Top counties
st.subheader("🗺️ Top 10 Counties by Sales Volume")
top_counties = filtered_df['county'].value_counts().head(10)
fig3, ax3 = plt.subplots(figsize=(12, 5))
ax3.barh(top_counties.index[::-1], top_counties.values[::-1], color='#3498db', edgecolor='black', linewidth=0.5)
ax3.set_xlabel('Number of Sales')
ax3.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
ax3.grid(axis='x', alpha=0.3)
plt.tight_layout()
st.pyplot(fig3)

st.markdown("---")

# Data table
st.subheader("📋 Raw Data Sample")
st.dataframe(filtered_df[['price','date','property_type','new_build','tenure','town','county']].head(100))

st.markdown("*Data source: UK Land Registry Price Paid Data 2024*")