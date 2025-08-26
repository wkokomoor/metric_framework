# Enterprise Metric Management System

A comprehensive system for managing and monitoring enterprise Key Performance Indicators (KPIs) with automated data collection and executive-level reporting capabilities.

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend UI   │◄──►│  Python Backend  │◄──►│   PostgreSQL    │
│     (HTML)      │    │     (Flask)      │    │    Database     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
        │                       │                       │
        │                       │                       │
        ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│     Docker      │    │     Docker       │    │     Docker      │
│   Container     │    │   Container      │    │   Container     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 📋 Features

### ✅ Core Functionality
- **Metric Definition Management**: Create, edit, and version control metric definitions
- **Dual Metric Types**: Support for both Ratio (numerator/denominator) and Value metrics
- **Flexible Periods**: Day, Week, Month, Quarter, Year aggregation support
- **Query Execution**: Run custom SQL queries against data sources
- **Value Storage**: Persistent storage of calculated metric values
- **Historical Tracking**: Maintain up to 10 recent values per metric
- **Soft Delete**: Mark metrics as deleted while preserving data integrity

### 🎯 Enterprise Features
- **Version Control**: Track changes to metric definitions over time
- **Active/Inactive States**: Enable/disable metric calculations
- **Multi-Datasource Support**: Currently supports Snowflake (extensible)
- **REST API**: Full API for integration with BI tools
- **Responsive UI**: Modern, mobile-friendly interface

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Git (for cloning the repository)

### Installation Steps

1. **Clone or create the project structure**:
```bash
mkdir enterprise-metrics
cd enterprise-metrics
```

2. **Create the required files** using the artifacts provided:
   - `database_schema.sql` - Database schema
   - `app.py` - Python backend
   - `requirements.txt` - Python dependencies  
   - `templates/index.html` - Frontend UI
   - `Dockerfile` - Backend container
   - `docker-compose.yml` - Container orchestration
   - `nginx.conf` - Reverse proxy config

3. **Create templates directory**:
```bash
mkdir templates
```

4. **Start the application**:
```bash
docker-compose up -d
```

5. **Access the application**:
   - Main UI: http://localhost (with Nginx) or http://localhost:5000 (direct)
   - API Base: http://localhost:5000/api

### Stopping the Application
```bash
docker-compose down
```

### Complete Reset (removes all data)
```bash
docker-compose down -v
docker system prune -f
```

## 📊 Usage Guide

### Creating a New Metric

1. Click **"Create New"** button
2. Fill in the required fields:
   - **Metric Name**: Display name for the metric
   - **Type**: Choose "Ratio" or "Value"
   - **Period**: Select aggregation period
   - **Datasource**: Enter datasource name (e.g., "Snowflake")
   - **Definition**: Free-text description
   - **Query**: SQL query to calculate the metric

3. Click **"Save"** to create the metric

### Editing an Existing Metric

1. Select a metric from the dropdown
2. Click **"Edit"** button
3. Modify the fields as needed
4. Click **"Save"** to create a new version

### Executing Metrics

1. Select an active metric
2. Click **"Execute"** to run the calculation
3. View results in the "Last 10 Values" table

### Sample Metric Queries

**Ratio Metric (Customer Satisfaction)**:
```sql
SELECT 
    DATE_TRUNC('month', survey_date) as date,
    COUNT(*) FILTER (WHERE rating >= 4) as numerator,
    COUNT(*) as denominator,
    ROUND(COUNT(*) FILTER (WHERE rating >= 4) * 100.0 / COUNT(*), 2) as display_value
FROM customer_surveys 
GROUP BY DATE_TRUNC('month', survey_date)
```

**Value Metric (Total Revenue)**:
```sql
SELECT 
    DATE_TRUNC('month', order_date) as date,
    SUM(order_total) as display_value
FROM orders 
WHERE order_status = 'completed'
GROUP BY DATE_TRUNC('month', order_date)
```

## 🔧 API Reference

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/metrics` | List all current metrics |
| GET | `/api/metrics?include_deleted=true` | Include deleted metrics |
| GET | `/api/metrics/{id}` | Get specific metric |
| GET | `/api/metrics/{id}/values` | Get last 10 values |
| POST | `/api/metrics` | Create new metric |
| PUT | `/api/metrics/{id}` | Update metric (creates new version) |
| POST | `/api/metrics/{id}/execute` | Execute metric calculation |

### Example API Calls

**Create a new metric**:
```bash
curl -X POST http://localhost:5000/api/metrics \
  -H "Content-Type: application/json" \
  -d '{
    "metric_name": "Daily Active Users",
    "metric_definition": "Count of unique users who logged in each day",
    "metric_type": "Value",
    "period": "Day",
    "datasource": "Snowflake",
    "calculation": "SELECT DATE_TRUNC('"'"'day'"'"', login_date) as date, COUNT(DISTINCT user_id) as display_value FROM user_sessions GROUP BY DATE_TRUNC('"'"'day'"'"', login_date)",
    "active": true
  }'
