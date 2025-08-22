import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import numpy as np

class DataProcessor:
    def __init__(self, db_path="fraud_detection.db"):
        self.db_path = db_path
    
    def get_dashboard_data(self):
        """Get processed data for dashboard visualization"""
        conn = sqlite3.connect(self.db_path)
        
        # Get basic statistics
        basic_stats = self.get_basic_statistics(conn)
        
        # Get fraud alerts summary
        fraud_summary = self.get_fraud_summary(conn)
        
        # Get time series data
        time_series = self.get_time_series_data(conn)
        
        # Get top risk transactions
        high_risk_transactions = self.get_high_risk_transactions(conn)
        
        # Get user risk profiles
        user_risk_profiles = self.get_user_risk_profiles(conn)
        
        # Get merchant analysis
        merchant_analysis = self.get_merchant_analysis(conn)
        
        conn.close()
        
        return {
            'basic_stats': basic_stats,
            'fraud_summary': fraud_summary,
            'time_series': time_series,
            'high_risk_transactions': high_risk_transactions,
            'user_risk_profiles': user_risk_profiles,
            'merchant_analysis': merchant_analysis
        }
    
    def get_basic_statistics(self, conn):
        """Get basic transaction statistics"""
        query = '''
            SELECT 
                COUNT(*) as total_transactions,
                COUNT(DISTINCT user_id) as total_users,
                AVG(amount) as avg_amount,
                SUM(amount) as total_amount,
                MIN(amount) as min_amount,
                MAX(amount) as max_amount,
                SUM(is_fraud) as fraud_transactions
            FROM transactions
        '''
        
        result = pd.read_sql_query(query, conn).iloc[0]
        return result.to_dict()
    
    def get_fraud_summary(self, conn):
        """Get fraud detection summary"""
        query = '''
            SELECT 
                alert_type,
                COUNT(*) as alert_count,
                AVG(risk_score) as avg_risk_score,
                MAX(risk_score) as max_risk_score
            FROM fraud_alerts
            GROUP BY alert_type
            ORDER BY alert_count DESC
        '''
        
        return pd.read_sql_query(query, conn)
    
    def get_time_series_data(self, conn):
        """Get time series data for transactions and fraud"""
        query = '''
            SELECT 
                DATE(transaction_date) as date,
                COUNT(*) as transaction_count,
                SUM(amount) as daily_amount,
                AVG(amount) as avg_amount,
                SUM(is_fraud) as fraud_count
            FROM transactions
            WHERE transaction_date >= date('now', '-30 days')
            GROUP BY DATE(transaction_date)
            ORDER BY date
        '''
        
        df = pd.read_sql_query(query, conn)
        df['date'] = pd.to_datetime(df['date'])
        return df
    
    def get_high_risk_transactions(self, conn, limit=20):
        """Get highest risk transactions"""
        query = '''
            SELECT 
                t.ROWID as id,
                t.user_id,
                t.amount,
                t.merchant_category,
                t.location,
                t.transaction_date,
                fa.alert_type,
                fa.risk_score
            FROM transactions t
            JOIN fraud_alerts fa ON t.ROWID = fa.transaction_id
            ORDER BY fa.risk_score DESC
            LIMIT ?
        '''
        
        return pd.read_sql_query(query, conn, params=[limit])
    
    def get_user_risk_profiles(self, conn):
        """Get user risk profiles"""
        query = '''
            SELECT 
                t.user_id,
                COUNT(DISTINCT fa.id) as alert_count,
                AVG(fa.risk_score) as avg_risk_score,
                MAX(fa.risk_score) as max_risk_score,
                COUNT(DISTINCT t.ROWID) as total_transactions,
                SUM(t.amount) as total_spent
            FROM transactions t
            LEFT JOIN fraud_alerts fa ON t.ROWID = fa.transaction_id
            GROUP BY t.user_id
            HAVING alert_count > 0
            ORDER BY avg_risk_score DESC
            LIMIT 50
        '''
        
        return pd.read_sql_query(query, conn)
    
    def get_merchant_analysis(self, conn):
        """Get merchant category analysis"""
        query = '''
            SELECT 
                t.merchant_category,
                COUNT(DISTINCT t.ROWID) as transaction_count,
                COUNT(DISTINCT fa.id) as fraud_alerts,
                AVG(t.amount) as avg_amount,
                SUM(t.amount) as total_amount,
                ROUND(
                    CAST(COUNT(DISTINCT fa.id) AS FLOAT) / COUNT(DISTINCT t.ROWID) * 100, 2
                ) as fraud_rate
            FROM transactions t
            LEFT JOIN fraud_alerts fa ON t.ROWID = fa.transaction_id
            GROUP BY t.merchant_category
            ORDER BY fraud_rate DESC
        '''
        
        return pd.read_sql_query(query, conn)
    
    def get_hourly_pattern_analysis(self, conn):
        """Get hourly transaction patterns"""
        query = '''
            SELECT 
                strftime('%H', transaction_date) as hour,
                COUNT(*) as transaction_count,
                COUNT(CASE WHEN fa.id IS NOT NULL THEN 1 END) as fraud_count,
                AVG(amount) as avg_amount
            FROM transactions t
            LEFT JOIN fraud_alerts fa ON t.ROWID = fa.transaction_id
            GROUP BY strftime('%H', transaction_date)
            ORDER BY hour
        '''
        
        return pd.read_sql_query(query, conn)
    
    def get_location_analysis(self, conn):
        """Get location-based analysis"""
        query = '''
            SELECT 
                location,
                COUNT(*) as transaction_count,
                COUNT(CASE WHEN fa.id IS NOT NULL THEN 1 END) as fraud_count,
                AVG(amount) as avg_amount,
                SUM(amount) as total_amount,
                ROUND(
                    CAST(COUNT(CASE WHEN fa.id IS NOT NULL THEN 1 END) AS FLOAT) / COUNT(*) * 100, 2
                ) as fraud_rate
            FROM transactions t
            LEFT JOIN fraud_alerts fa ON t.ROWID = fa.transaction_id
            GROUP BY location
            ORDER BY fraud_rate DESC
        '''
        
        return pd.read_sql_query(query, conn)
    
    def get_real_time_alerts(self, conn, hours=24):
        """Get recent fraud alerts"""
        query = '''
            SELECT 
                t.ROWID as id,
                t.user_id,
                t.amount,
                t.merchant_category,
                t.location,
                t.transaction_date,
                fa.alert_type,
                fa.risk_score,
                fa.created_at
            FROM transactions t
            JOIN fraud_alerts fa ON t.ROWID = fa.transaction_id
            WHERE fa.created_at >= datetime('now', '-{} hours')
            ORDER BY fa.created_at DESC
        '''.format(hours)
        
        return pd.read_sql_query(query, conn)
    
    def export_fraud_report(self, output_file="fraud_report.csv"):
        """Export comprehensive fraud report"""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT 
                t.ROWID as transaction_id,
                t.user_id,
                t.amount,
                t.merchant_category,
                t.location,
                t.transaction_date,
                t.is_fraud as actual_fraud,
                fa.alert_type,
                fa.risk_score,
                fa.created_at as alert_created
            FROM transactions t
            LEFT JOIN fraud_alerts fa ON t.ROWID = fa.transaction_id
            ORDER BY t.transaction_date DESC
        '''
        
        df = pd.read_sql_query(query, conn)
        df.to_csv(output_file, index=False)
        conn.close()
        
        print(f"Fraud report exported to {output_file}")
        return output_file