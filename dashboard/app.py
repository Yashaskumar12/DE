import streamlit as st

st.set_page_config(
    page_title="Olist E-commerce Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("From Learning to Action: E-commerce Analytics with Olist Data")
st.markdown("""
### Welcome to the Olist E-commerce Analytics Dashboard!

As requested, this dashboard is inspired by the Microsoft Fabric Data Stories Gallery post.
It leverages **Google BigQuery**, **dbt**, and **Streamlit** to replicate the Power BI pages interactively.

#### Assumptions:
- ✔ Olist earns 30% of the product price.
- ✔ The customer pays for both the product and shipping.
- ✔ Olist handles the logistics.
- ✔ Target: ≤ 5% of late deliveries.
- ✔ Ratings ≥ 4 are considered positive.

👈 **Navigate through the 6 main pages on the left sidebar:**
1. **Summary:** Business overview, revenue and profit trends.
2. **Products:** Product performance and profitability.
3. **Logistics:** Delivery performance and delays.
4. **Customers:** Customer profiles and buying behaviors.
5. **Sellers:** Vendor performance comparison.
6. **Reviews:** Customer satisfaction and rating trends.
""")
