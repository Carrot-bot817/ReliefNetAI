const API_BASE = localStorage.getItem("API_BASE") || "http://127.0.0.1:8000";

let citizens = [];
let facilities = [];

const state = {
  alerts: [],
  reports: [],
};

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) {
    throw new Error(`API ${response.status}`);
  }
  return response.json();
}

const elements = {
  disasterForm: document.querySelector("#disasterForm"),
  replyForm: document.querySelector("#replyForm"),
  replyCitizen: document.querySelector("#replyCitizen"),
  reportList: document.querySelector("#reportList"),
  smsList: document.querySelector("#smsList"),
  citizenList: document.querySelector("#citizenList"),
  facilityList: document.querySelector("#facilityList"),
  alertCount: document.querySelector("#alertCount"),
  criticalCount: document.querySelector("#criticalCount"),
  emptyTemplate: document.querySelector("#emptyTemplate"),
  activityList: document.querySelector("#activityList"),
  agentStatusBadge: document.querySelector("#agentStatusBadge"),
};

function kmBetween(lat1, lng1, lat2, lng2) {
  const radius = 6371;
  const dLat = ((lat2 - lat1) * Math.PI) / 180;
  const dLng = ((lng2 - lng1) * Math.PI) / 180;
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos((lat1 * Math.PI) / 180) *
    Math.cos((lat2 * Math.PI) / 180) *
    Math.sin(dLng / 2) ** 2;
  return radius * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

function nearestFacility(lat, lng, status) {
  const allowedTypes = status === "minimum" ? ["hospital", "shelter"] : ["hospital"];
  const matches = facilities
    .filter((facility) => allowedTypes.includes(facility.type))
    .map((facility) => ({
      ...facility,
      distance: kmBetween(lat, lng, facility.latitude, facility.longitude),
    }))
    .sort((a, b) => a.distance - b.distance);
  return matches[0] || null;
}

function createEmpty() {
  return elements.emptyTemplate.content.firstElementChild.cloneNode(true);
}

function record({ title, badge, badgeClass, body }) {
  const item = document.createElement("article");
  item.className = "record";
  item.innerHTML = `
    <div class="record-head">
      <span class="record-title">${title}</span>
      <span class="badge ${badgeClass}">${badge}</span>
    </div>
    <div class="record-body">${body}</div>
  `;
  return item;
}

function renderReports() {
  elements.reportList.replaceChildren();
  if (!state.reports.length) {
    elements.reportList.append(createEmpty());
    return;
  }

  state.reports
    .slice()
    .sort((a, b) => b.priority - a.priority)
    .forEach((report) => {
      elements.reportList.append(
        record({
          title: `${report.name} · ${report.phone}`,
          badge: report.status,
          badgeClass: report.status,
          body: `${report.action}<br />Location: ${report.location}<br />${report.response}`,
        })
      );
    });
}

function renderSms() {
  elements.smsList.replaceChildren();
  if (!state.alerts.length) {
    elements.smsList.append(createEmpty());
    return;
  }

  state.alerts.forEach((alert) => {
    elements.smsList.append(
      record({
        title: `${alert.name} · ${alert.phone}`,
        badge: alert.provider_status && alert.provider_status.startsWith('SM') ? 'sent' : (alert.provider_status || 'queued'),
        badgeClass: (alert.provider_status && alert.provider_status.startsWith('twilio_error')) ? 'critical' : 'minimum',
        body: alert.message,
      })
    );
  });
}

function renderData() {
  elements.replyCitizen.replaceChildren();
  elements.citizenList.replaceChildren();
  elements.facilityList.replaceChildren();

  citizens.forEach((citizen) => {
    const option = document.createElement("option");
    option.value = citizen.phone;
    option.textContent = `${citizen.name} (${citizen.latitude}, ${citizen.longitude})`;
    elements.replyCitizen.append(option);

    elements.citizenList.append(
      record({
        title: citizen.name,
        badge: "citizen",
        badgeClass: "minimum",
        body: `${citizen.phone}<br />${citizen.latitude}, ${citizen.longitude}`,
      })
    );
  });

  facilities.forEach((facility) => {
    elements.facilityList.append(
      record({
        title: facility.name,
        badge: facility.type,
        badgeClass: facility.type === "hospital" ? "moderate" : "minimum",
        body: `Pincode ${facility.pincode}<br />${facility.latitude}, ${facility.longitude}`,
      })
    );
  });
}

function updateMetrics() {
  elements.alertCount.textContent = state.alerts.length;
  elements.criticalCount.textContent = state.reports.filter((report) => report.status === "critical").length;
}

function render() {
  renderReports();
  renderSms();
  renderData();
  updateMetrics();
}

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab, .tab-panel").forEach((node) => node.classList.remove("active"));
    tab.classList.add("active");
    document.querySelector(`#${tab.dataset.tab}`).classList.add("active");
  });
});

