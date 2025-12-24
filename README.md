# Transfyr.bio Proof-of-Concept Demo

Multimodal lab data harmonization system demonstrating data alignment, search, and protocol compliance tracking.

## What This Demonstrates

1. **Data Harmonization**: Combines 5 different data sources (CV, audio, sensors, equipment, protocol) into unified SQLite database
2. **Cross-Modal Search**: Search across all data types simultaneously
3. **Timeline Alignment**: View all events chronologically regardless of source
4. **Protocol Compliance**: Automated detection of experimental deviations

## Project Structure

```
.
├── harmonize_data.py       # Data pipeline - loads CSVs into SQLite
├── api.py                  # FastAPI backend with REST endpoints
├── requirements.txt        # Python dependencies
├── lab_data.db            # SQLite database (created after running pipeline)
└── data/                  # Your CSV files go here
    ├── cv_detections.csv
    ├── audio_transcript.csv
    ├── sensor_data.csv
    ├── equipment_logs.csv
    └── protocol_deviations.csv
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Data Harmonization Pipeline

**IMPORTANT**: Update the `DATA_DIR` path in `harmonize_data.py` to point to your CSV files location.

Current path in the file:
```python
DATA_DIR = r"C:\Users\smani\Downloads\files (3)"
```

Then run:
```bash
python harmonize_data.py
```

Expected output:
```
============================================================
Transfyr.bio Data Harmonization Pipeline
============================================================
✓ Database schema created
Loading CV detections...
✓ Loaded 95 CV detections
Loading audio transcripts...
✓ Loaded 52 audio transcripts
Loading sensor readings...
✓ Loaded 150 sensor readings
Loading equipment logs...
✓ Loaded 47 equipment logs
Loading protocol deviations...
✓ Loaded 21 protocol deviations

✓ All data harmonized and stored in database
```

### 3. Start the API Server

```bash
python api.py
```

The server will start on `http://localhost:8000`

API documentation automatically available at: `http://localhost:8000/docs`

## API Endpoints

### 1. Search Data
```
GET /api/search?query=incubator&limit=50
```
Search across all 5 data sources for matching text.

**Parameters:**
- `query` (required): Search text
- `start_time` (optional): Filter by start timestamp
- `end_time` (optional): Filter by end timestamp  
- `limit` (optional): Max results per source (default: 50)

**Example response:**
```json
{
  "query": "incubator",
  "total_results": 47,
  "results": {
    "cv_detections": [...],
    "audio_transcripts": [...],
    "sensor_readings": [...],
    "equipment_logs": [...],
    "protocol_deviations": [...]
  }
}
```

### 2. Timeline View
```
GET /api/timeline?start_time=2024-12-24T14:28:00.000&end_time=2024-12-24T14:32:00.000
```
Get all events in chronological order within a time range.

**Parameters:**
- `start_time` (required): ISO format timestamp
- `end_time` (required): ISO format timestamp

**Example response:**
```json
{
  "start_time": "2024-12-24T14:28:00.000",
  "end_time": "2024-12-24T14:32:00.000",
  "event_count": 156,
  "timeline": [
    {
      "timestamp": "2024-12-24T14:28:00.000",
      "source": "sensor",
      "type": "sensor",
      "sensor_id": "TEMP_INC_001",
      "value": 36.2,
      "status": "normal"
    },
    ...
  ]
}
```

### 3. Event Details
```
GET /api/event/5?source=equipment_logs
```
Get detailed information about a specific event plus related events in ±30 second window.

### 4. Statistics
```
GET /api/stats
```
Get overall dataset statistics.

## Testing the Demo

### Test Search Functionality

Search for the incubator incident:
```bash
curl "http://localhost:8000/api/search?query=incubator"
```

Search for temperature issues:
```bash
curl "http://localhost:8000/api/search?query=temperature&start_time=2024-12-24T14:25:00.000"
```

Search for critical deviations:
```bash
curl "http://localhost:8000/api/search?query=critical"
```

### Test Timeline View

View the incident period (14:28-14:32):
```bash
curl "http://localhost:8000/api/timeline?start_time=2024-12-24T14:28:00.000&end_time=2024-12-24T14:32:00.000"
```

View entire experiment:
```bash
curl "http://localhost:8000/api/timeline?start_time=2024-12-24T14:00:00.000&end_time=2024-12-24T14:30:00.000"
```

## The Incident Story

This demo features a 30-minute cell culture experiment with a critical incident:

**Timeline:**
- 14:14 - Scientist opens incubator door to retrieve samples
- 14:14-14:35 - Door accidentally left ajar for 21 minutes
- 14:25-14:30 - Temperature rises from 33°C to 39.5°C (alarm triggers)
- 14:31 - Scientist notices alarm
- 14:35 - Door finally closed
- 14:40 - Temperature recovers to normal 37°C

**Data Sources Show:**
- CV detections: Door opening/closing, scientist movements
- Audio: Scientist's realization, alarm sounds
- Sensors: Temperature/CO2 drop and spike
- Equipment logs: Door alerts, alarm escalation, recovery
- Protocol deviations: Critical violation flagged

## Key Demo Points for Transfyr

1. **Multimodal Alignment**: All 5 data sources reference the same incident from different angles
2. **Automated Detection**: Protocol deviation system automatically flagged the door incident as critical
3. **Searchability**: Can query "incubator", "temperature", "door", "alarm" and get relevant results across all sources
4. **Reproducibility**: Complete timeline makes experiment reproducible and auditable
5. **Automation Potential**: Shows path to automated protocol validation and real-time monitoring

## Next Steps (For Tomorrow)

Build React frontend that:
1. Provides search interface
2. Displays aligned multimodal results
3. Shows timeline visualization
4. Highlights protocol deviations

## Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: SQLite
- **Data Processing**: Pandas
- **API Docs**: Auto-generated with Swagger/OpenAPI

## Notes

- Database file `lab_data.db` is created automatically when you run the harmonization pipeline
- All timestamps are in ISO 8601 format
- The demo uses synthetic data that simulates realistic lab scenarios
- CORS is enabled for frontend development (restrict in production)
