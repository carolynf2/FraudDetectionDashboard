import pandas as pd
import numpy as np
from scipy import stats
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from datetime import datetime, timedelta
import sqlite3

class FraudDetector:
    def __init__(self, db_path="fraud_detection.db"):
        self.db_path = db_path
        self.scaler = StandardScaler()
        self.isolation_forest = IsolationForest(contamination=0.1, random_state=42)
        
    def load_transactions(self):
        """Load transactions from database"""
        conn = sqlite3.connect(self.db_path)
        
        # First, try the join query, but fallback if users table doesn't exist
        try:
            query = '''
                SELECT t.*, u.age 
                FROM transactions t 
                LEFT JOIN users u ON t.user_id = u.id
                ORDER BY t.transaction_date DESC
            '''
            df = pd.read_sql_query(query, conn)
        except:
            # Fallback to just transactions if users table structure is different
            query = '''
                SELECT * FROM transactions
                ORDER BY transaction_date DESC
            '''
            df = pd.read_sql_query(query, conn)
            # Add default age column if missing
            if 'age' not in df.columns:
                df['age'] = 35  # Default age
        
        conn.close()
        
        df['transaction_date'] = pd.to_datetime(df['transaction_date'])
        return df
    
    def calculate_user_statistics(self, df):
        """Calculate user spending patterns and statistics"""
        user_stats = df.groupby('user_id').agg({
            'amount': ['mean', 'std', 'count', 'sum'],
            'transaction_date': ['min', 'max']
        }).round(2)
        
        user_stats.columns = ['avg_amount', 'std_amount', 'transaction_count', 'total_spent', 'first_transaction', 'last_transaction']
        user_stats = user_stats.reset_index()
        
        # Calculate transaction frequency (transactions per day)
        user_stats['days_active'] = (pd.to_datetime(user_stats['last_transaction']) - 
                                   pd.to_datetime(user_stats['first_transaction'])).dt.days + 1
        user_stats['transactions_per_day'] = user_stats['transaction_count'] / user_stats['days_active']
        
        return user_stats
    
    def detect_amount_anomalies(self, df, z_threshold=3):
        """Detect transactions with unusual amounts using Z-score"""
        anomalies = []
        
        for user_id in df['user_id'].unique():
            user_transactions = df[df['user_id'] == user_id]
            
            if len(user_transactions) < 3:  # Need minimum transactions for statistics
                continue
                
            amounts = user_transactions['amount']
            z_scores = np.abs(stats.zscore(amounts))
            
            # Find anomalous transactions
            anomalous_indices = user_transactions.index[z_scores > z_threshold]
            
            for idx in anomalous_indices:
                anomalies.append({
                    'transaction_id': idx,  # Use row index as transaction ID
                    'user_id': user_id,
                    'amount': df.loc[idx, 'amount'],
                    'z_score': z_scores[user_transactions.index.get_loc(idx)],
                    'anomaly_type': 'unusual_amount',
                    'risk_score': min(z_scores[user_transactions.index.get_loc(idx)] / 10, 1.0)
                })
        
        return anomalies
    
    def detect_frequency_anomalies(self, df):
        """Detect unusual transaction frequency patterns"""
        anomalies = []
        
        # Group transactions by user and date
        df['date'] = df['transaction_date'].dt.date
        daily_counts = df.groupby(['user_id', 'date']).size().reset_index(name='daily_transactions')
        
        # Calculate normal frequency for each user
        user_daily_avg = daily_counts.groupby('user_id')['daily_transactions'].agg(['mean', 'std']).reset_index()
        
        for _, user_stats in user_daily_avg.iterrows():
            user_id = user_stats['user_id']
            avg_daily = user_stats['mean']
            std_daily = user_stats['std']
            
            if pd.isna(std_daily) or std_daily == 0:
                continue
                
            user_daily_data = daily_counts[daily_counts['user_id'] == user_id]
            
            # Find days with unusually high transaction frequency
            threshold = avg_daily + 2 * std_daily
            unusual_days = user_daily_data[user_daily_data['daily_transactions'] > threshold]
            
            for _, day_data in unusual_days.iterrows():
                # Get all transactions for this user on this unusual day
                day_transactions = df[(df['user_id'] == user_id) & 
                                    (df['date'] == day_data['date'])]
                
                for idx, transaction in day_transactions.iterrows():
                    risk_score = min((day_data['daily_transactions'] - avg_daily) / (3 * std_daily), 1.0)
                    anomalies.append({
                        'transaction_id': idx,  # Use row index as transaction ID
                        'user_id': user_id,
                        'amount': transaction['amount'],
                        'anomaly_type': 'unusual_frequency',
                        'daily_count': day_data['daily_transactions'],
                        'normal_avg': avg_daily,
                        'risk_score': risk_score
                    })
        
        return anomalies
    
    def detect_location_anomalies(self, df):
        """Detect transactions in unusual locations for a user"""
        anomalies = []
        
        # Calculate most common locations for each user
        user_locations = df.groupby(['user_id', 'location']).size().reset_index(name='count')
        user_location_stats = user_locations.groupby('user_id').agg({
            'count': ['sum', 'max']
        }).reset_index()
        user_location_stats.columns = ['user_id', 'total_transactions', 'max_location_count']
        
        # Find users with transactions in unusual locations
        for user_id in df['user_id'].unique():
            user_transactions = df[df['user_id'] == user_id]
            user_location_counts = user_locations[user_locations['user_id'] == user_id]
            
            if len(user_location_counts) < 2:  # User only uses one location
                continue
                
            # Calculate location frequency for this user
            total_transactions = len(user_transactions)
            location_frequencies = user_location_counts.set_index('location')['count'] / total_transactions
            
            # Find transactions in locations with low frequency (< 10%)
            rare_locations = location_frequencies[location_frequencies < 0.1].index
            
            for location in rare_locations:
                location_transactions = user_transactions[user_transactions['location'] == location]
                
                for idx, transaction in location_transactions.iterrows():
                    risk_score = 1.0 - location_frequencies[location]
                    anomalies.append({
                        'transaction_id': idx,  # Use row index as transaction ID
                        'user_id': user_id,
                        'amount': transaction['amount'],
                        'location': location,
                        'location_frequency': location_frequencies[location],
                        'anomaly_type': 'unusual_location',
                        'risk_score': risk_score
                    })
        
        return anomalies
    
    def detect_time_anomalies(self, df):
        """Detect transactions at unusual times"""
        anomalies = []
        
        df['hour'] = df['transaction_date'].dt.hour
        
        # Define unusual hours (late night/early morning: 11 PM to 5 AM)
        unusual_hours = list(range(23, 24)) + list(range(0, 6))
        
        unusual_time_transactions = df[df['hour'].isin(unusual_hours)]
        
        for idx, transaction in unusual_time_transactions.iterrows():
            # Higher risk for later hours
            hour = transaction['hour']
            if hour >= 23 or hour <= 2:
                risk_score = 0.8
            else:
                risk_score = 0.5
                
            anomalies.append({
                'transaction_id': idx,  # Use row index as transaction ID
                'user_id': transaction['user_id'],
                'amount': transaction['amount'],
                'hour': hour,
                'anomaly_type': 'unusual_time',
                'risk_score': risk_score
            })
        
        return anomalies
    
    def isolation_forest_detection(self, df):
        """Use Isolation Forest for anomaly detection"""
        # Prepare features for machine learning
        feature_df = df.copy()
        
        # Encode categorical variables
        feature_df['merchant_category_encoded'] = pd.Categorical(feature_df['merchant_category']).codes
        feature_df['location_encoded'] = pd.Categorical(feature_df['location']).codes
        feature_df['hour'] = feature_df['transaction_date'].dt.hour
        feature_df['day_of_week'] = feature_df['transaction_date'].dt.dayofweek
        
        # Select features for anomaly detection
        features = ['amount', 'merchant_category_encoded', 'location_encoded', 'hour', 'day_of_week', 'age']
        X = feature_df[features].fillna(0)
        
        # Fit isolation forest
        anomaly_labels = self.isolation_forest.fit_predict(X)
        
        # Get anomaly scores
        anomaly_scores = self.isolation_forest.decision_function(X)
        
        anomalies = []
        for i, (label, score) in enumerate(zip(anomaly_labels, anomaly_scores)):
            if label == -1:  # Anomaly detected
                risk_score = max(0, min(1, (0.5 - score) / 0.5))  # Normalize score to 0-1
                anomalies.append({
                    'transaction_id': df.index[i],  # Use row index as transaction ID
                    'user_id': df.iloc[i]['user_id'],
                    'amount': df.iloc[i]['amount'],
                    'anomaly_score': score,
                    'anomaly_type': 'ml_anomaly',
                    'risk_score': risk_score
                })
        
        return anomalies
    
    def run_fraud_detection(self):
        """Run all fraud detection algorithms"""
        df = self.load_transactions()
        
        print(f"Analyzing {len(df)} transactions...")
        
        # Run different detection methods
        amount_anomalies = self.detect_amount_anomalies(df)
        frequency_anomalies = self.detect_frequency_anomalies(df)
        location_anomalies = self.detect_location_anomalies(df)
        time_anomalies = self.detect_time_anomalies(df)
        ml_anomalies = self.isolation_forest_detection(df)
        
        # Combine all anomalies
        all_anomalies = (amount_anomalies + frequency_anomalies + 
                        location_anomalies + time_anomalies + ml_anomalies)
        
        # Save fraud alerts to database
        self.save_fraud_alerts(all_anomalies)
        
        return {
            'amount_anomalies': len(amount_anomalies),
            'frequency_anomalies': len(frequency_anomalies),
            'location_anomalies': len(location_anomalies),
            'time_anomalies': len(time_anomalies),
            'ml_anomalies': len(ml_anomalies),
            'total_anomalies': len(all_anomalies),
            'anomalies': all_anomalies
        }
    
    def save_fraud_alerts(self, anomalies):
        """Save fraud alerts to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Clear existing alerts
        cursor.execute("DELETE FROM fraud_alerts")
        
        # Insert new alerts
        for anomaly in anomalies:
            cursor.execute('''
                INSERT INTO fraud_alerts (transaction_id, alert_type, risk_score)
                VALUES (?, ?, ?)
            ''', (anomaly['transaction_id'], anomaly['anomaly_type'], anomaly['risk_score']))
        
        conn.commit()
        conn.close()
        
        print(f"Saved {len(anomalies)} fraud alerts to database")