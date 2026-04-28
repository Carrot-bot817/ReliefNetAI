# ReliefNet Project Setup & Testing Guide

## Project Overview
ReliefNet is a disaster relief coordination system with:
- **Backend**: FastAPI-based REST API (Python)
- **Frontend**: HTML/CSS/JavaScript dashboard
- **Database**: SQLite with demo data
- **AI Features**: OpenAI integration for emergency decision-making
- **Weather Monitoring**: Automatic disaster risk detection
- **SMS Integration**: Twilio-based citizen alerts and responses

## Prerequisites
- Python 3.11+
- Windows Command Prompt or PowerShell
- Internet connection (for weather API and OpenAI)

---

## Step 1: Create Virtual Environment

**From Command Prompt:**
```cmd
cd C:\ReliefNet
py -m venv .venv
.venv\Scripts\activate
```

**Expected Output:**
```
(.venv) C:\ReliefNet>
```

---

## Step 2: Install Dependencies

```cmd
pip install -r requirements.txt
```

**Dependencies installed:**
- `fastapi==0.115.6` - Web framework
- `uvicorn[standard]==0.34.0` - ASGI server
- `requests==2.32.3` - HTTP library
- `openai==1.59.7` - AI decision-making
- `twilio==9.4.1` - SMS provider
- `python-dotenv==1.0.1` - Environment configuration

**Expected Output:**
```
Successfully installed fastapi-0.115.6 uvicorn-0.34.0 requests-0.32.3 ... (and 20+ dependencies)
```

---

## Step 3: Verify Database Setup

The database (`reliefnet.sqlite3`) is **automatically initialized** when the backend starts. It includes:

### Schema Created:
- **citizens**: Citizens with emergency contacts (phone, lat/lon)
- **facilities**: Hospitals, shelters, and relief centers
- **disasters**: Disaster event records
- **alerts**: Sent SMS alerts to citizens
- **reports**: Citizen responses and safety status
- **agent_events**: Weather monitoring history

### Demo Data Seeded:
**Citizens (5 contacts):**
- Mohammed Akmal (+918978517039) - Bangalore
- Kashif (+919381664142) - Bangalore
- Hafeez (+917569050294) - Bangalore
- Abdullah (+919959182276) - Delhi
- Wasay (+918019573667) - Mumbai

**Facilities (4 locations):**
- Victoria Hospital (Bangalore)
- Indiranagar Emergency Clinic (Bangalore)
- Koramangala Relief Shelter (Bangalore)
- Central Delhi Relief Camp (Delhi)

---

## Step 4: Start the Backend Server

```cmd
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

The `--reload` flag enables auto-restart on code changes (useful for development).

---

## Step 5: Test API Endpoints (From Another Terminal)

**Keep the server running in the first terminal and open a new Command Prompt**

### Test 1: Root Status
```cmd
curl http://127.0.0.1:8000/
```
**Expected Response:**
```json
{"status":"ReliefNet API running","version":"1.0.0"}
```

### Test 2: List Citizens
```cmd
curl http://127.0.0.1:8000/citizens
```
**Expected Response:**
```json
[
  {"name":"Mohammed Akmal","phone":"+918978517039","latitude":12.9716,"longitude":77.5946},
  {"name":"Kashif","phone":"+919381664142","latitude":12.9719,"longitude":77.6412},
  ...
]
```

### Test 3: List Facilities
```cmd
curl http://127.0.0.1:8000/facilities
```
**Expected Response:**
```json
[
  {"name":"Victoria Hospital","type":"hospital","latitude":12.9652,"longitude":77.5869,"pincode":"560001"},
  ...
]
```

### Test 4: List Alerts
```cmd
curl http://127.0.0.1:8000/alerts
```
**Expected Response:**
```json
[]
```
(Empty until alerts are sent)

### Test 5: List Reports
```cmd
curl http://127.0.0.1:8000/reports
```
**Expected Response:**
```json
[]
```
(Empty until citizens submit reports)

### Test 6: Weather Agent Status
```cmd
curl http://127.0.0.1:8000/agent/status
```
**Expected Response:**
```json
{
  "enabled":true,
  "poll_seconds":300,
  "monitor":{
    "latitude":12.9716,
    "longitude":77.5946,
    "radius_km":8,
    "forecast_hours":24,
    "cooldown_minutes":60
  },
  "recent_events":[]
}
```

---

## Step 6: Test Disaster Broadcasting (Optional)

### Send a Test Disaster Alert
```cmd
curl -X POST http://127.0.0.1:8000/disasters ^
  -H "Content-Type: application/json" ^
  -d "{\"disaster_type\":\"flood\",\"latitude\":12.9716,\"longitude\":77.5946,\"radius_km\":5,\"pincode\":\"560001\",\"instruction\":\"Move to higher ground\"}"
