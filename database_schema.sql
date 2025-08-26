-- Create database schema for Enterprise Metric Management System

-- Create metric definitions table
CREATE TABLE metric_definitions (
    metric_id SERIAL PRIMARY KEY,
    metric_sk UUID DEFAULT gen_random_uuid(),
    metric_name VARCHAR(255) NOT NULL,
    metric_definition TEXT,
    deleted BOOLEAN DEFAULT FALSE,
    active BOOLEAN DEFAULT TRUE,
    current_record BOOLEAN DEFAULT TRUE,
    metric_type VARCHAR(10) CHECK (metric_type IN ('Ratio', 'Value')) NOT NULL,
    period VARCHAR(20) CHECK (period IN ('Day', 'Week', 'Month', 'Quarter', 'Year')) NOT NULL,
    datasource VARCHAR(100) NOT NULL,
    calculation TEXT NOT NULL,
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create metric values table
CREATE TABLE metric_values (
    id SERIAL PRIMARY KEY,
    metric_id INTEGER REFERENCES metric_definitions(metric_id),
    metric_sk UUID NOT NULL,
    date DATE NOT NULL,
    calculation_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    period VARCHAR(20) NOT NULL,
    numerator DECIMAL(18,4),
    denominator DECIMAL(18,4),
    display_value DECIMAL(18,4) NOT NULL
);

-- Create indexes for better performance
CREATE INDEX idx_metric_definitions_current ON metric_definitions(current_record, deleted);
CREATE INDEX idx_metric_definitions_metric_id ON metric_definitions(metric_id);
CREATE INDEX idx_metric_values_metric_id ON metric_values(metric_id);
CREATE INDEX idx_metric_values_date ON metric_values(date DESC);
CREATE INDEX idx_metric_values_metric_sk ON metric_values(metric_sk);

-- Function to update current_record flag when inserting new versions
CREATE OR REPLACE FUNCTION update_current_record() 
RETURNS TRIGGER AS $$
BEGIN
    -- Set all previous versions of this metric to current_record = FALSE
    UPDATE metric_definitions 
    SET current_record = FALSE 
    WHERE metric_id = NEW.metric_id AND metric_sk != NEW.metric_sk;
    
    -- Ensure the new record is marked as current
    NEW.current_record = TRUE;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to automatically manage current_record flag
CREATE TRIGGER trigger_update_current_record
    BEFORE INSERT ON metric_definitions
    FOR EACH ROW
    EXECUTE FUNCTION update_current_record();

-- Sample data for testing
INSERT INTO metric_definitions (metric_name, metric_definition, metric_type, period, datasource, calculation) 
VALUES 
    ('Customer Satisfaction Rate', 'Percentage of satisfied customers based on survey responses', 'Ratio', 'Month', 'Snowflake', 
     'SELECT DATE_TRUNC(''month'', survey_date) as date, COUNT(*) FILTER (WHERE rating >= 4) as numerator, COUNT(*) as denominator, ROUND(COUNT(*) FILTER (WHERE rating >= 4) * 100.0 / COUNT(*), 2) as display_value FROM customer_surveys GROUP BY DATE_TRUNC(''month'', survey_date)'),
    ('Total Revenue', 'Monthly total revenue from all sales', 'Value', 'Month', 'Snowflake', 
     'SELECT DATE_TRUNC(''month'', order_date) as date, SUM(order_total) as display_value FROM orders WHERE order_status = ''completed'' GROUP BY DATE_TRUNC(''month'', order_date)'),
    ('Active Users', 'Daily count of active users', 'Value', 'Day', 'Snowflake', 
     'SELECT DATE_TRUNC(''day'', login_date) as date, COUNT(DISTINCT user_id) as display_value FROM user_sessions GROUP BY DATE_TRUNC(''day'', login_date)');

-- Sample metric values for testing
INSERT INTO metric_values (metric_id, metric_sk, date, period, numerator, denominator, display_value)
SELECT 
    md.metric_id,
    md.metric_sk,
    CURRENT_DATE - INTERVAL '1 month' * generate_series(0, 9),
    md.period,
    CASE WHEN md.metric_type = 'Ratio' THEN 80 + random() * 20 ELSE NULL END,
    CASE WHEN md.metric_type = 'Ratio' THEN 100 ELSE NULL END,
    CASE 
        WHEN md.metric_type = 'Ratio' THEN 80 + random() * 20
        ELSE 1000 + random() * 5000
    END
FROM metric_definitions md
WHERE md.current_record = TRUE;