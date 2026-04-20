import streamlit as st
import pandas as pd
import plotly.express as px
from google.cloud import bigquery
import json
import time

st.set_page_config(page_title="Summary Dashboard", layout="wide", initial_sidebar_state="expanded")

# Dark theme styling to match Power BI
st.markdown("""
<style>
    .metric-card {
        background-color: #1e1e1e;
        border-radius: 10px;
        padding: 20px;
        border-left: 5px solid #0078d4;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.5);
        color: white;
    }
    .metric-value {
        font-size: 28px;
        font-weight: bold;
        color: #0078d4;
    }
    .metric-label {
        font-size: 14px;
        color: #a0a0a0;
        text-transform: uppercase;
    }
</style>
""", unsafe_allow_html=True)

st.title("📊 Summary Dashboard 🔴 LIVE")
st.markdown("Business overview, revenue and profit trends, and top categories and regions by profitability.")

@st.cache_data(ttl=3)
def load_summary_data():
    project_id = "data-engineering-488606"
    client = bigquery.Client(project=project_id)
    
    # Complex query hitting exactly what we need for Summary
    # Professional dbt-based Query using the Gold Layer (Star Schema)
    query = f"""
    SELECT 
        f.order_id,
        f.order_purchase_at,
        c.customer_state,
        f.total_price,
        f.total_amount,
        f.total_olist_profit as total_profit,
        p.product_category_name_english as category,
        f.is_delayed
    FROM `{project_id}.olist_analytics.fct_orders` f
    LEFT JOIN `{project_id}.olist_analytics.dim_customers` c ON f.customer_id = c.customer_id
    -- Join with items and products only for category breakdown
    LEFT JOIN `{project_id}.olist_analytics.stg_order_items` i ON f.order_id = i.order_id
    LEFT JOIN `{project_id}.olist_analytics.dim_products` p ON i.product_id = p.product_id
    WHERE f.order_status = 'delivered'
    """
    try:
        df = client.query(query).to_dataframe()
        df['order_purchase_at'] = pd.to_datetime(df['order_purchase_at'])
        df['year_month'] = df['order_purchase_at'].dt.to_period('M').astype(str)
        return df
    except Exception as e:
        return pd.DataFrame()

df = load_summary_data()

if df.empty:
    st.error("Data could not be loaded from BigQuery. Please run the load_data.py script first.")
else:
    # --- KPIs ---
    total_rev = df['total_price'].sum()
    total_profit = df['total_profit'].sum()
    total_orders = df['order_id'].nunique()
    late_pct = (df['is_delayed'].sum() / len(df)) * 100
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'<div class="metric-card"><div class="metric-label">Total Revenue</div><div class="metric-value">${total_rev:,.0f}</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><div class="metric-label">Olist Profit (30%)</div><div class="metric-value">${total_profit:,.0f}</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><div class="metric-label">Total Orders Delivered</div><div class="metric-value">{total_orders:,}</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><div class="metric-label">Late Delivery Rate (Target ≤5%)</div><div class="metric-value" style="color: {"#ff4b4b" if late_pct > 5 else "#00d478"};">{late_pct:.1f}%</div></div>', unsafe_allow_html=True)
        
    st.markdown("---")
    
    # --- Trend Chart ---
    st.subheader("Revenue and Profit Trends over Time")
    trend_df = df.groupby('year_month')[['total_price', 'total_profit']].sum().reset_index()
    # Remove last incomplete month for cleaner lines
    trend_df = trend_df[trend_df['year_month'] < '2018-09'] 
    
    fig_trend = px.line(trend_df, x='year_month', y=['total_price', 'total_profit'], 
                        labels={'value': 'USD ($)', 'year_month': 'Month', 'variable': 'Metric'},
                        color_discrete_sequence=['#0078d4', '#00d478'],
                        template='plotly_dark')
    st.plotly_chart(fig_trend, use_container_width=True)

    # --- Top Categories & Regions ---
    colA, colB = st.columns(2)
    
    with colA:
        st.subheader("Top Product Categories by Profitability")
        cat_df = df.groupby('category')['total_profit'].sum().reset_index().sort_values('total_profit', ascending=False).head(10)
        fig_cat = px.bar(cat_df, x='total_profit', y='category', orientation='h', 
                         color='total_profit', color_continuous_scale='Blues',
                         labels={'total_profit': 'Profit ($)', 'category': ''},
                         template='plotly_dark')
        fig_cat.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_cat, use_container_width=True)
        
    with colB:
        st.subheader("Most Profitable Regions (States)")
        state_df = df.groupby('customer_state')['total_profit'].sum().reset_index().sort_values('total_profit', ascending=False).head(10)
        fig_state = px.bar(state_df, x='customer_state', y='total_profit', 
                           color='total_profit', color_continuous_scale='Teal',
                           labels={'total_profit': 'Profit ($)', 'customer_state': 'State'},
                           template='plotly_dark')
        st.plotly_chart(fig_state, use_container_width=True)

    # 🔴 Auto-refresh loop for LIVE updates
    st.markdown("*(🟢 Dashboard is dynamically fetching live orders...)*")
    time.sleep(3)
    st.rerun()