elements.disasterForm.addEventListener("submit", (event) => {
  event.preventDefault();
  broadcastAlert().catch(() => broadcastAlertOffline());
});

async function broadcastAlert() {
  const disasterType = document.querySelector("#disasterType").value;
  const latitude = Number(document.querySelector("#latitude").value);
  const longitude = Number(document.querySelector("#longitude").value);
  const radiusKm = Number(document.querySelector("#radiusKm").value);
  const instruction = document.querySelector("#instruction").value.trim();
  const result = await api("/disasters", {
    method: "POST",
    body: JSON.stringify({ disaster_type: disasterType, latitude, longitude, radius_km: radiusKm, instruction }),
  });
  state.alerts = result.alerts.concat(state.alerts);
  render();
}

function broadcastAlertOffline() {
  const disasterType = document.querySelector("#disasterType").value;
  const latitude = Number(document.querySelector("#latitude").value);
  const longitude = Number(document.querySelector("#longitude").value);
  const radiusKm = Number(document.querySelector("#radiusKm").value);
  const instruction = document.querySelector("#instruction").value.trim();
  const targets = citizens.filter(
    (citizen) => kmBetween(latitude, longitude, citizen.latitude, citizen.longitude) <= radiusKm
  );

  targets.forEach((citizen) => {
    state.alerts.unshift({
      ...citizen,
      provider_status: "offline",
      message: `ReliefNet alert: ${disasterType} reported within ${radiusKm} km of your location. ${instruction}`,
    });
  });

  render();
}

elements.replyForm.addEventListener("submit", (event) => {
  event.preventDefault();
  processReply().catch(() => processReplyOffline());
});

async function processReply() {
  const phone = elements.replyCitizen.value;
  const location = document.querySelector("#replyLocation").value.trim();
  const status = document.querySelector("#replyStatus").value;
  const result = await api("/reports/from-form", {
    method: "POST",
    body: JSON.stringify({ phone, location, status }),
  });
  state.reports.unshift({
    name: result.name || "Unknown citizen",
    phone: result.phone,
    status: result.status,
    location,
    action: result.action,
    response: result.response,
    priority: result.priority,
  });
  render();
}

function processReplyOffline() {
  const phone = elements.replyCitizen.value;
  const citizen = citizens.find((item) => item.phone === phone);
  if (!citizen) {
    return;
  }
  const status = document.querySelector("#replyStatus").value;
  const location = document.querySelector("#replyLocation").value.trim();
  const [lat, lng] = location.split(",").map(Number);

  let action = "Rescue team alerted";
  let response = "Critical case received. Stay visible if safe. Your location is now in the rescue queue.";
  let priority = 100;

  if (status !== "critical") {
    const facility = nearestFacility(lat, lng, status);
    if (!facility) {
      action = "Manual follow-up";
      response = "Report received. Officials will follow up because no nearby facility is listed.";
      priority = status === "moderate" ? 25 : 10;
    } else {
      const distance =
        facility.distance < 1 ? `${Math.round(facility.distance * 1000)} m` : `${facility.distance.toFixed(2)} km`;
      action = `Route to ${facility.type}`;
      response = `Proceed to ${facility.name}, about ${distance} away.`;
      priority = status === "moderate" ? 50 : 10;
    }
  }

  state.reports.unshift({
    name: citizen.name,
    phone: citizen.phone,
    status,
    location,
    action,
    response,
    priority,
  });

  render();
}

