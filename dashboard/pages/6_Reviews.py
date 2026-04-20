import streamlit as st
import pandas as pd
import plotly.express as px
from google.cloud import bigquery

st.set_page_config(page_title="Review Analysis", layout="wide")

st.title("⭐ Review Scores & Customer Satisfaction")
st.markdown("Correlating delivery performance (delays) with review scores.")

@st.cache_data(ttl=600)
def load_review_data():
    project_id = "data-engineering-488606"
    client = bigquery.Client(project=project_id)
    
    # Query linking fct_orders (delay info) with stg_order_reviews
    query = f"""
    SELECT 
        f.order_id,
        f.is_delayed,
        f.delivery_time_days,
        r.review_score,
        r.review_created_at
    FROM `{project_id}.olist_raw.fct_orders` f
    JOIN `{project_id}.olist_raw.stg_order_reviews` r ON f.order_id = r.order_id
    WHERE f.order_status = 'delivered'
    """
    try:
        return client.query(query).to_dataframe()
    except Exception as e:
        return pd.DataFrame()

df = load_review_data()

if df.empty:
    st.error("Data could not be loaded. Please ensure stg_order_reviews is ready.")
else:
    # Aggregates
    avg_score = df['review_score'].mean()
    delay_impact = df.groupby('is_delayed')['review_score'].mean().reset_index()
    
    m1, m2 = st.columns(2)
    m1.metric("Average Review Score", f"{avg_score:.2f} / 5.0")
    m2.metric("Delay Correlation Gap", f"{delay_impact.loc[delay_impact['is_delayed']==0, 'review_score'].values[0] - delay_impact.loc[delay_impact['is_delayed']==1, 'review_score'].values[0]:.2f} pts LOWER for delayed orders")

    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Review Score Distribution")
        score_counts = df['review_score'].value_counts().reset_index()
        score_counts.columns = ['score', 'count']
        fig_score = px.bar(score_counts.sort_values('score'), x='score', y='count',
                           color='score', color_continuous_scale='RdYlGn',
                           title="Order Count by Star Rating",
                           template='plotly_dark')
        st.plotly_chart(fig_score, use_container_width=True)
        
    with col2:
        st.subheader("Delay vs Review Score Correlation")
        # Compare scores for On-Time vs Delayed
        delay_labels = {0: 'On Time', 1: 'Delayed'}
        df['delivery_status'] = df['is_delayed'].map(delay_labels)
        fig_box = px.box(df, x='delivery_status', y='review_score', 
                         color='delivery_status', color_discrete_map={'On Time': '#00d478', 'Delayed': '#ff4b4b'},
                         title="Impact of Delays on Review Scores",
                         template='plotly_dark')
        st.plotly_chart(fig_box, use_container_width=True)

    st.markdown("---")
    
    st.subheader("Satisfaction Trend over Time")
    df['review_created_at'] = pd.to_datetime(df['review_created_at'])
    df['month'] = df['review_created_at'].dt.to_period('M').astype(str)
    
    # Filter for cleaner dates
    df_clean = df[df['month'] < '2018-09']
    
    monthly_sat = df_clean.groupby('month')['review_score'].mean().reset_index()
    fig_sat = px.line(monthly_sat, x='month', y='review_score', 
                      title="Avg Monthly Review Score Trend",
                      labels={'review_score': 'Avg Score', 'month': 'Month'},
                      markers=True, template='plotly_dark')
    st.plotly_chart(fig_sat, use_container_width=True)
