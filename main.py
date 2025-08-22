#!/usr/bin/env python3
"""
Fraud Detection System - Main Entry Point
"""

import argparse
import sys
from database import FraudDatabase
from fraud_detector import FraudDetector
from data_processor import DataProcessor

def setup_database():
    """Initialize database and generate sample data"""
    print("Setting up fraud detection database...")
    db = FraudDatabase()
    print("Database initialized successfully!")
    
    print("Generating sample data...")
    db.generate_sample_data(num_users=1000, num_transactions=10000)
    print("Sample data generated successfully!")

def run_fraud_detection():
    """Run fraud detection algorithms"""
    print("Running fraud detection algorithms...")
    detector = FraudDetector()
    results = detector.run_fraud_detection()
    
    print("\n" + "="*50)
    print("FRAUD DETECTION RESULTS")
    print("="*50)
    print(f"Amount Anomalies: {results['amount_anomalies']}")
    print(f"Frequency Anomalies: {results['frequency_anomalies']}")
    print(f"Location Anomalies: {results['location_anomalies']}")
    print(f"Time Anomalies: {results['time_anomalies']}")
    print(f"ML Anomalies: {results['ml_anomalies']}")
    print(f"Total Anomalies: {results['total_anomalies']}")
    print("="*50)

def export_report():
    """Export fraud detection report"""
    print("Exporting fraud detection report...")
    processor = DataProcessor()
    filename = processor.export_fraud_report()
    print(f"Report exported to: {filename}")

def run_dashboard():
    """Start the Streamlit dashboard"""
    print("Starting fraud detection dashboard...")
    print("Navigate to http://localhost:8501 in your browser")
    import subprocess
    subprocess.run([sys.executable, "-m", "streamlit", "run", "dashboard.py"])

def main():
    parser = argparse.ArgumentParser(description="Fraud Detection System")
    parser.add_argument("--setup", action="store_true", help="Setup database and generate sample data")
    parser.add_argument("--detect", action="store_true", help="Run fraud detection algorithms")
    parser.add_argument("--export", action="store_true", help="Export fraud detection report")
    parser.add_argument("--dashboard", action="store_true", help="Start the web dashboard")
    
    args = parser.parse_args()
    
    if args.setup:
        setup_database()
    elif args.detect:
        run_fraud_detection()
    elif args.export:
        export_report()
    elif args.dashboard:
        run_dashboard()
    else:
        print("Fraud Detection System")
        print("Usage:")
        print("  python main.py --setup      # Setup database and generate sample data")
        print("  python main.py --detect     # Run fraud detection algorithms")
        print("  python main.py --export     # Export fraud detection report")
        print("  python main.py --dashboard  # Start the web dashboard")
        print("\nFor full interactive experience, run: python main.py --dashboard")

if __name__ == "__main__":
    main()


