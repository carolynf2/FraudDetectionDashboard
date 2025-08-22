import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
from database import FraudDatabase
from fraud_detector import FraudDetector
from data_processor import DataProcessor
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="Fraud Detection Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff6b6b;
    }
    .fraud-alert {
        background-color: #ffe6e6;
        padding: 0.5rem;
        border-radius: 0.25rem;
        border-left: 3px solid #ff4757;
        margin: 0.25rem 0;
    }
    .safe-transaction {
        background-color: #e6ffe6;
        padding: 0.5rem;
        border-radius: 0.25rem;
        border-left: 3px solid #2ed573;
        margin: 0.25rem 0;
    }
</style>
""", unsafe_allow_html=True)

class FraudDashboard:
    def __init__(self):
        self.db = FraudDatabase()
        self.detector = FraudDetector()
        self.processor = DataProcessor()
    
    def run(self):
        st.title("🛡️ Fraud Detection Dashboard")
        st.markdown("Real-time monitoring and analysis of financial transactions")
        
        # Sidebar
        with st.sidebar:
            st.header("Controls")
            
            if st.button("🔄 Refresh Data", type="primary"):
                st.rerun()
            
            if st.button("🔍 Run Fraud Detection"):
                with st.spinner("Running fraud detection algorithms..."):
                    results = self.detector.run_fraud_detection()
                    st.success(f"Detection complete! Found {results['total_anomalies']} potential fraud cases.")
                    st.rerun()
            
            if st.button("📊 Generate Sample Data"):
                with st.spinner("Generating sample data..."):
                    self.db.generate_sample_data()
                    st.success("Sample data generated successfully!")
                    st.rerun()
            
            st.markdown("---")
            st.header("Export Options")
            
            if st.button("📄 Export Fraud Report"):
                filename = self.processor.export_fraud_report()
                st.success(f"Report exported: {filename}")
        
        # Main dashboard
        self.display_main_dashboard()
    
    def display_main_dashboard(self):
        # Get dashboard data
        try:
            data = self.processor.get_dashboard_data()
        except Exception as e:
            st.error("No data available. Please generate sample data first using the sidebar.")
            return
        
        # Key metrics row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Transactions",
                f"{data['basic_stats']['total_transactions']:,}",
                delta=None
            )
        
        with col2:
            fraud_rate = (data['basic_stats']['fraud_transactions'] / 
                         data['basic_stats']['total_transactions'] * 100) if data['basic_stats']['total_transactions'] > 0 else 0
            st.metric(
                "Fraud Rate",
                f"{fraud_rate:.2f}%",
                delta=f"{data['basic_stats']['fraud_transactions']} cases"
            )
        
        with col3:
            st.metric(
                "Total Amount",
                f"${data['basic_stats']['total_amount']:,.2f}",
                delta=f"Avg: ${data['basic_stats']['avg_amount']:,.2f}"
            )
        
        with col4:
            st.metric(
                "Active Users",
                f"{data['basic_stats']['total_users']:,}",
                delta=None
            )
        
        st.markdown("---")
        
        # Charts row 1
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Transaction Trends")
            if not data['time_series'].empty:
                fig = px.line(
                    data['time_series'], 
                    x='date', 
                    y=['transaction_count', 'fraud_count'],
                    title="Daily Transactions vs Fraud Cases"
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No time series data available")
        
        with col2:
            st.subheader("🚨 Fraud Alert Types")
            if not data['fraud_summary'].empty:
                fig = px.pie(
                    data['fraud_summary'], 
                    values='alert_count', 
                    names='alert_type',
                    title="Distribution of Fraud Alert Types"
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No fraud alerts found")
        
        # Charts row 2
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏪 Merchant Category Analysis")
            if not data['merchant_analysis'].empty:
                fig = px.bar(
                    data['merchant_analysis'], 
                    x='merchant_category', 
                    y='fraud_rate',
                    title="Fraud Rate by Merchant Category",
                    color='fraud_rate',
                    color_continuous_scale='Reds'
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No merchant analysis data available")
        
        with col2:
            st.subheader("🌍 Geographic Distribution")
            conn = sqlite3.connect(self.processor.db_path)
            location_data = self.processor.get_location_analysis(conn)
            conn.close()
            
            if not location_data.empty:
                fig = px.scatter(
                    location_data,
                    x='transaction_count',
                    y='fraud_rate',
                    size='total_amount',
                    color='fraud_rate',
                    hover_name='location',
                    title="Transaction Volume vs Fraud Rate by Location",
                    color_continuous_scale='Reds'
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No location data available")
        
        # High-risk transactions table
        st.subheader("⚠️ High-Risk Transactions")
        if not data['high_risk_transactions'].empty:
            # Color code based on risk score
            def color_risk_score(val):
                if val >= 0.8:
                    return 'background-color: #ffebee'
                elif val >= 0.6:
                    return 'background-color: #fff3e0'
                else:
                    return 'background-color: #f3e5f5'
            
            styled_df = data['high_risk_transactions'].style.applymap(
                color_risk_score, subset=['risk_score']
            ).format({'risk_score': '{:.3f}', 'amount': '${:,.2f}'})
            
            st.dataframe(styled_df, use_container_width=True)
        else:
            st.info("No high-risk transactions found")
        
        # User risk profiles
        st.subheader("👤 User Risk Profiles")
        if not data['user_risk_profiles'].empty:
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.scatter(
                    data['user_risk_profiles'],
                    x='total_transactions',
                    y='avg_risk_score',
                    size='alert_count',
                    color='max_risk_score',
                    title="User Transaction Volume vs Risk Score",
                    color_continuous_scale='Reds'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                top_risk_users = data['user_risk_profiles'].head(10)
                fig = px.bar(
                    top_risk_users,
                    x='user_id',
                    y='avg_risk_score',
                    title="Top 10 Highest Risk Users",
                    color='avg_risk_score',
                    color_continuous_scale='Reds'
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No user risk profiles available")
        
        # Real-time alerts
        st.subheader("🚨 Recent Fraud Alerts")
        conn = sqlite3.connect(self.processor.db_path)
        recent_alerts = self.processor.get_real_time_alerts(conn, hours=24)
        conn.close()
        
        if not recent_alerts.empty:
            for _, alert in recent_alerts.head(5).iterrows():
                risk_level = "HIGH" if alert['risk_score'] >= 0.8 else "MEDIUM" if alert['risk_score'] >= 0.5 else "LOW"
                
                st.markdown(f"""
                <div class="fraud-alert">
                    <strong>🚨 {risk_level} RISK ALERT</strong><br>
                    User ID: {alert['user_id']} | Amount: ${alert['amount']:,.2f} | 
                    Type: {alert['alert_type']} | Risk Score: {alert['risk_score']:.3f}<br>
                    Location: {alert['location']} | Category: {alert['merchant_category']} | 
                    Time: {alert['transaction_date']}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No recent fraud alerts")
        
        # Hourly pattern analysis
        st.subheader("🕐 Hourly Transaction Patterns")
        conn = sqlite3.connect(self.processor.db_path)
        hourly_data = self.processor.get_hourly_pattern_analysis(conn)
        conn.close()
        
        if not hourly_data.empty:
            hourly_data['hour'] = hourly_data['hour'].astype(int)
            hourly_data['fraud_rate'] = (hourly_data['fraud_count'] / hourly_data['transaction_count'] * 100).fillna(0)
            
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            
            fig.add_trace(
                go.Bar(x=hourly_data['hour'], y=hourly_data['transaction_count'], name="Transactions"),
                secondary_y=False,
            )
            
            fig.add_trace(
                go.Scatter(x=hourly_data['hour'], y=hourly_data['fraud_rate'], name="Fraud Rate (%)", line=dict(color='red')),
                secondary_y=True,
            )
            
            fig.update_layout(title="Transaction Volume and Fraud Rate by Hour")
            fig.update_xaxes(title_text="Hour of Day")
            fig.update_yaxes(title_text="Transaction Count", secondary_y=False)
            fig.update_yaxes(title_text="Fraud Rate (%)", secondary_y=True)
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hourly pattern data available")

def main():
    dashboard = FraudDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()