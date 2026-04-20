import streamlit as st
import pandas as pd
import plotly.express as px
from google.cloud import bigquery

st.set_page_config(page_title="Vendor Performance", layout="wide")

st.title("🏪 Seller/Vendor Performance Analysis")
st.markdown("Evaluating sellers based on order volume, profitability, and geographic spread.")

@st.cache_data(ttl=600)
def load_seller_data():
    project_id = "data-engineering-488606"
    client = bigquery.Client(project=project_id)
    
    query = f"""
    SELECT 
        i.order_id,
        i.seller_id,
        s.seller_state,
        s.seller_city,
        i.price,
        i.olist_profit,
        o.order_status
    FROM `{project_id}.olist_raw.stg_order_items` i
    JOIN `{project_id}.olist_raw.dim_sellers` s ON i.seller_id = s.seller_id
    JOIN `{project_id}.olist_raw.stg_orders` o ON i.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    """
    try:
        return client.query(query).to_dataframe()
    except Exception as e:
        return pd.DataFrame()

df = load_seller_data()

if df.empty:
    st.error("Data could not be loaded. Please ensure dim_sellers and stg_order_items are populated.")
else:
    # Aggr
    seller_metrics = df.groupby('seller_id').agg({
        'order_id': 'nunique',
        'price': 'sum',
        'olist_profit': 'sum'
    }).reset_index()
    seller_metrics.columns = ['seller_id', 'volume', 'revenue', 'profit']
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Top Sellers by Order Volume")
        fig_vol = px.bar(seller_metrics.sort_values('volume', ascending=False).head(15), 
                         x='volume', y='seller_id', orientation='h',
                         title="Top 15 Sellers (Orders)", template='plotly_dark')
        st.plotly_chart(fig_vol, use_container_width=True)
        
    with col2:
        st.subheader("Top Sellers by Olist Profitability")
        fig_prof = px.bar(seller_metrics.sort_values('profit', ascending=False).head(15), 
                          x='profit', y='seller_id', orientation='h',
                          title="Top 15 Sellers (Profit Contribution)", template='plotly_dark')
        st.plotly_chart(fig_prof, use_container_width=True)

    st.markdown("---")
    
    st.subheader("Seller Distribution across States")
    state_sellers = df.groupby('seller_state')['seller_id'].nunique().reset_index().sort_values('seller_id', ascending=False)
    fig_state = px.choropleth(state_sellers, 
                              locations='seller_state', 
                              locationmode='USA-states', # Just for visual if we had zip data, but let's use bar
                              color='seller_id',
                              template='plotly_dark')
    # Since it's BR data, let's just use bar charts for state density
    fig_state_bar = px.bar(state_sellers, x='seller_state', y='seller_id', 
                           title="Seller Density by State",
                           labels={'seller_id': 'Number of Sellers', 'seller_state': 'State'},
                           color='seller_id', color_continuous_scale='Viridis',
                           template='plotly_dark')
    st.plotly_chart(fig_state_bar, use_container_width=True)
