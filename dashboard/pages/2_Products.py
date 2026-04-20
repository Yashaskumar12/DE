import streamlit as st
import pandas as pd
import plotly.express as px
from google.cloud import bigquery

st.set_page_config(page_title="Product Analysis", layout="wide")

st.title("📦 Product Performance and Profitability")
st.markdown("Analysis of category effectiveness, sales volume, and olist profitability at the product level.")

@st.cache_data(ttl=600)
def load_product_data():
    project_id = "data-engineering-488606"
    client = bigquery.Client(project=project_id)
    
    query = f"""
    WITH base AS (
        SELECT 
            i.order_id,
            i.product_id,
            p.product_category_name_english as category,
            i.price,
            i.olist_profit,
            i.freight_value,
            o.order_purchase_at
        FROM `{project_id}.olist_raw.stg_order_items` i
        JOIN `{project_id}.olist_raw.dim_products` p ON i.product_id = p.product_id
        JOIN `{project_id}.olist_raw.stg_orders` o ON i.order_id = o.order_id
        WHERE o.order_status = 'delivered'
    )
    SELECT * FROM base
    """
    try:
        return client.query(query).to_dataframe()
    except Exception as e:
        # Fallback to empty if errors
        return pd.DataFrame()

df = load_product_data()

if df.empty:
    st.error("Data could not be loaded. Please ensure dbt models are run in BigQuery.")
else:
    # Aggregates by Category
    cat_agg = df.groupby('category').agg({
        'order_id': 'nunique',
        'price': 'sum',
        'olist_profit': 'sum',
        'freight_value': 'mean'
    }).reset_index()
    cat_agg.columns = ['Category', 'Volume', 'Revenue ($)', 'Profit ($)', 'Avg Freight ($)']
    
    # Financial KPI Row
    st.subheader("Category Performance Ranking")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Profitability by Category")
        fig_prof = px.bar(cat_agg.sort_values('Profit ($)', ascending=False).head(15), 
                          x='Profit ($)', y='Category', orientation='h',
                          color='Profit ($)', color_continuous_scale='Greens',
                          template='plotly_dark')
        st.plotly_chart(fig_prof, use_container_width=True)
        
    with col2:
        st.subheader("Order Volume by Category")
        fig_vol = px.bar(cat_agg.sort_values('Volume', ascending=False).head(15), 
                         x='Volume', y='Category', orientation='h',
                         color='Volume', color_continuous_scale='Blues',
                         template='plotly_dark')
        st.plotly_chart(fig_vol, use_container_width=True)
        
    st.markdown("---")
    
    # Financial Insights (AOV and Trends as requested)
    st.subheader("Revenue Analysis & Average Order Value (AOV)")
    
    # Monthly aggregate for AOV
    df['order_purchase_at'] = pd.to_datetime(df['order_purchase_at'])
    df['month'] = df['order_purchase_at'].dt.to_period('M').astype(str)
    
    # Filter for cleaner dates
    df_clean = df[df['month'] < '2018-09']
    
    # Group by month and calculate AOV = Total Revenue / Total Orders
    monthly_rev = df_clean.groupby('month').agg({'price': 'sum', 'order_id': 'nunique'}).reset_index()
    monthly_rev['AOV'] = monthly_rev['price'] / monthly_rev['order_id']
    
    fig_aov = px.line(monthly_rev, x='month', y='AOV', 
                      title="Average Order Value (AOV) Trend over Time",
                      labels={'AOV': 'AOV ($)', 'month': 'Month'},
                      markers=True, template='plotly_dark')
    st.plotly_chart(fig_aov, use_container_width=True)
    
    st.markdown("---")
    
    st.subheader("Freight vs Sales Value Correlation")
    fig_corr = px.scatter(cat_agg, x='Revenue ($)', y='Avg Freight ($)', 
                          hover_data=['Category'], size='Volume',
                          color='Profit ($)', title="Freight Cost impact vs Sales Revenue",
                          template='plotly_dark')
    st.plotly_chart(fig_corr, use_container_width=True)