async function loadBackendData() {
  try {
    const [backendCitizens, backendFacilities, backendAlerts, backendReports] = await Promise.all([
      api("/citizens"),
      api("/facilities"),
      api("/alerts"),
      api("/reports"),
    ]);
    citizens = backendCitizens;
    facilities = backendFacilities;
    state.alerts = backendAlerts;
    state.reports = backendReports.map((report) => ({
      ...report,
      location:
        report.latitude != null && report.longitude != null
          ? `${report.latitude},${report.longitude}`
          : "No location",
    }));
  } catch (error) {
    console.warn("Could not load backend data:", error);
  }
  render();
}
async function loadAdminMissingPersons() {
  try {
    const response = await fetch(`${API_BASE}/missing-persons`);
    const announcements = await response.json();

    const list = document.getElementById("adminMissingList");

    if (!list) return;

    list.innerHTML = "";

    if (announcements.length === 0) {
      list.innerHTML = "<p>No missing person reports yet.</p>";
      return;
    }

    announcements.forEach((a) => {
      const div = document.createElement("article");
      div.className = "record";

      div.innerHTML = `
        <div class="record-head">
          <span class="record-title">${a.person_name || "Unknown Person"}</span>
          <span class="badge critical">Missing</span>
        </div>
        <div class="record-body">
          Age: ${a.age || "N/A"} <br>
          Location: ${a.location_found} <br>
          ${a.description || ""}
          <br><small>${new Date(a.created_at).toLocaleString()}</small>
        </div>
      `;

      list.appendChild(div);
    });

  } catch (error) {
    console.warn("Could not load missing persons:", error);
  }
}
render();
loadBackendData();
loadAdminMissingPersons();

// --- Live Activity Feed ---
const EVENT_ICONS = {
  weather_check: "\u2600\ufe0f",
  weather_alert: "\u26a0\ufe0f",
  weather_error: "\u274c",
  broadcast: "\ud83d\udce2",
  sms_inbound: "\ud83d\udce9",
  sms_outbound: "\ud83d\udce4",
};

const EVENT_BADGE_CLASS = {
  weather_check: "minimum",
  weather_alert: "critical",
  weather_error: "moderate",
  broadcast: "moderate",
  sms_inbound: "minimum",
  sms_outbound: "minimum",
};

function renderActivity(entries) {
  if (!elements.activityList) return;
  elements.activityList.replaceChildren();
  if (!entries.length) {
    elements.activityList.append(createEmpty());
    return;
  }
  entries.forEach((entry) => {
    const icon = EVENT_ICONS[entry.event_type] || "\ud83d\udccc";
    const badgeClass = EVENT_BADGE_CLASS[entry.event_type] || "minimum";
    const time = entry.created_at ? new Date(entry.created_at + "Z").toLocaleTimeString() : "";
    const item = record({
      title: `${icon}  ${entry.summary}`,
      badge: time,
      badgeClass: badgeClass,
      body: entry.details || "",
    });
    elements.activityList.append(item);
  });
}

async function loadActivity() {
  try {
    const entries = await api("/activity?limit=30");
    renderActivity(entries);
  } catch (error) {
    console.warn("Could not load activity:", error);
  }
}

async function loadAgentStatus() {
  try {
    const status = await api("/agent/status");
    if (elements.agentStatusBadge) {
      if (status.enabled) {
        elements.agentStatusBadge.textContent = `Agent ON (every ${status.poll_seconds}s)`;
        elements.agentStatusBadge.className = "badge minimum";
      } else {
        elements.agentStatusBadge.textContent = "Agent OFF";
        elements.agentStatusBadge.className = "badge critical";
      }
    }
  } catch (error) {
    if (elements.agentStatusBadge) {
      elements.agentStatusBadge.textContent = "Server offline";
      elements.agentStatusBadge.className = "badge critical";
    }
  }
}

// Auto-refresh activity feed every 5 seconds
loadActivity();
loadAgentStatus();
setInterval(() => {
  loadActivity();
  loadAgentStatus();
  loadAdminMissingPersons();
}, 5000);
