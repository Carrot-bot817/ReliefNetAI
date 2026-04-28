# ReliefNet - Disaster Relief Coordination System

A real-time disaster management platform that coordinates emergency response through SMS, weather monitoring, and intelligent routing.

## 🎯 Project Overview

ReliefNet is designed to:
- **Monitor** weather patterns and detect disaster risks in real-time
- **Alert** citizens within affected areas via SMS
- **Track** citizen safety status and location
- **Coordinate** relief efforts through hospitals and shelters
- **Decide** optimal relief routing using AI

## 📁 Project Structure

```
C:\ReliefNet/
├── backend/                    # FastAPI REST API
│   ├── main.py                 # All API endpoints
│   ├── config.py               # Configuration & environment variables
│   ├── database.py             # SQLite initialization & demo data
│   ├── agent.py                # AI decision-making logic
│   ├── weather.py              # Open-Meteo weather API integration
│   ├── location.py             # Haversine distance calculations
│   ├── sms.py                  # Twilio SMS integration
│   ├── schemas.py              # Pydantic data validation
│   └── __init__.py
├── frontend/
│   ├── index.html              # Government dashboard UI
│   ├── app.js                  # Frontend JavaScript logic
│   └── styles.css              # Responsive styling
├── reliefnet.sqlite3           # SQLite database (auto-created)
├── requirements.txt            # Python dependencies
├── .env.example                # Example environment file
├── SETUP_GUIDE.md              # Complete setup instructions
├── SETUP_STATUS.md             # Setup verification report
├── test-endpoints.bat          # Windows batch testing script
├── test-endpoints.ps1          # PowerShell testing script
└── README.md                   # This file
```

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+** (Windows)
- **Internet connection** (for weather API)
- **Command Prompt or PowerShell**

### 1. Create Virtual Environment
```cmd
cd C:\ReliefNet
py -m venv .venv
.venv\Scripts\activate
```

### 2. Install Dependencies
```cmd
pip install -r requirements.txt
```

Dependencies:
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `requests` - HTTP library
- `openai` - AI decision-making
- `twilio` - SMS provider
- `python-dotenv` - Configuration

### 3. Start Backend
```cmd
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### 4. Test APIs (New Terminal)
```cmd
# Option A: Batch script
test-endpoints.bat

# Option B: PowerShell script
.\test-endpoints.ps1

# Option C: Manual curl
curl http://127.0.0.1:8000/
curl http://127.0.0.1:8000/citizens
curl http://127.0.0.1:8000/facilities
```

### 5. Open Dashboard
```
http://127.0.0.1:8000/index.html
```

## 📡 API Endpoints

### Health & Status
- **`GET /`** - API status
  ```json
  {"status": "ReliefNet API running", "version": "1.0.0"}
  ```

- **`GET /health`** - Health check
  ```json
  {"ok": true}
  ```

### Data Retrieval
- **`GET /citizens`** - List all citizens
  ```json
  [
    {"name": "Mohammed Akmal", "phone": "+918978517039", "latitude": 12.9716, "longitude": 77.5946},
    ...
  ]
  ```

- **`GET /facilities`** - List hospitals and shelters
  ```json
  [
    {"name": "Victoria Hospital", "type": "hospital", "latitude": 12.9652, "longitude": 77.5869, "pincode": "560001"},
    ...
  ]
  ```

- **`GET /alerts`** - List all sent SMS alerts
  ```json
  [
    {"id": 1, "name": "Mohammed", "phone": "+918978517039", "message": "DISASTER ALERT...", "created_at": "..."}
  ]
  ```

- **`GET /reports`** - List citizen safety reports
  ```json
  [
    {"id": 1, "name": "Mohammed", "status": "critical", "latitude": 12.9716, "longitude": 77.5946, "priority": 10}
  ]
  ```

- **`GET /agent/status`** - Weather monitoring status
  ```json
  {
    "enabled": true,
    "poll_seconds": 300,
    "monitor": {
      "latitude": 12.9716,
      "longitude": 77.5946,
      "radius_km": 8,
      "forecast_hours": 24,
      "cooldown_minutes": 60
    },
    "recent_events": []
  }
  ```

### Disaster Operations
- **`POST /disasters`** - Broadcast disaster alert
  ```json
  {
    "disaster_type": "flood",
    "latitude": 12.9716,
    "longitude": 77.5946,
    "radius_km": 5,
    "pincode": "560001",
    "instruction": "Move to higher ground"
  }
  ```

- **`POST /weather/check`** - Manual weather risk assessment
  ```json
  {
    "latitude": 12.9716,
    "longitude": 77.5946,
    "radius_km": 8,
    "forecast_hours": 24,
    "auto_broadcast": false
  }
  ```

### Citizen Communication
- **`POST /sms/inbound`** - Process citizen SMS response
  ```json
  {
    "from_phone": "+918978517039",
    "body": "LOC:12.9716,77.5946 STATUS:critical"
  }
  ```

- **`POST /reports/from-form`** - Submit safety report via form
  ```json
  {
    "phone": "+918978517039",
    "location": "12.9716,77.5946",
    "status": "critical"
  }
  ```

## 🗄️ Database Schema

### citizens
```sql
id (PK), name, phone (UNIQUE), latitude, longitude
```
Demo data: 5 citizens in Bangalore, Delhi, Mumbai

### facilities
```sql
id (PK), name, type, latitude, longitude, pincode
```
Demo data: 4 hospitals and shelters

### disasters
```sql
id (PK), type, latitude, longitude, pincode, created_at
```
Tracks all disaster events

### alerts
```sql
id (PK), disaster_id (FK), name, phone, message, provider_status, created_at
```
Records all SMS alerts sent to citizens

### reports
```sql
id (PK), name, phone, latitude, longitude, status, action, response, priority, created_at
```
Tracks citizen safety reports and AI recommendations

### agent_events
```sql
id (PK), event_key (UNIQUE), disaster_type, reason, latitude, longitude, radius_km, created_at
```
Weather monitoring history with cooldown tracking

## ⚙️ Configuration

### Environment Variables
Create `.env` file in `C:\ReliefNet`:

```env
# Database
RELIEFNET_DB=reliefnet.sqlite3

