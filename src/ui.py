import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from inference import SpendingPredictor

# Initialize Predictor
@st.cache_resource
def get_predictor():
    return SpendingPredictor()

predictor = get_predictor()

st.set_page_config(page_title="Retail/Spend Prediction", layout="wide", initial_sidebar_state="collapsed")

# Custom CSS for "Attractive" look
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    h1 {
        font-family: 'Helvetica Neue', sans-serif;
        font-weight: 700;
        color: #FFFFFF;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #A0A0A0;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #FFFFFF;
    }
    /* Cards */
    .stCard {
        background-color: #1E1E1E;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("🛒 Customer Intelligence Dashboard")
st.markdown("Search for a customer to view their profile, history, and **future spending potential (Next 30 Days)**.")

# Search Bar
col_search, col_dummy = st.columns([1, 2])
with col_search:
    cust_id = st.number_input("Select Customer ID", min_value=1000, max_value=2000, step=1, value=1001)

if st.button("Analyze Customer", type="primary"):
    try:
        result = predictor.predict_customer(cust_id)
        f = result['features']
        pred = result['predicted_spend']
        
        # Calculate derived metrics
        avg_basket = f['Monetary'] / f['Frequency'] if f['Frequency'] > 0 else 0
        
        # --- Dashboard Layout ---
        st.divider()
        
        col1, col2, col3 = st.columns([1, 1, 1.2])
        
        # Column 1: Profile
        with col1:
            st.subheader("📋 Profile")
            st.markdown(f"**Name:** {f.get('first_name', 'Unknown')}")
            st.markdown(f"**Email:** {f.get('Email', 'N/A')}")
            st.markdown(f"**Loyalty Status:** {f.get('loyalty_status', 'N/A')}")
            
            # Formatting date helper
            last_purch = f.get('last_purchase_date', 'N/A')
            st.markdown(f"**Last Purchase:** {last_purch}")
            
        # Column 2: History
        with col2:
            st.subheader("🕰️ History")
            st.metric("Total Lifetime Spend", f"${f['Monetary']:,.2f}")
            st.metric("Total Transactions", f"{f['Frequency']}")
            st.metric("Avg Basket Size", f"${avg_basket:,.2f}")

        # Column 3: Predictions (Gauge)
        with col3:
            st.subheader("🚀 Next 30 Days")
            st.metric("Predicted Spend Potential", f"${pred:,.2f}", delta="Future Value")
            
            # Gauge Chart
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = pred,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Predicted Spend ($)"},
                gauge = {
                    'axis': {'range': [0, 5000], 'tickwidth': 1, 'tickcolor': "white"},
                    'bar': {'color': "#29B5E8"},
                    'bgcolor': "rgba(0,0,0,0)",
                    'borderwidth': 2,
                    'bordercolor': "gray",
                    'steps': [
                        {'range': [0, 1000], 'color': 'rgba(255, 0, 0, 0.3)'},
                        {'range': [1000, 3000], 'color': 'rgba(255, 165, 0, 0.3)'},
                        {'range': [3000, 5000], 'color': 'rgba(0, 255, 0, 0.3)'}
                    ],
                    'threshold': {
                        'line': {'color': "white", 'width': 4},
                        'thickness': 0.75,
                        'value': pred
                    }
                }
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", 
                font={'color': "white", 'family': "Arial"},
                height=250,
                margin=dict(l=20, r=20, t=30, b=20)
            )
            st.plotly_chart(fig, use_container_width=True)

    except ValueError as e:
        st.error(f"⚠️ {str(e)}")
    except Exception as e:
        st.error(f"❌ An error occurred: {e}")

else:
    st.info("👈 Enter a Customer ID and click 'Analyze' to see the dashboard.")