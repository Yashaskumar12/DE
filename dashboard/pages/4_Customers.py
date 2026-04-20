import streamlit as st
import pandas as pd
import plotly.express as px
from google.cloud import bigquery

st.set_page_config(page_title="Customer Analysis", layout="wide")

st.title("👤 Customer Profiles and Buying Behavior")
st.markdown("Deep dive into customer demographics and payment preferences.")

@st.cache_data(ttl=600)
def load_customer_data():
    project_id = "data-engineering-488606"
    client = bigquery.Client(project=project_id)
    
    query = f"""
    SELECT 
        f.order_id,
        f.customer_id,
        c.customer_state,
        c.customer_city,
        p.payment_type,
        f.total_amount
    FROM `{project_id}.olist_raw.fct_orders` f
    JOIN `{project_id}.olist_raw.dim_customers` c ON f.customer_id = c.customer_id
    -- Join with payments for behavior analysis
    JOIN `{project_id}.olist_raw.stg_order_payments` p ON f.order_id = p.order_id
    WHERE f.order_status = 'delivered'
    """
    try:
        return client.query(query).to_dataframe()
    except Exception as e:
        return pd.DataFrame()

df = load_customer_data()

if df.empty:
    st.error("Data could not be loaded. Please ensure dbt models and staging for payments are ready in BigQuery.")
else:
    # Aggregates
    total_customers = df['customer_id'].nunique()
    avg_per_customer = df.groupby('customer_id')['total_amount'].sum().mean()
    
    m1, m2 = st.columns(2)
    m1.metric("Unique Customers", f"{total_customers:,}")
    m2.metric("Avg. Lifetime Value (LTV)", f"${avg_per_customer:.2f}")

    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Order Concentration by State")
        state_counts = df.groupby('customer_state')['order_id'].nunique().reset_index().sort_values('order_id', ascending=False)
        fig_state = px.pie(state_counts.head(10), values='order_id', names='customer_state', 
                           title="Top 10 States by Order Volume", hole=0.4,
                           color_discrete_sequence=px.colors.qualitative.Pastel,
                           template='plotly_dark')
        st.plotly_chart(fig_state, use_container_width=True)
        
    with col2:
        st.subheader("Preferred Payment Methods")
        pay_counts = df.groupby('payment_type')['order_id'].nunique().reset_index().sort_values('order_id', ascending=False)
        fig_pay = px.bar(pay_counts, x='order_id', y='payment_type', orientation='h',
                         color='payment_type', title="Number of Orders by Payment Type",
                         labels={'order_id': 'Total Orders', 'payment_type': 'Method'},
                         template='plotly_dark')
        st.plotly_chart(fig_pay, use_container_width=True)

    st.markdown("---")
    
    st.subheader("City-Level Distribution")
    city_counts = df.groupby(['customer_state', 'customer_city'])['order_id'].nunique().reset_index()
    city_counts = city_counts.sort_values('order_id', ascending=False).head(20)
    
    fig_city = px.treemap(city_counts, path=['customer_state', 'customer_city'], values='order_id',
                          color='order_id', color_continuous_scale='Purples',
                          title="Top 20 Transacting Cities", template='plotly_dark')
    st.plotly_chart(fig_city, use_container_width=True)
