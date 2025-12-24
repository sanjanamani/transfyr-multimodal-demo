# Transfyr.bio Demo - Quick Start Guide

## 📁 Project Structure

```
transfyr-multimodal-demo/
├── index.html              # Frontend (open in browser)
├── harmonize_data.py       # Data pipeline
├── api.py                  # Backend API
├── requirements.txt        # Dependencies
├── README.md              # Full documentation
└── data/                  # Put your CSV files here
    ├── cv_detections.csv
    ├── audio_transcript.csv
    ├── sensor_data.csv
    ├── equipment_logs.csv
    └── protocol_deviations.csv
```

## 🚀 Setup (5 minutes)

### Step 1: Install Dependencies
```powershell
python -m pip install -r requirements.txt
```

### Step 2: Update Data Path
Open `harmonize_data.py` in notepad and change line 185:
```python
DATA_DIR = r"C:\Users\smani\Downloads\files (3)"  # Change this to your CSV folder path
```

### Step 3: Run Data Pipeline
```powershell
python harmonize_data.py
```

Expected output:
```
✓ Database schema created
✓ Loaded 99 CV detections
✓ Loaded 72 audio transcripts
...
✓ Pipeline complete!
```

This creates `lab_data.db` in your folder.

### Step 4: Start Backend API
```powershell
python api.py
```

Keep this running! You should see:
```
INFO: Uvicorn running on http://0.0.0.0:8000
```

### Step 5: Open Frontend
Double-click `index.html` to open in your browser.

## ✅ Test It Works

1. In the browser, click the Search tab
2. Search for "incubator"
3. You should see results across all 5 data sources

## 🎯 Demo Script for Transfyr

### 1. Show the Search (2 min)
- Search "incubator" → shows incident across all sources
- Search "critical" → highlights protocol violations
- Search "temperature" → sensor alerts
- **Point out**: "All 5 data sources searched simultaneously"

### 2. Show the Timeline (2 min)
- Click Timeline tab
- Select "Incident (14:28-14:32)" preset
- Scroll through events
- **Point out**: "Everything aligned chronologically - CV saw the door, audio heard the alarm, sensors measured temp spike"

### 3. Show the Stats (1 min)
- Click Statistics tab
- Point to critical deviations count
- **Point out**: "Automated protocol compliance - the system flagged the door violation without human intervention"

### 4. Explain the Value (1 min)
"This demonstrates three core capabilities:
1. **Data Harmonization** - 5 different sources unified into one searchable database
2. **Reproducibility** - Complete timeline makes experiments auditable
3. **Automation** - Protocol deviations detected automatically in real-time"

## 🔧 Troubleshooting

**Problem**: Frontend shows nothing
- **Fix**: Make sure `python api.py` is running
- Check browser console (F12) for errors

**Problem**: "pip not recognized"
- **Fix**: Use `python -m pip install -r requirements.txt`

**Problem**: Pandas won't install
- **Fix**: Use `python -m pip install pandas==2.0.3`

**Problem**: Can't find CSV files
- **Fix**: Update DATA_DIR path in harmonize_data.py to your actual folder

## 📝 Key Files Explained

- **index.html**: Single-page React app, no build needed
- **api.py**: FastAPI backend with 4 endpoints
- **harmonize_data.py**: Loads CSVs into SQLite database
- **lab_data.db**: SQLite database (auto-created)

## 🌐 API Endpoints

All at `http://localhost:8000`:

- `GET /api/search?query=incubator` - Search all sources
- `GET /api/timeline?start_time=...&end_time=...` - Get timeline
- `GET /api/stats` - Dataset statistics
- `GET /docs` - Interactive API documentation

## 💡 The Demo Story

30-minute cell culture experiment where:
- 14:14 - Scientist opens incubator, accidentally leaves door ajar
- 14:14-14:35 - Door open for 21 minutes
- 14:28-14:30 - Temperature spikes to 39.5°C, alarm triggers
- 14:31 - Scientist notices and fixes it
- 14:35 - Door closed, temperature recovers

All captured across 5 data modalities showing how Transfyr's harmonization works.

## ✨ You're Ready!

Everything is set up. Just:
1. Run `python api.py`
2. Open `index.html`
3. Start demoing!

Good luck with the application! 🚀
