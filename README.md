# Fraud Detection Dashboard

A comprehensive fraud detection system using Python and SQL that employs statistical analysis to identify unusual patterns and potential fraudulent transactions.

## Features

- **Statistical Analysis**: Multiple algorithms to detect anomalies including Z-score analysis, frequency patterns, location analysis, and time-based detection
- **Machine Learning**: Isolation Forest algorithm for advanced anomaly detection
- **Interactive Dashboard**: Real-time Streamlit web dashboard with visualizations
- **Data Processing**: Automated data pipeline with SQLite database
- **Reporting**: Export capabilities for fraud reports and analytics

## System Components

### 1. Database Layer (`database.py`)
- SQLite database with transaction, user, and fraud alert tables
- Sample data generation for testing
- Database schema management

### 2. Fraud Detection Engine (`fraud_detector.py`)
- **Amount Anomalies**: Z-score based detection of unusual transaction amounts
- **Frequency Anomalies**: Detection of unusual transaction frequency patterns
- **Location Anomalies**: Identification of transactions in uncommon locations
- **Time Anomalies**: Detection of transactions at unusual hours
- **ML Anomalies**: Isolation Forest machine learning model

### 3. Data Processing (`data_processor.py`)
- Dashboard data aggregation
- Time series analysis
- User risk profiling
- Merchant analysis
- Report generation

### 4. Interactive Dashboard (`dashboard.py`)
- Real-time fraud monitoring
- Interactive charts and visualizations
- Risk metrics and KPIs
- Alert management
- Export functionality

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

2. Set up the database and generate sample data:
```bash
python main.py --setup
```

## Usage

### Command Line Interface

```bash
# Setup database and generate sample data
python main.py --setup

# Run fraud detection algorithms
python main.py --detect

# Export fraud report
python main.py --export

# Start interactive dashboard
python main.py --dashboard
```

### Web Dashboard

Start the dashboard:
```bash
python main.py --dashboard
```

Then navigate to `http://localhost:8501` in your browser.

## Configuration

The system uses JSON-based configuration (`ar_config.json`):

```json
{
    "collection_targets": {
        "weekly_calls": 100,
        "weekly_emails": 200,
        "monthly_collection_rate": 85.0
    },
    "risk_thresholds": {
        "high_risk_days": 60,
        "critical_risk_days": 90,
        "large_invoice_threshold": 10000.0
    },
    "workflow_settings": {
        "auto_trigger": true,
        "escalation_enabled": true,
        "legal_referral_threshold": 90
    }
}
```