```

**Expected Response:**
```json
{
  "pincode":"560001",
  "radius_km":5,
  "alerts":[
    {
      "name":"Mohammed Akmal",
      "phone":"+918978517039",
      "latitude":12.9716,
      "longitude":77.5946,
      "distance_km":0.0,
      "message":"DISASTER ALERT: FLOOD in 560001. Move to higher ground",
      "provider_status":"queued"
    },
    ...
  ]
}
```

(Note: SMS won't actually send without Twilio credentials, but the API will return `provider_status: "queued"`)

---

## Step 7: Access the Frontend Dashboard

Open your browser:
```
http://127.0.0.1:8000/index.html
```

(Note: The frontend is served as static files by the web server)

---

## Configuration

### Environment Variables
Create or edit `.env` file (optional):
```env
RELIEFNET_DB=reliefnet.sqlite3
WEATHER_AGENT_ENABLED=true
WEATHER_AGENT_POLL_SECONDS=300
WEATHER_MONITOR_LATITUDE=12.9716
WEATHER_MONITOR_LONGITUDE=77.5946
WEATHER_MONITOR_RADIUS_KM=8
WEATHER_MONITOR_FORECAST_HOURS=24
WEATHER_ALERT_COOLDOWN_MINUTES=60

# Optional: For production features
OPENAI_API_KEY=your_key_here
GOOGLE_MAPS_API_KEY=your_key_here
TWILIO_ACCOUNT_SID=your_sid_here
TWILIO_AUTH_TOKEN=your_token_here
TWILIO_FROM_NUMBER=+10000000000
TWILIO_VALIDATE_SIGNATURE=false
```

---

## Project Structure
```
C:\ReliefNet\
├── backend/
│   ├── main.py              # FastAPI app with all endpoints
│   ├── config.py            # Configuration management
│   ├── database.py          # SQLite setup & demo data
│   ├── agent.py             # AI decision-making logic
│   ├── weather.py           # Weather API integration
│   ├── location.py          # Geographic calculations
│   ├── sms.py               # Twilio SMS integration
│   ├── schemas.py           # Data validation models
│   └── __init__.py
├── index.html               # Frontend dashboard
├── app.js                   # Frontend JavaScript
├── styles.css               # Frontend CSS
├── reliefnet.sqlite3        # Database (auto-created)
├── requirements.txt         # Python dependencies
├── .env                     # Configuration (optional)
├── .env.example             # Example env file
└── README.md                # Project documentation
```

---

## API Endpoints

### GET Endpoints
| Endpoint | Description |
|----------|-------------|
| `GET /` | API status (newly added) |
| `GET /health` | Health check |
| `GET /citizens` | List all citizens |
| `GET /facilities` | List all facilities |
| `GET /alerts` | List all sent alerts |
| `GET /reports` | List citizen reports (sorted by priority) |
| `GET /agent/status` | Weather monitoring status & history |

### POST Endpoints
| Endpoint | Description |
|----------|-------------|
| `POST /disasters` | Broadcast disaster alert |
| `POST /weather/check` | Manual weather risk check |
| `POST /sms/inbound` | Process SMS response from citizen |
| `POST /reports/from-form` | Submit report via form |

---

## Database Tables

### citizens
```sql
id (PK), name, phone (UNIQUE), latitude, longitude
```

### facilities
```sql
id (PK), name, type, latitude, longitude, pincode
```

### disasters
```sql
id (PK), type, latitude, longitude, pincode, created_at
```

### alerts
```sql
id (PK), disaster_id (FK), name, phone, message, provider_status, created_at
```

### reports
```sql
id (PK), name, phone, latitude, longitude, status, action, response, priority, created_at
```

### agent_events
```sql
id (PK), event_key (UNIQUE), disaster_type, reason, latitude, longitude, radius_km, created_at
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'fastapi'"
**Solution:** Make sure virtual environment is activated:
```cmd
.venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: "Address already in use"
**Solution:** Port 8000 is already in use. Kill the process:
```cmd
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Issue: Database is empty
**Solution:** The database is auto-populated on first backend start. Delete and restart:
```cmd
del reliefnet.sqlite3
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### Issue: SMS not sending
**Solution:** Twilio integration requires valid credentials. Without them, SMS will show `provider_status: "queued"` but won't actually send. This is expected for testing.

### Issue: Weather agent not triggering
**Solution:** Check agent status: `curl http://127.0.0.1:8000/agent/status`
- If `enabled: false`, set `WEATHER_AGENT_ENABLED=true` in `.env`
- Agent checks weather every 300 seconds (5 minutes) by default

---

## Next Steps

1. **Add Twilio credentials** for real SMS testing
2. **Add OpenAI API key** for AI decision-making
3. **Add Google Maps API key** for reverse geocoding
4. **Deploy to production** with proper security settings
5. **Customize demo data** with real citizens and facilities

---

## Recent Changes
- ✅ Added `GET /` root endpoint to return API status
- ✅ All database tables auto-initialize on startup
- ✅ Demo data auto-seeded with 5 citizens and 4 facilities
- ✅ Weather agent configured to monitor Bangalore region (12.9716°N, 77.5946°E)

---

## Support
For issues or questions, refer to the README.md or check backend logs for error details.
