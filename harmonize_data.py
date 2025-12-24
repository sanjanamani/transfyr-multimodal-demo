"""
Data Harmonization Pipeline for Transfyr.bio Demo
Loads multimodal lab data and harmonizes by timestamp into SQLite database
"""

import sqlite3
import pandas as pd
from datetime import datetime
from pathlib import Path

class LabDataHarmonizer:
    def __init__(self, db_path='lab_data.db'):
        """Initialize the harmonizer with database connection"""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
    
    def create_tables(self):
        """Create database schema for all data types"""
        cursor = self.conn.cursor()
        
        # Computer Vision Detections
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cv_detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                frame_number INTEGER,
                object_class TEXT,
                confidence REAL,
                bbox_x1 INTEGER,
                bbox_y1 INTEGER,
                bbox_x2 INTEGER,
                bbox_y2 INTEGER,
                action_detected TEXT,
                hand_position TEXT
            )
        ''')
        
        # Audio Transcripts
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audio_transcripts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                speaker TEXT,
                transcript TEXT,
                confidence REAL,
                audio_event TEXT
            )
        ''')
        
        # Sensor Data
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                sensor_id TEXT,
                sensor_type TEXT,
                location TEXT,
                reading_value REAL,
                reading_unit TEXT,
                status TEXT
            )
        ''')
        
        # Equipment Logs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS equipment_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                equipment_id TEXT,
                equipment_type TEXT,
                event_type TEXT,
                state TEXT,
                parameters TEXT,
                operator_id TEXT
            )
        ''')
        
        # Protocol Deviations
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS protocol_deviations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                protocol_step TEXT,
                expected_action TEXT,
                actual_action TEXT,
                expected_duration TEXT,
                actual_duration TEXT,
                deviation_type TEXT,
                severity TEXT,
                auto_detected TEXT,
                notes TEXT
            )
        ''')
        
        # Create indexes for faster timestamp queries
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_cv_timestamp ON cv_detections(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_audio_timestamp ON audio_transcripts(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sensor_timestamp ON sensor_readings(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_equipment_timestamp ON equipment_logs(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_protocol_timestamp ON protocol_deviations(timestamp)')
        
        self.conn.commit()
        print("✓ Database schema created")
    
    def load_csv_data(self, data_dir):
        """Load all CSV files and insert into database"""
        data_dir = Path(data_dir)
        
        # Load Computer Vision detections
        print("Loading CV detections...")
        cv_df = pd.read_csv(data_dir / 'cv_detections.csv')
        cv_df.to_sql('cv_detections', self.conn, if_exists='replace', index=False)
        print(f"✓ Loaded {len(cv_df)} CV detections")
        
        # Load Audio transcripts
        print("Loading audio transcripts...")
        audio_df = pd.read_csv(data_dir / 'audio_transcript.csv')
        audio_df.to_sql('audio_transcripts', self.conn, if_exists='replace', index=False)
        print(f"✓ Loaded {len(audio_df)} audio transcripts")
        
        # Load Sensor data
        print("Loading sensor readings...")
        sensor_df = pd.read_csv(data_dir / 'sensor_data.csv')
        sensor_df.to_sql('sensor_readings', self.conn, if_exists='replace', index=False)
        print(f"✓ Loaded {len(sensor_df)} sensor readings")
        
        # Load Equipment logs
        print("Loading equipment logs...")
        equipment_df = pd.read_csv(data_dir / 'equipment_logs.csv')
        equipment_df.to_sql('equipment_logs', self.conn, if_exists='replace', index=False)
        print(f"✓ Loaded {len(equipment_df)} equipment logs")
        
        # Load Protocol deviations
        print("Loading protocol deviations...")
        protocol_df = pd.read_csv(data_dir / 'protocol_deviations.csv')
        protocol_df.to_sql('protocol_deviations', self.conn, if_exists='replace', index=False)
        print(f"✓ Loaded {len(protocol_df)} protocol deviations")
        
        self.conn.commit()
        print("\n✓ All data harmonized and stored in database")
    
    def search_all_data(self, query_text, start_time=None, end_time=None, limit=50):
        """
        Search across all data sources for matching text
        Returns aligned results by timestamp
        """
        cursor = self.conn.cursor()
        results = {
            'cv_detections': [],
            'audio_transcripts': [],
            'sensor_readings': [],
            'equipment_logs': [],
            'protocol_deviations': []
        }
        
        # Build time filter
        time_filter = ""
        if start_time and end_time:
            time_filter = f"AND timestamp BETWEEN '{start_time}' AND '{end_time}'"
        elif start_time:
            time_filter = f"AND timestamp >= '{start_time}'"
        elif end_time:
            time_filter = f"AND timestamp <= '{end_time}'"
        
        # Search CV detections
        cursor.execute(f'''
            SELECT * FROM cv_detections 
            WHERE (object_class LIKE ? OR action_detected LIKE ?)
            {time_filter}
            ORDER BY timestamp
            LIMIT ?
        ''', (f'%{query_text}%', f'%{query_text}%', limit))
        results['cv_detections'] = cursor.fetchall()
        
        # Search audio transcripts
        cursor.execute(f'''
            SELECT * FROM audio_transcripts 
            WHERE (transcript LIKE ? OR audio_event LIKE ?)
            {time_filter}
            ORDER BY timestamp
            LIMIT ?
        ''', (f'%{query_text}%', f'%{query_text}%', limit))
        results['audio_transcripts'] = cursor.fetchall()
        
        # Search sensor readings
        cursor.execute(f'''
            SELECT * FROM sensor_readings 
            WHERE (sensor_id LIKE ? OR sensor_type LIKE ? OR location LIKE ? OR status LIKE ?)
            {time_filter}
            ORDER BY timestamp
            LIMIT ?
        ''', (f'%{query_text}%', f'%{query_text}%', f'%{query_text}%', f'%{query_text}%', limit))
        results['sensor_readings'] = cursor.fetchall()
        
        # Search equipment logs
        cursor.execute(f'''
            SELECT * FROM equipment_logs 
            WHERE (equipment_id LIKE ? OR equipment_type LIKE ? OR event_type LIKE ? OR state LIKE ?)
            {time_filter}
            ORDER BY timestamp
            LIMIT ?
        ''', (f'%{query_text}%', f'%{query_text}%', f'%{query_text}%', f'%{query_text}%', limit))
        results['equipment_logs'] = cursor.fetchall()
        
        # Search protocol deviations
        cursor.execute(f'''
            SELECT * FROM protocol_deviations 
            WHERE (protocol_step LIKE ? OR expected_action LIKE ? OR actual_action LIKE ? 
                   OR deviation_type LIKE ? OR severity LIKE ?)
            {time_filter}
            ORDER BY timestamp
            LIMIT ?
        ''', (f'%{query_text}%', f'%{query_text}%', f'%{query_text}%', 
              f'%{query_text}%', f'%{query_text}%', limit))
        results['protocol_deviations'] = cursor.fetchall()
        
        return results
    
    def get_timeline(self, start_time, end_time):
        """Get all events in a time range, aligned chronologically"""
        cursor = self.conn.cursor()
        
        # Get all events in time range
        timeline = []
        
        # CV detections
        cursor.execute('''
            SELECT timestamp, 'cv_detection' as source, object_class, action_detected 
            FROM cv_detections 
            WHERE timestamp BETWEEN ? AND ?
        ''', (start_time, end_time))
        for row in cursor.fetchall():
            timeline.append({
                'timestamp': row[0],
                'source': row[1],
                'description': f"{row[2]} - {row[3]}"
            })
        
        # Audio transcripts
        cursor.execute('''
            SELECT timestamp, 'audio' as source, speaker, transcript 
            FROM audio_transcripts 
            WHERE timestamp BETWEEN ? AND ?
        ''', (start_time, end_time))
        for row in cursor.fetchall():
            timeline.append({
                'timestamp': row[0],
                'source': row[1],
                'description': f"{row[2]}: {row[3][:100]}..."
            })
        
        # Sensor readings
        cursor.execute('''
            SELECT timestamp, 'sensor' as source, sensor_id, reading_value, reading_unit, status
            FROM sensor_readings 
            WHERE timestamp BETWEEN ? AND ?
        ''', (start_time, end_time))
        for row in cursor.fetchall():
            timeline.append({
                'timestamp': row[0],
                'source': row[1],
                'description': f"{row[2]}: {row[3]} {row[4]} ({row[5]})"
            })
        
        # Equipment logs
        cursor.execute('''
            SELECT timestamp, 'equipment' as source, equipment_id, event_type, state
            FROM equipment_logs 
            WHERE timestamp BETWEEN ? AND ?
        ''', (start_time, end_time))
        for row in cursor.fetchall():
            timeline.append({
                'timestamp': row[0],
                'source': row[1],
                'description': f"{row[2]}: {row[3]} ({row[4]})"
            })
        
        # Protocol deviations
        cursor.execute('''
            SELECT timestamp, 'protocol' as source, protocol_step, severity, actual_action
            FROM protocol_deviations 
            WHERE timestamp BETWEEN ? AND ?
        ''', (start_time, end_time))
        for row in cursor.fetchall():
            timeline.append({
                'timestamp': row[0],
                'source': row[1],
                'description': f"{row[2]} - {row[4]} ({row[3]})"
            })
        
        # Sort by timestamp
        timeline.sort(key=lambda x: x['timestamp'])
        
        return timeline
    
    def close(self):
        """Close database connection"""
        self.conn.close()


if __name__ == "__main__":
    # Example usage
    # UPDATE THIS PATH to where you saved the CSV files
    DATA_DIR = r"data"  # Works for anyone who clones your repo
    
    print("="*60)
    print("Transfyr.bio Data Harmonization Pipeline")
    print("="*60)
    
    # Initialize harmonizer
    harmonizer = LabDataHarmonizer('lab_data.db')
    
    # Load all CSV data
    harmonizer.load_csv_data(DATA_DIR)
    
    print("\n" + "="*60)
    print("Testing Search Functionality")
    print("="*60)
    
    # Test search for "incubator"
    print("\nSearching for 'incubator'...")
    results = harmonizer.search_all_data('incubator')
    print(f"Found {len(results['cv_detections'])} CV detections")
    print(f"Found {len(results['audio_transcripts'])} audio mentions")
    print(f"Found {len(results['sensor_readings'])} sensor readings")
    print(f"Found {len(results['equipment_logs'])} equipment events")
    print(f"Found {len(results['protocol_deviations'])} protocol deviations")
    
    # Test timeline view
    print("\n" + "="*60)
    print("Testing Timeline View (Incident Period)")
    print("="*60)
    timeline = harmonizer.get_timeline(
        '2024-12-24T14:28:00.000',
        '2024-12-24T14:32:00.000'
    )
    print(f"\nFound {len(timeline)} events during incident:")
    for event in timeline[:10]:  # Show first 10
        print(f"  {event['timestamp']} [{event['source']}] {event['description'][:80]}")
    
    harmonizer.close()
    print("\n✓ Pipeline complete!")
