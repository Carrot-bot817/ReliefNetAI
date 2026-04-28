# Connect ReliefNet to FastAPI, SQLite, OpenAI, Google Maps, and Twilio

## 1. Put keys in `.env`

Copy `.env.example` to `.env` and fill in your keys.

Never put API keys in `app.js`, `index.html`, or GitHub.

Twilio notes:

- `TWILIO_ACCOUNT_SID` must start with `AC`.
- `TWILIO_AUTH_TOKEN` is your Twilio auth token.
- `TWILIO_FROM_NUMBER` must be a Twilio phone number that can send SMS.
- If you use a Twilio Messaging Service, put its `MG...` SID in `TWILIO_MESSAGING_SERVICE_SID`, not `TWILIO_ACCOUNT_SID`.
- Set `TWILIO_VALIDATE_SIGNATURE=true` in production to enforce Twilio webhook signature checks.
- On Twilio trial accounts, destination numbers must be verified in Twilio; unverified numbers are rejected and logged.

Weather agent settings:

- `WEATHER_AGENT_ENABLED=true`
- `WEATHER_AGENT_POLL_SECONDS=300`
- `WEATHER_MONITOR_LATITUDE=12.9716`
- `WEATHER_MONITOR_LONGITUDE=77.5946`
- `WEATHER_MONITOR_RADIUS_KM=8`
- `WEATHER_MONITOR_FORECAST_HOURS=24`
- `WEATHER_ALERT_COOLDOWN_MINUTES=60`

## 2. Install backend dependencies

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Start FastAPI

```bash
uvicorn backend.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

## 4. Open the frontend

Open `index.html` in your browser.

The frontend calls:

- `POST /disasters`
- `POST /reports/from-form`
- `GET /citizens`
- `GET /facilities`
- `GET /alerts`
- `GET /reports`
- `GET /agent/status`

If FastAPI is offline, the page opens but database-backed lists stay empty.

## 5. Autonomous weather detection

On startup, the backend agent continuously checks Open-Meteo for flood/cyclone thresholds and auto-broadcasts alerts to citizens within the configured radius.

Manual weather check endpoint (optional debug use):

```text
POST /weather/check
```

Payload:

```json
{
  "latitude": 12.9716,
  "longitude": 77.5946,
  "radius_km": 8,
  "forecast_hours": 24,
  "auto_broadcast": true
}
```

If rainfall or wind crosses thresholds, the agent creates a disaster and sends SMS alerts automatically. Cooldown is applied to avoid repeated duplicate broadcasts.

The first alert SMS asks:

```text
Are you safe? Reply LOC:<latitude,longitude> STATUS:<minimum/moderate/critical>
```

## 5. Connect ngrok for Twilio webhooks (LOCAL TESTING)

Start ngrok:
```bash
ngrok http 8000
```

You'll see output like:
```
Forwarding    https://abc123def456.ngrok.io -> http://localhost:8000
```

**To use ngrok URL in frontend (browser console):**
```javascript
localStorage.setItem("API_BASE", "https://abc123def456.ngrok.io")
```
Then refresh the page.

**In Twilio Console, set webhook to:**
```
https://abc123def456.ngrok.io/sms/inbound
```

Now Twilio will route incoming SMS to your local backend via ngrok tunnel!

## 6. Real SMS flow (Twilio webhook)

For production, set your incoming SMS webhook URL to:

```text
https://your-public-backend-url/sms/inbound
```

For local testing, use ngrok:

```bash
ngrok http 8000
```

Then use the ngrok HTTPS URL in Twilio.