# Weather Monitoring Agent
WEATHER_AGENT_ENABLED=true                           # Enable automatic weather monitoring
WEATHER_AGENT_POLL_SECONDS=300                       # Check weather every 5 minutes
WEATHER_MONITOR_LATITUDE=12.9716                     # Bangalore coordinates
WEATHER_MONITOR_LONGITUDE=77.5946
WEATHER_MONITOR_RADIUS_KM=8                          # Monitor 8km radius
WEATHER_MONITOR_FORECAST_HOURS=24                    # 24-hour forecast
WEATHER_ALERT_COOLDOWN_MINUTES=60                    # Prevent duplicate alerts

# External APIs (Optional)
OPENAI_API_KEY=sk-...                                # For AI decision-making
GOOGLE_MAPS_API_KEY=AIzaSy...                        # For reverse geocoding
TWILIO_ACCOUNT_SID=AC...                             # For SMS sending
TWILIO_AUTH_TOKEN=...
TWILIO_FROM_NUMBER=+10000000000
TWILIO_MESSAGING_SERVICE_SID=
TWILIO_VALIDATE_SIGNATURE=false                      # Validate Twilio webhook signatures

# Model Selection
OPENAI_MODEL=gpt-5.2                                 # AI model version
```

## 🎯 Features

### ✅ Automatic Weather Monitoring
- Runs every 5 minutes (configurable)
- Monitors Open-Meteo free weather API
- Detects flood, extreme heat, and cyclone risks
- Auto-broadcasts alerts when risk detected
- 60-minute cooldown to prevent spam

### ✅ Intelligent SMS Communication
- Citizens send: `LOC:<lat,lon> STATUS:<level>`
- AI decides priority and action (rescue, shelter, medical)
- Automatic routing to nearest facilities
- Response sent back via SMS

### ✅ Geographic Precision
- Haversine distance calculations
- Citizen location tracking
- Facility proximity analysis
- Disaster radius-based targeting

### ✅ Multi-Channel Alerts
- SMS via Twilio
- Real-time dashboard
- Priority-based queuing
- Provider status tracking

### ✅ Government Dashboard
- Real-time citizen status
- Alert broadcast history
- Facility utilization
- Weather monitoring control

## 📊 Demo Data

### Citizens (5 total)
1. **Mohammed Akmal** (+918978517039) - Bangalore, Koramangala
2. **Kashif** (+919381664142) - Bangalore, Indiranagar
3. **Hafeez** (+917569050294) - Bangalore, Koramangala
4. **Abdullah** (+919959182276) - Delhi, Central Delhi
5. **Wasay** (+918019573667) - Mumbai, Marine Lines

### Facilities (4 total)
1. **Victoria Hospital** - Bangalore (Hospital)
2. **Indiranagar Emergency Clinic** - Bangalore (Hospital)
3. **Koramangala Relief Shelter** - Bangalore (Shelter)
4. **Central Delhi Relief Camp** - Delhi (Shelter)

## 🔧 Frontend Integration

The frontend (`index.html`) provides:
- Dashboard showing all citizens and facilities
- Manual disaster broadcast interface
- Real-time alert display
- Live SMS response processing
- Safety report visualization
- Weather monitoring configuration

**Frontend Connection Points:**
```javascript
POST /disasters              // Broadcast disaster
GET  /alerts                 // Fetch alert history
POST /sms/inbound            // Submit citizen SMS
GET  /reports                // Fetch safety reports
GET  /citizens               // List all citizens
GET  /facilities             // List all facilities
GET  /agent/status           // Check weather monitoring
```

## 🧪 Testing

### Option 1: Batch Script (Windows)
```cmd
test-endpoints.bat
```

### Option 2: PowerShell Script
```powershell
.\test-endpoints.ps1
```

### Option 3: Manual curl
```cmd
curl http://127.0.0.1:8000/
curl http://127.0.0.1:8000/citizens
curl http://127.0.0.1:8000/facilities
curl http://127.0.0.1:8000/alerts
curl http://127.0.0.1:8000/reports
curl http://127.0.0.1:8000/agent/status
```

## 🔌 External Integrations

### Open-Meteo (Free)
- Weather data and forecasts
- No API key required
- Used for disaster risk detection

### Twilio (Optional)
- SMS delivery for citizen alerts
- Requires account and credentials
- SMS responses processed automatically

### OpenAI (Optional)
- AI-powered decision-making
- Routes citizens to nearest facilities
- Suggests rescue vs. shelter vs. medical

### Google Maps (Optional)
- Reverse geocoding for pincodes
- Location validation

## 📚 Documentation

- **`SETUP_GUIDE.md`** - Complete setup and configuration guide
- **`SETUP_STATUS.md`** - Project verification report
- **`CONNECT_BACKEND.md`** - Backend connection details

## 🐛 Troubleshooting

### Virtual Environment Issues
```cmd
# Verify activation
.venv\Scripts\activate

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Port Already in Use
```cmd
# Find process on port 8000
netstat -ano | findstr :8000

# Kill process
taskkill /PID <PID> /F
```

