from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
import os
import uuid
from datetime import datetime
import logging

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'metrics_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'password'),
    'port': os.getenv('DB_PORT', '5432')
}

def get_db_connection():
    """Get database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        raise

def execute_metric_calculation(metric_id, calculation, datasource):
    """Execute metric calculation against datasource"""
    # In a real implementation, this would connect to the actual datasource
    # For demo purposes, we'll simulate the results
    logger.info(f"Executing calculation for metric {metric_id}: {calculation}")
    
    # Simulate query execution results
    mock_results = [
        {
            'date': datetime.now().date(),
            'numerator': 85.0,
            'denominator': 100.0,
            'display_value': 85.0
        }
    ]
    return mock_results

@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """Get all current metric definitions"""
    try:
        include_deleted = request.args.get('include_deleted', 'false').lower() == 'true'
        
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        query = """
            SELECT metric_id, metric_sk, metric_name, metric_definition, 
                   deleted, active, metric_type, period, datasource, calculation,
                   created_timestamp, updated_timestamp
            FROM metric_definitions 
            WHERE current_record = TRUE
        """
        
        if not include_deleted:
            query += " AND deleted = FALSE"
            
        query += " ORDER BY metric_name"
        
        cursor.execute(query)
        metrics = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify([dict(metric) for metric in metrics])
    
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/metrics/<int:metric_id>', methods=['GET'])
def get_metric(metric_id):
    """Get specific metric definition"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT metric_id, metric_sk, metric_name, metric_definition, 
                   deleted, active, metric_type, period, datasource, calculation,
                   created_timestamp, updated_timestamp
            FROM metric_definitions 
            WHERE metric_id = %s AND current_record = TRUE
        """, (metric_id,))
        
        metric = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not metric:
            return jsonify({'error': 'Metric not found'}), 404
            
        return jsonify(dict(metric))
    
    except Exception as e:
        logger.error(f"Error getting metric {metric_id}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/metrics/<int:metric_id>/values', methods=['GET'])
def get_metric_values(metric_id):
    """Get last 10 values for a metric"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT metric_id, date, calculation_timestamp, period,
                   numerator, denominator, display_value
            FROM metric_values 
            WHERE metric_id = %s 
            ORDER BY date DESC 
            LIMIT 10
        """, (metric_id,))
        
        values = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify([dict(value) for value in values])
    
    except Exception as e:
        logger.error(f"Error getting metric values for {metric_id}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/metrics', methods=['POST'])
def create_metric():
    """Create new metric definition"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['metric_name', 'metric_type', 'period', 'datasource', 'calculation']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate metric_type and period
        if data['metric_type'] not in ['Ratio', 'Value']:
            return jsonify({'error': 'metric_type must be "Ratio" or "Value"'}), 400
        
        if data['period'] not in ['Day', 'Week', 'Month', 'Quarter', 'Year']:
            return jsonify({'error': 'Invalid period'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            INSERT INTO metric_definitions 
            (metric_name, metric_definition, metric_type, period, datasource, calculation, active)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING metric_id, metric_sk
        """, (
            data['metric_name'],
            data.get('metric_definition', ''),
            data['metric_type'],
            data['period'],
            data['datasource'],
            data['calculation'],
            data.get('active', True)
        ))
        
        result = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"Created new metric: {result['metric_id']}")
        return jsonify({'metric_id': result['metric_id'], 'metric_sk': str(result['metric_sk'])})
    
    except Exception as e:
        logger.error(f"Error creating metric: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/metrics/<int:metric_id>', methods=['PUT'])
def update_metric(metric_id):
    """Update metric definition (creates new version)"""
    try:
        data = request.json
        
        # Get current metric to copy metric_id
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT metric_id FROM metric_definitions 
            WHERE metric_id = %s AND current_record = TRUE
        """, (metric_id,))
        
        current_metric = cursor.fetchone()
        if not current_metric:
            return jsonify({'error': 'Metric not found'}), 404
        
        # Insert new version
        cursor.execute("""
            INSERT INTO metric_definitions 
            (metric_id, metric_name, metric_definition, metric_type, period, 
             datasource, calculation, active, deleted)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING metric_sk
        """, (
            metric_id,
            data['metric_name'],
            data.get('metric_definition', ''),
            data['metric_type'],
            data['period'],
            data['datasource'],
            data['calculation'],
            data.get('active', True),
            data.get('deleted', False)
        ))
        
        result = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"Updated metric: {metric_id}")
        return jsonify({'metric_id': metric_id, 'metric_sk': str(result['metric_sk'])})
    
    except Exception as e:
        logger.error(f"Error updating metric {metric_id}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/metrics/<int:metric_id>/execute', methods=['POST'])
def execute_metric(metric_id):
    """Execute metric calculation and store results"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Get metric definition
        cursor.execute("""
            SELECT metric_sk, metric_type, period, datasource, calculation, active
            FROM metric_definitions 
            WHERE metric_id = %s AND current_record = TRUE
        """, (metric_id,))
        
        metric = cursor.fetchone()
        if not metric:
            return jsonify({'error': 'Metric not found'}), 404
        
        if not metric['active']:
            return jsonify({'error': 'Metric is not active'}), 400
        
        # Execute calculation
        results = execute_metric_calculation(metric_id, metric['calculation'], metric['datasource'])
        
        # Store results
        for result in results:
            cursor.execute("""
                INSERT INTO metric_values 
                (metric_id, metric_sk, date, period, numerator, denominator, display_value)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                metric_id,
                metric['metric_sk'],
                result['date'],
                metric['period'],
                result.get('numerator'),
                result.get('denominator'),
                result['display_value']
            ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"Executed metric {metric_id}, stored {len(results)} values")
        return jsonify({'message': f'Stored {len(results)} values for metric {metric_id}'})
    
    except Exception as e:
        logger.error(f"Error executing metric {metric_id}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/')
def index():
    """Serve the main UI"""
    return render_template('index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)