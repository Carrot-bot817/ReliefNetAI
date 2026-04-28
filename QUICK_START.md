# ReliefNet - Quick Reference Card

## 🚀 START HERE (5 Minutes)

### Terminal 1: Setup & Run Backend
```cmd
cd C:\ReliefNet
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### Terminal 2: Test APIs
```cmd
cd C:\ReliefNet
test-endpoints.bat
```

---

## 📡 API Endpoints at a Glance

### Status
- `GET http://127.0.0.1:8000/` → API status ✅ (NEWLY FIXED)
- `GET http://127.0.0.1:8000/health` → Health check ✅

### Data
- `GET http://127.0.0.1:8000/citizens` → 5 demo citizens ✅
- `GET http://127.0.0.1:8000/facilities` → 4 demo facilities ✅
- `GET http://127.0.0.1:8000/alerts` → Alert history ✅
- `GET http://127.0.0.1:8000/reports` → Safety reports ✅
- `GET http://127.0.0.1:8000/agent/status` → Weather monitoring ✅

### Actions
- `POST http://127.0.0.1:8000/disasters` → Send alert ✅
- `POST http://127.0.0.1:8000/weather/check` → Check weather ✅
- `POST http://127.0.0.1:8000/sms/inbound` → Process SMS ✅

---

## 📊 Quick Status

| Component | Status |
|-----------|--------|
| Backend | ✅ Ready |
| Database | ✅ Auto-creates |
| Demo Data | ✅ 5 citizens, 4 facilities |
| API Endpoints | ✅ 11 total (7 GET, 4 POST) |
| Dependencies | ✅ 6 packages |
| Documentation | ✅ 4 guides + 2 test scripts |

---

## 🎯 Test Commands (Choose One)

### Option 1: Auto-test (Recommended)
```cmd
test-endpoints.bat
```

### Option 2: Manual Testing
```cmd
curl http://127.0.0.1:8000/
curl http://127.0.0.1:8000/citizens
curl http://127.0.0.1:8000/facilities
```

### Option 3: Broadcast Test
```cmd
curl -X POST http://127.0.0.1:8000/disasters ^
  -H "Content-Type: application/json" ^
  -d "{\"disaster_type\":\"flood\",\"latitude\":12.9716,\"longitude\":77.5946,\"radius_km\":5,\"pincode\":\"560001\",\"instruction\":\"Move to safety\"}"
```

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `backend/main.py` | 11 API endpoints |
| `backend/database.py` | SQLite + demo data |
| `requirements.txt` | 6 dependencies |
| `SETUP_GUIDE.md` | 📖 Full setup instructions |
| `SETUP_STATUS.md` | ✅ Verification checklist |
| `test-endpoints.bat` | 🧪 Auto-test script |
| `reliefnet.sqlite3` | 🗄️ Database (auto-created) |

---

## ⚙️ Configuration (Optional)

Create `.env` file:
```env
RELIEFNET_DB=reliefnet.sqlite3
WEATHER_AGENT_ENABLED=true
WEATHER_AGENT_POLL_SECONDS=300
WEATHER_MONITOR_LATITUDE=12.9716
WEATHER_MONITOR_LONGITUDE=77.5946
WEATHER_MONITOR_RADIUS_KM=8
```

---

## 🐛 Common Issues

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` | Activate venv: `.venv\Scripts\activate` |
| Port 8000 in use | Kill: `netstat -ano \| findstr :8000` |
| No data in DB | Delete DB, restart backend |
| SMS not sending | Add Twilio credentials to `.env` |

---

## 📞 Help

- **Setup Issues?** → See `SETUP_GUIDE.md`
- **Verification?** → See `SETUP_STATUS.md`
- **Full Details?** → See `README_COMPLETE.md`
- **What's Done?** → See `FINAL_REPORT.md`

---

## ✨ What Was Fixed

✅ **Added missing root endpoint** (`GET /`)

**File:** `backend/main.py`
```python
@app.get("/")
def root() -> dict:
    return {"status": "ReliefNet API running", "version": "1.0.0"}
```

---

## 🎓 Demo Data

**Citizens (5):**
- Mohammed Akmal: +918978517039
- Kashif: +919381664142
- Hafeez: +917569050294
- Abdullah: +919959182276
- Wasay: +918019573667

**Facilities (4):**
- Victoria Hospital (Bangalore)
- Indiranagar Clinic (Bangalore)
- Koramangala Shelter (Bangalore)
- Delhi Relief Camp (Delhi)

---

**Status: ✅ READY TO RUN**

Start with Terminal 1 & 2 commands above!