```

**Execute a metric**:
```bash
curl -X POST http://localhost:5000/api/metrics/1/execute
```

**Get metric values**:
```bash
curl http://localhost:5000/api/metrics/1/values
```

## 🗄️ Database Schema

### Metric Definitions Table
```sql
CREATE TABLE metric_definitions (
    metric_id SERIAL PRIMARY KEY,           -- Unique identifier
    metric_sk UUID DEFAULT gen_random_uuid(), -- Surrogate key for versioning
    metric_name VARCHAR(255) NOT NULL,      -- Display name
    metric_definition TEXT,                 -- Free-text definition
    deleted BOOLEAN DEFAULT FALSE,          -- Soft delete flag
    active BOOLEAN DEFAULT TRUE,            -- Enable/disable calculations
    current_record BOOLEAN DEFAULT TRUE,    -- Latest version flag
    metric_type VARCHAR(10) NOT NULL,       -- 'Ratio' or 'Value'
    period VARCHAR(20) NOT NULL,            -- Aggregation period
    datasource VARCHAR(100) NOT NULL,       -- Data source name
    calculation TEXT NOT NULL,              -- SQL query
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Metric Values Table
```sql
CREATE TABLE metric_values (
    id SERIAL PRIMARY KEY,
    metric_id INTEGER REFERENCES metric_definitions(metric_id),
    metric_sk UUID NOT NULL,
    date DATE NOT NULL,                     -- Period start date
    calculation_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    period VARCHAR(20) NOT NULL,
    numerator DECIMAL(18,4),               -- For ratio metrics
    denominator DECIMAL(18,4),             -- For ratio metrics
    display_value DECIMAL(18,4) NOT NULL   -- Calculated result
);
```

## 🛠️ Development Setup

### Local Development (without Docker)

1. **Install PostgreSQL locally**
2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set environment variables**:
```bash
export DB_HOST=localhost
export DB_NAME=metrics_db
export DB_USER=postgres
export DB_PASSWORD=your_password
export DB_PORT=5432
```

5. **Run the application**:
```bash
python app.py
```

### Adding New Data Sources

To extend support beyond Snowflake, modify the `execute_metric_calculation()` function in `app.py`:

```python
def execute_metric_calculation(metric_id, calculation, datasource):
    if datasource.lower() == 'snowflake':
        return execute_snowflake_query(calculation)
    elif datasource.lower() == 'bigquery':
        return execute_bigquery_query(calculation)
    elif datasource.lower() == 'redshift':
        return execute_redshift_query(calculation)
    else:
        raise ValueError(f"Unsupported datasource: {datasource}")
```

## 📈 Production Considerations

### Security
- Change default database password
- Use environment variables for sensitive data
- Implement proper authentication
- Enable SSL/TLS for database connections
- Use secrets management (e.g., Docker Secrets)

### Monitoring
- Add application logging
- Implement health checks
- Set up metrics collection (Prometheus/Grafana)
- Configure log aggregation

### Scaling
- Use connection pooling for database
- Implement caching (Redis)
- Add horizontal scaling for backend
- Use load balancer for multiple instances

### Sample Production docker-compose.yml additions:
```yaml
services:
  backend:
    environment:
      - DB_PASSWORD_FILE=/run/secrets/db_password
    secrets:
      - db_password
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

secrets:
  db_password:
    external: true
```

## 🔍 Troubleshooting

### Common Issues

**Database Connection Error**:
```bash
# Check if database container is running
docker-compose ps

# View database logs
docker-compose logs database

# Test connection manually
docker-compose exec database psql -U postgres -d metrics_db -c "SELECT 1;"
```

**Backend Not Starting**:
```bash
# View backend logs
docker-compose logs backend

# Check if all required files exist
ls -la templates/index.html
```

**Port Already in Use**:
```bash
# Find process using port 5000
lsof -i :5000

# Kill the process (replace PID)
kill -9 <PID>
```

### Log Locations
- Application logs: `./logs/` (mounted volume)
- Nginx logs: Inside nginx container at `/var/log/nginx/`
- PostgreSQL logs: Inside database container

## 📝 Configuration Options

### Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `DB_HOST` | localhost | Database hostname |
| `DB_NAME` | metrics_db | Database name |
| `DB_USER` | postgres | Database user |
| `DB_PASSWORD` | password | Database password |
| `DB_PORT` | 5432 | Database port |
| `FLASK_ENV` | production | Flask environment |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section above
2. Search existing issues in the repository
3. Create a new issue with detailed information about your problem

## 🔄 Version History

- **v1.0.0** - Initial release with core functionality
  - Metric definition management
  - Value storage and retrieval
  - Basic web UI
  - Docker containerization
  - PostgreSQL backend