import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import random
import numpy as np

class FraudDatabase:
    def __init__(self, db_path="fraud_detection.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                merchant_category TEXT NOT NULL,
                transaction_date DATETIME NOT NULL,
                location TEXT NOT NULL,
                is_fraud INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT NOT NULL,
                age INTEGER,
                account_created DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create fraud_alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fraud_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_id INTEGER,
                alert_type TEXT NOT NULL,
                risk_score REAL NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (transaction_id) REFERENCES transactions (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def generate_sample_data(self, num_users=1000, num_transactions=10000):
        """Generate sample transaction data for testing"""
        conn = sqlite3.connect(self.db_path)
        
        # Generate users
        users = []
        for i in range(num_users):
            users.append({
                'username': f'user_{i:04d}',
                'email': f'user{i}@example.com',
                'age': random.randint(18, 80)
            })
        
        users_df = pd.DataFrame(users)
        users_df.to_sql('users', conn, if_exists='replace', index=False)
        
        # Generate transactions
        merchants = ['grocery', 'gas_station', 'restaurant', 'online', 'retail', 'pharmacy', 'entertainment']
        locations = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 'San Antonio']
        
        transactions = []
        start_date = datetime.now() - timedelta(days=365)
        
        for i in range(num_transactions):
            user_id = random.randint(1, num_users)
            
            # Normal transaction pattern
            if random.random() < 0.95:  # 95% normal transactions
                amount = random.uniform(5, 500)
                is_fraud = 0
            else:  # 5% fraudulent transactions
                amount = random.uniform(1000, 5000)  # Unusually high amounts
                is_fraud = 1
            
            transaction_date = start_date + timedelta(
                days=random.randint(0, 365),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )
            
            transactions.append({
                'user_id': user_id,
                'amount': round(amount, 2),
                'merchant_category': random.choice(merchants),
                'transaction_date': transaction_date,
                'location': random.choice(locations),
                'is_fraud': is_fraud
            })
        
        transactions_df = pd.DataFrame(transactions)
        transactions_df.to_sql('transactions', conn, if_exists='replace', index=False)
        
        conn.close()
        print(f"Generated {num_users} users and {num_transactions} transactions")
    
    def get_transactions(self, limit=None):
        """Retrieve transactions from database"""
        conn = sqlite3.connect(self.db_path)
        query = "SELECT * FROM transactions"
        if limit:
            query += f" LIMIT {limit}"
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def insert_fraud_alert(self, transaction_id, alert_type, risk_score):
        """Insert a fraud alert"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO fraud_alerts (transaction_id, alert_type, risk_score)
            VALUES (?, ?, ?)
        ''', (transaction_id, alert_type, risk_score))
        
        conn.commit()
        conn.close()