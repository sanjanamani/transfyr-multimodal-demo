"""
FastAPI Backend for Transfyr.bio Demo
Provides REST API endpoints for searching and querying harmonized lab data
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List, Dict, Any
import sqlite3
from datetime import datetime
import uvicorn

app = FastAPI(
    title="Transfyr.bio Lab Data API",
    description="Multimodal lab data harmonization and search API",
    version="1.0.0"
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection
DB_PATH = 'lab_data.db'

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn


@app.get("/")
def read_root():
    """Health check endpoint"""
    return {
        "status": "online",
        "message": "Transfyr.bio Lab Data API",
        "version": "1.0.0"
    }


@app.get("/api/search")
def search_data(
    query: str = Query(..., description="Search query text"),
    start_time: Optional[str] = Query(None, description="Start timestamp (ISO format)"),
    end_time: Optional[str] = Query(None, description="End timestamp (ISO format)"),
    limit: int = Query(50, ge=1, le=200, description="Maximum results per source")
):
    """
    Search across all data sources for matching text
    
    Returns results from all 5 data sources aligned by timestamp
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Build time filter
    time_filter = ""
    params_base = [f'%{query}%']
    
    if start_time and end_time:
        time_filter = "AND timestamp BETWEEN ? AND ?"
        params_base.extend([start_time, end_time])
    elif start_time:
        time_filter = "AND timestamp >= ?"
        params_base.append(start_time)
    elif end_time:
        time_filter = "AND timestamp <= ?"
        params_base.append(end_time)
    
    results = {}
    
    # Search CV detections
    cursor.execute(f'''
        SELECT * FROM cv_detections 
        WHERE (object_class LIKE ? OR action_detected LIKE ?)
        {time_filter}
        ORDER BY timestamp
        LIMIT ?
    ''', [f'%{query}%', f'%{query}%'] + params_base[1:] + [limit])
    results['cv_detections'] = [dict(row) for row in cursor.fetchall()]
    
    # Search audio transcripts
    cursor.execute(f'''
        SELECT * FROM audio_transcripts 
        WHERE (transcript LIKE ? OR audio_event LIKE ?)
        {time_filter}
        ORDER BY timestamp
        LIMIT ?
    ''', [f'%{query}%', f'%{query}%'] + params_base[1:] + [limit])
    results['audio_transcripts'] = [dict(row) for row in cursor.fetchall()]
    
    # Search sensor readings
    cursor.execute(f'''
        SELECT * FROM sensor_readings 
        WHERE (sensor_id LIKE ? OR sensor_type LIKE ? OR location LIKE ? OR status LIKE ?)
        {time_filter}
        ORDER BY timestamp
        LIMIT ?
    ''', [f'%{query}%'] * 4 + params_base[1:] + [limit])
    results['sensor_readings'] = [dict(row) for row in cursor.fetchall()]
    
    # Search equipment logs
    cursor.execute(f'''
        SELECT * FROM equipment_logs 
        WHERE (equipment_id LIKE ? OR equipment_type LIKE ? OR event_type LIKE ? OR state LIKE ?)
        {time_filter}
        ORDER BY timestamp
        LIMIT ?
    ''', [f'%{query}%'] * 4 + params_base[1:] + [limit])
    results['equipment_logs'] = [dict(row) for row in cursor.fetchall()]
    
    # Search protocol deviations
    cursor.execute(f'''
        SELECT * FROM protocol_deviations 
        WHERE (protocol_step LIKE ? OR expected_action LIKE ? OR actual_action LIKE ? 
               OR deviation_type LIKE ? OR severity LIKE ?)
        {time_filter}
        ORDER BY timestamp
        LIMIT ?
    ''', [f'%{query}%'] * 5 + params_base[1:] + [limit])
    results['protocol_deviations'] = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    # Calculate total results
    total_results = sum(len(v) for v in results.values())
    
    return {
        "query": query,
        "start_time": start_time,
        "end_time": end_time,
        "total_results": total_results,
        "results": results
    }