### Database Errors
```cmd
# Recreate database
del reliefnet.sqlite3
# Restart backend - it will auto-initialize
```

### Missing Dependencies
```cmd
# Ensure venv is activated
.venv\Scripts\activate

# Reinstall all packages
pip install -r requirements.txt
```

## 🚀 Deployment Considerations

### Production Checklist
- [ ] Add real Twilio credentials
- [ ] Add real OpenAI API key
- [ ] Configure CORS for production domain
- [ ] Use environment variables for all secrets
- [ ] Enable Twilio signature validation
- [ ] Set up database backups
- [ ] Configure monitoring and logging
- [ ] Add rate limiting
- [ ] Enable HTTPS
- [ ] Deploy to production server

## 📞 Support

For setup help:
1. See `SETUP_GUIDE.md` troubleshooting section
2. Verify `SETUP_STATUS.md` checklist
3. Check backend logs for errors
4. Ensure all dependencies installed: `pip list`

## 📝 Recent Updates

- ✅ Added missing root endpoint (`GET /`)
- ✅ Created comprehensive setup guide
- ✅ Added testing scripts (batch & PowerShell)
- ✅ Verified all 11 API endpoints
- ✅ Documented database schema
- ✅ Added configuration examples

## 📋 Files Added in This Setup

1. **SETUP_GUIDE.md** - Step-by-step setup instructions
2. **SETUP_STATUS.md** - Project verification checklist
3. **test-endpoints.bat** - Windows batch testing script
4. **test-endpoints.ps1** - PowerShell testing script
5. **backend/main.py** - Fixed with root endpoint

## 🎓 License & Attribution

ReliefNet - Disaster Relief Coordination System

---

**Status**: ✅ Ready for Development & Testing

For detailed setup instructions, see `SETUP_GUIDE.md`
