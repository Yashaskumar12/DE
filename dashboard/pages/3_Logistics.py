import streamlit as st
import pandas as pd
import plotly.express as px
from google.cloud import bigquery

st.set_page_config(page_title="Logistics Analysis", layout="wide")

st.title("🚚 Logistics & Delivery Performance")
st.markdown("Detailed assessment of delivery timeliness, speeds, and regional bottlenecks.")

@st.cache_data(ttl=600)
def load_logistics_data():
    project_id = "data-engineering-488606"
    client = bigquery.Client(project=project_id)
    
    query = f"""
    SELECT 
        f.order_id,
        f.order_purchase_at,
        f.order_delivered_at,
        f.order_estimated_delivery_at,
        f.delivery_time_days,
        f.is_delayed,
        c.customer_state,
        c.customer_city
    FROM `{project_id}.olist_raw.fct_orders` f
    JOIN `{project_id}.olist_raw.dim_customers` c ON f.customer_id = c.customer_id
    WHERE f.order_status = 'delivered'
    """
    try:
        return client.query(query).to_dataframe()
    except Exception as e:
        return pd.DataFrame()

df = load_logistics_data()

if df.empty:
    st.error("Data could not be loaded. Please ensure dbt models are run in BigQuery.")
else:
    # Top Metrics
    avg_delivery = df['delivery_time_days'].mean()
    delayed_rate = (df['is_delayed'].sum() / len(df)) * 100
    
    m1, m2 = st.columns(2)
    m1.metric("Avg. Delivery Time", f"{avg_delivery:.1f} Days")
    m2.metric("Delayed Delivery Rate", f"{delayed_rate:.1f}%", delta="-5%" if delayed_rate <= 5 else "+X%", delta_color="normal" if delayed_rate <= 5 else "inverse")

    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Delivery Speed by State (Avg Days)")
        state_speed = df.groupby('customer_state')['delivery_time_days'].mean().reset_index().sort_values('delivery_time_days')
        fig_speed = px.bar(state_speed, x='customer_state', y='delivery_time_days', 
                           color='delivery_time_days', color_continuous_scale='Reds',
                           labels={'delivery_time_days': 'Avg Days', 'customer_state': 'State'},
                           template='plotly_dark')
        st.plotly_chart(fig_speed, use_container_width=True)
        
    with col2:
        st.subheader("Delayed Orders by State")
        state_delay = df.groupby('customer_state')['is_delayed'].mean().reset_index()
        state_delay['is_delayed'] *= 100
        state_delay = state_delay.sort_values('is_delayed', ascending=False)
        fig_delay = px.bar(state_delay, x='customer_state', y='is_delayed',
                           color='is_delayed', color_continuous_scale='Oranges',
                           labels={'is_delayed': 'Delay %', 'customer_state': 'State'},
                           template='plotly_dark')
        st.plotly_chart(fig_delay, use_container_width=True)

    st.subheader("Bottleneck Analysis: Cities with highest delays")
    city_delay = df.groupby(['customer_state', 'customer_city'])['is_delayed'].agg(['mean', 'count']).reset_index()
    city_delay['delay_rate'] = city_delay['mean'] * 100
    # Filter for cities with significant order volume
    city_delay = city_delay[city_delay['count'] > 50].sort_values('delay_rate', ascending=False).head(15)
    
    fig_city = px.bar(city_delay, x='delay_rate', y='customer_city', orientation='h',
                      color='delay_rate', title="Top 15 Cities by Delay Rate (>50 orders)",
                      labels={'delay_rate': 'Delay %', 'customer_city': 'City'},
                      template='plotly_dark')
    st.plotly_chart(fig_city, use_container_width=True)