Environment variables can override configuration:
- `AR_DB_PATH`: Database file path
- `AR_LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `AR_ENVIRONMENT`: Environment (development, production)

## Key Metrics

### Collection Efficiency Index (CEI)
```
CEI = (Collections in Period / (Opening AR + Sales in Period - Closing AR)) × 100
```

### Days Sales Outstanding (DSO)
```
DSO = (Accounts Receivable / Average Daily Sales) × Number of Days
```

### Aging Analysis
- **Current**: 0 days past due
- **1-30**: 1-30 days past due
- **31-60**: 31-60 days past due  
- **61-90**: 61-90 days past due
- **91-120**: 91-120 days past due
- **120+**: Over 120 days past due

## Workflow Automation

The system includes default workflows:

1. **Early Reminder** (1-30 days): Email → Phone → Second notice
2. **Standard Collection** (31-60 days): Phone → Letter → Escalation
3. **Intensive Collection** (61-90 days): Supervisor call → Credit hold → Escalation
4. **Legal Referral** (90+ days): Manager review → Legal action

## API Reference

### ARCollectionManager

Main orchestrator class providing centralized management.

#### Methods

- `initialize_system(generate_sample_data=False)`: Initialize complete system
- `run_daily_collection_process()`: Execute daily collection activities
- `get_collection_dashboard()`: Generate comprehensive dashboard
- `execute_collection_action(action_type, customer_id, **kwargs)`: Execute specific collection actions
- `generate_comprehensive_report(report_type)`: Generate detailed reports

### CustomerPrioritizer

Customer prioritization and scoring engine.

#### Methods

- `calculate_customer_priority_score(customer_id)`: Calculate priority score for customer
- `generate_collection_queue(limit=None)`: Generate prioritized collection queue
- `get_high_priority_customers()`: Get customers requiring immediate attention

### PaymentPromiseTracker

Payment promise lifecycle management.

#### Methods

- `create_payment_promise(customer_id, promised_amount, promised_date, **kwargs)`: Create new promise
- `update_promise_status(promise_id, new_status, **kwargs)`: Update promise status
- `process_overdue_promises()`: Process and escalate overdue promises
- `get_promise_performance_report()`: Generate promise performance analytics

### CollectionAnalytics

Collection efficiency and performance analytics.

#### Methods

- `calculate_collection_efficiency_index()`: Calculate CEI metrics
- `calculate_days_sales_outstanding()`: Calculate DSO metrics  
- `analyze_collector_performance()`: Analyze individual collector performance
- `generate_comprehensive_dashboard()`: Generate analytics dashboard

## Database Schema

### Core Tables

- **customers**: Customer master data with credit and collection information
- **invoices**: Invoice records with aging and collection status
- **payments**: Payment records and applications
- **payment_promises**: Promise tracking and fulfillment
- **collection_activities**: Communication and activity history
- **collection_workflows**: Automated workflow definitions
- **disputes**: Dispute management and resolution
- **collection_metrics**: Performance metrics and KPIs

### Relationships

```
customers (1) → (many) invoices
customers (1) → (many) payments  
customers (1) → (many) payment_promises
customers (1) → (many) collection_activities
invoices (1) → (many) payment_applications
invoices (1) → (many) collection_activities
payments (1) → (many) payment_applications
```

## Testing

Run the comprehensive test suite:

```bash
python test_ar_system.py
```

The test suite includes:
- Unit tests for all components
- Integration tests for workflows
- Performance benchmarks
- End-to-end scenario testing

## Performance Considerations

- Database indexes optimized for common queries
- Configurable aging refresh frequency
- Batch processing for large datasets
- Efficient priority queue algorithms
- Caching for frequently accessed data

## Security Features

- No hardcoded credentials
- Configurable database path
- Audit trail for all activities
- Role-based access considerations
- Data validation and sanitization

## Monitoring and Logging

- Comprehensive logging with configurable levels
- Activity tracking and audit trails
- Performance metrics collection
- Error tracking and reporting
- Dashboard monitoring capabilities

## Extensibility

The modular design allows for easy extension:

- Custom scoring algorithms
- Additional workflow actions
- New report types
- Integration with external systems
- Custom analytics and metrics

## Best Practices

1. **Daily Process**: Run daily collection process consistently
2. **Priority Management**: Focus on high-priority customers first
3. **Promise Tracking**: Monitor promise fulfillment closely
4. **Activity Documentation**: Record all customer interactions
5. **Regular Analysis**: Review metrics and trends regularly
6. **Configuration Management**: Keep configuration current
7. **Testing**: Test changes thoroughly
8. **Backup**: Regular database backups

## Troubleshooting

### Common Issues

1. **Database Lock**: Ensure only one process accesses database at a time
2. **Missing Data**: Run data generator if starting fresh
3. **Configuration Errors**: Validate configuration with built-in validator
4. **Performance Issues**: Check database indexes and aging frequency
5. **Memory Usage**: Monitor for large result sets

### Debugging

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Check system status:
```python
manager = ARCollectionManager()
dashboard = manager.get_collection_dashboard()
print(dashboard['key_metrics'])
```

## Support and Contributing

This is a comprehensive demonstration system. For production use:

1. Add proper error handling
2. Implement authentication and authorization
3. Add data validation
4. Integrate with existing systems
5. Add backup and recovery procedures
6. Implement monitoring and alerting
7. Add API endpoints for external access
8. Enhance reporting capabilities

## License

This code is provided as an educational example and demonstration of AR collection management concepts.

## Version History

- **1.0.0**: Initial release with all core components
  - Complete database schema
  - All 11 major components implemented
  - Comprehensive test suite
  - Configuration management
  - Documentation and examples