@app.get("/api/timeline")
def get_timeline(
    start_time: str = Query(..., description="Start timestamp (ISO format)"),
    end_time: str = Query(..., description="End timestamp (ISO format)")
):
    """
    Get chronological timeline of all events in a time range
    
    Returns all events from all sources sorted by timestamp
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    timeline = []
    
    # CV detections
    cursor.execute('''
        SELECT timestamp, 'cv_detection' as source, object_class, action_detected, confidence,
               bbox_x1, bbox_y1, bbox_x2, bbox_y2
        FROM cv_detections 
        WHERE timestamp BETWEEN ? AND ?
        ORDER BY timestamp
    ''', (start_time, end_time))
    for row in cursor.fetchall():
        timeline.append({
            'timestamp': row[0],
            'source': row[1],
            'type': 'visual',
            'object': row[2],
            'action': row[3],
            'confidence': row[4],
            'bbox': [row[5], row[6], row[7], row[8]]
        })
    
    # Audio transcripts
    cursor.execute('''
        SELECT timestamp, 'audio' as source, speaker, transcript, audio_event, confidence
        FROM audio_transcripts 
        WHERE timestamp BETWEEN ? AND ?
        ORDER BY timestamp
    ''', (start_time, end_time))
    for row in cursor.fetchall():
        timeline.append({
            'timestamp': row[0],
            'source': row[1],
            'type': 'audio',
            'speaker': row[2],
            'transcript': row[3],
            'event': row[4],
            'confidence': row[5]
        })
    
    # Sensor readings
    cursor.execute('''
        SELECT timestamp, 'sensor' as source, sensor_id, sensor_type, location,
               reading_value, reading_unit, status
        FROM sensor_readings 
        WHERE timestamp BETWEEN ? AND ?
        ORDER BY timestamp
    ''', (start_time, end_time))
    for row in cursor.fetchall():
        timeline.append({
            'timestamp': row[0],
            'source': row[1],
            'type': 'sensor',
            'sensor_id': row[2],
            'sensor_type': row[3],
            'location': row[4],
            'value': row[5],
            'unit': row[6],
            'status': row[7]
        })
    
    # Equipment logs
    cursor.execute('''
        SELECT timestamp, 'equipment' as source, equipment_id, equipment_type,
               event_type, state, parameters, operator_id
        FROM equipment_logs 
        WHERE timestamp BETWEEN ? AND ?
        ORDER BY timestamp
    ''', (start_time, end_time))
    for row in cursor.fetchall():
        timeline.append({
            'timestamp': row[0],
            'source': row[1],
            'type': 'equipment',
            'equipment_id': row[2],
            'equipment_type': row[3],
            'event': row[4],
            'state': row[5],
            'parameters': row[6],
            'operator': row[7]
        })
    
    # Protocol deviations
    cursor.execute('''
        SELECT timestamp, 'protocol' as source, protocol_step, expected_action,
               actual_action, deviation_type, severity, notes
        FROM protocol_deviations 
        WHERE timestamp BETWEEN ? AND ?
        ORDER BY timestamp
    ''', (start_time, end_time))
    for row in cursor.fetchall():
        timeline.append({
            'timestamp': row[0],
            'source': row[1],
            'type': 'protocol',
            'step': row[2],
            'expected': row[3],
            'actual': row[4],
            'deviation': row[5],
            'severity': row[6],
            'notes': row[7]
        })
    
    # Sort by timestamp
    timeline.sort(key=lambda x: x['timestamp'])
    
    conn.close()
    
    return {
        "start_time": start_time,
        "end_time": end_time,
        "event_count": len(timeline),
        "timeline": timeline
    }


@app.get("/api/event/{event_id}")
def get_event_detail(
    event_id: int,
    source: str = Query(..., description="Data source: cv_detections, audio_transcripts, sensor_readings, equipment_logs, protocol_deviations")
):
    """
    Get detailed information about a specific event
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Validate source
    valid_sources = ['cv_detections', 'audio_transcripts', 'sensor_readings', 
                     'equipment_logs', 'protocol_deviations']
    if source not in valid_sources:
        raise HTTPException(status_code=400, detail=f"Invalid source. Must be one of: {valid_sources}")
    
    # Get event
    cursor.execute(f'SELECT * FROM {source} WHERE id = ?', (event_id,))
    row = cursor.fetchone()
    
    if not row:
        raise HTTPException(status_code=404, detail="Event not found")
    
    event = dict(row)
    
    # Get related events in ±30 second window
    timestamp = event['timestamp']
    cursor.execute('''
        SELECT 'cv_detection' as source, COUNT(*) as count
        FROM cv_detections
        WHERE timestamp BETWEEN datetime(?, '-30 seconds') AND datetime(?, '+30 seconds')
        UNION ALL
        SELECT 'audio' as source, COUNT(*) as count
        FROM audio_transcripts
        WHERE timestamp BETWEEN datetime(?, '-30 seconds') AND datetime(?, '+30 seconds')
        UNION ALL
        SELECT 'sensor' as source, COUNT(*) as count
        FROM sensor_readings
        WHERE timestamp BETWEEN datetime(?, '-30 seconds') AND datetime(?, '+30 seconds')
        UNION ALL
        SELECT 'equipment' as source, COUNT(*) as count
        FROM equipment_logs
        WHERE timestamp BETWEEN datetime(?, '-30 seconds') AND datetime(?, '+30 seconds')
        UNION ALL
        SELECT 'protocol' as source, COUNT(*) as count
        FROM protocol_deviations
        WHERE timestamp BETWEEN datetime(?, '-30 seconds') AND datetime(?, '+30 seconds')
    ''', [timestamp] * 10)
    
    related_counts = {row[0]: row[1] for row in cursor.fetchall()}
    
    conn.close()
    
    return {
        "event": event,
        "related_events": related_counts,
        "source": source
    }


@app.get("/api/stats")
def get_statistics():
    """
    Get overall statistics about the dataset
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    stats = {}
    
    # Count records in each table
    cursor.execute('SELECT COUNT(*) FROM cv_detections')
    stats['cv_detections_count'] = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM audio_transcripts')
    stats['audio_transcripts_count'] = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM sensor_readings')
    stats['sensor_readings_count'] = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM equipment_logs')
    stats['equipment_logs_count'] = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM protocol_deviations')
    stats['protocol_deviations_count'] = cursor.fetchone()[0]
    
    # Get time range
    cursor.execute('''
        SELECT MIN(timestamp), MAX(timestamp) FROM (
            SELECT timestamp FROM cv_detections
            UNION ALL SELECT timestamp FROM audio_transcripts
            UNION ALL SELECT timestamp FROM sensor_readings
            UNION ALL SELECT timestamp FROM equipment_logs
            UNION ALL SELECT timestamp FROM protocol_deviations
        )
    ''')
    start, end = cursor.fetchone()
    stats['time_range'] = {'start': start, 'end': end}
    
    # Count critical events
    cursor.execute("SELECT COUNT(*) FROM protocol_deviations WHERE severity = 'critical'")
    stats['critical_deviations'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM sensor_readings WHERE status IN ('warning', 'alert')")
    stats['sensor_alerts'] = cursor.fetchone()[0]
    
    conn.close()
    
    return stats


if __name__ == "__main__":
    print("Starting Transfyr.bio API server...")
    print("API documentation available at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
