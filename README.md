# ReliefNet Frontend

This is the government dashboard frontend for ReliefNet.

## Files

- `index.html` contains the dashboard layout
- `styles.css` contains the responsive interface styling
- `app.js` calls the FastAPI backend for broadcasts, SMS replies, citizens, facilities, alerts, and reports

## Run

Open `index.html` in your browser.

Start the FastAPI backend first, then open `index.html`.

## Backend Connection Points

The frontend calls:

- `POST /disasters`
- `GET /alerts`
- `POST /sms/inbound`
- `GET /reports`
- `GET /citizens`
- `GET /facilities`

The backend agent continuously monitors Open-Meteo weather data and auto-broadcasts weather disasters without any manual click.
Use `GET /agent/status` to inspect monitor settings and recent autonomous weather events.

Citizen SMS format:

```text
LOC:<latitude,longitude> STATUS:<minimum/moderate/critical>
```
