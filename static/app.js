const API = "/api/v1";

const els = {
  eventList: document.getElementById("eventList"),
  detailTitle: document.getElementById("detailTitle"),
  detailHint: document.getElementById("detailHint"),
  detailBody: document.getElementById("detailBody"),
  ticketType: document.getElementById("ticketType"),
  quantity: document.getElementById("quantity"),
  buyBtn: document.getElementById("buyBtn"),
  buyStatus: document.getElementById("buyStatus"),
  reviewBtn: document.getElementById("reviewBtn"),
  reviewStatus: document.getElementById("reviewStatus"),
  rating: document.getElementById("rating"),
  comment: document.getElementById("comment"),
  email: document.getElementById("email"),
  password: document.getElementById("password"),
  loginAs: document.getElementById("loginAs"),
  loginBtn: document.getElementById("loginBtn"),
  logoutBtn: document.getElementById("logoutBtn"),
  loginRow: document.getElementById("loginRow"),
  sessionLabel: document.getElementById("sessionLabel"),
  analyticsOut: document.getElementById("analyticsOut"),
};

const DEMO_ACCOUNTS = {
  customer: {
    email: "example@example.com",
    password: "DemoPass123!",
  },
  admin: {
    email: "admin@example.com",
    password: "DemoPass123!",
  },
};

function applyLoginAccount() {
  const account = DEMO_ACCOUNTS[els.loginAs?.value] || DEMO_ACCOUNTS.customer;
  els.email.value = account.email;
  els.password.value = account.password;
}

let events = [];
let selectedEvent = null;
let currentUser = null;

async function api(path, options = {}) {
  const { withHeaders = false, headers: extraHeaders, ...fetchOptions } = options;

  const response = await fetch(`${API}${path}`, {
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(extraHeaders || {}),
    },
    ...fetchOptions,
  });

  let data = null;
  const text = await response.text();
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }

  if (!response.ok) {
    const detail =
      (data && data.detail) ||
      (typeof data === "string" ? data : null) ||
      response.statusText;
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }

  if (withHeaders) {
    return { data, headers: response.headers };
  }
  return data;
}

function setStatus(el, message, kind = "") {
  el.textContent = message || "";
  el.className = `status ${kind}`.trim();
}

function formatMoney(value) {
  return `$${Number(value).toFixed(2)}`;
}

function formatWhen(iso) {
  try {
    return new Date(iso).toLocaleString();
  } catch {
    return iso;
  }
}

function isAdmin() {
  return Boolean(currentUser && currentUser.role === "admin");
}

function toLocalInputValue(date) {
  const pad = (n) => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

function localInputToIso(value) {
  if (!value) return null;
  const date = new Date(value);
  return date.toISOString();
}

function fillAdminEventSelect() {
  const select = document.getElementById("adminEventSelect");
  if (!select) return;
  select.innerHTML = events
    .map(
      (event) =>
        `<option value="${event.event_id}">#${event.event_id} · ${event.title}</option>`
    )
    .join("");
  fillAdminTicketTypeSelect();
}

function fillAdminTicketTypeSelect() {
  const eventSelect = document.getElementById("adminEventSelect");
  const ttSelect = document.getElementById("adminTtSelect");
  if (!eventSelect || !ttSelect) return;
  const eventId = Number(eventSelect.value);
  const event = events.find((item) => item.event_id === eventId);
  const types = (event && event.ticket_types) || [];
  if (!types.length) {
    ttSelect.innerHTML = `<option value="">No ticket types</option>`;
    return;
  }
  ttSelect.innerHTML = types
    .map(
      (tt) =>
        `<option value="${tt.ticket_type_id}">${tt.name} · avail ${tt.available_quantity}/${tt.total_quantity} · ${formatMoney(tt.price)}</option>`
    )
    .join("");
}

async function loadAdminVenues() {
  const select = document.getElementById("adminVenue");
  if (!select || !isAdmin()) return;
  try {
    const venues = await api("/admin/venues");
    select.innerHTML = venues
      .map(
        (venue) =>
          `<option value="${venue.venue_id}">#${venue.venue_id} · ${venue.name} (${venue.city})</option>`
      )
      .join("");
  } catch (err) {
    select.innerHTML = `<option value="">${err.message}</option>`;
  }
}

function updateAdminPanel() {
  const panel = document.getElementById("adminPanel");
  if (!panel) return;
  panel.hidden = !isAdmin();
  if (isAdmin()) {
    fillAdminEventSelect();
    loadAdminVenues();
    const start = document.getElementById("adminStart");
    const end = document.getElementById("adminEnd");
    if (start && !start.value) {
      const begin = new Date(Date.now() + 7 * 24 * 60 * 60 * 1000);
      const finish = new Date(begin.getTime() + 3 * 60 * 60 * 1000);
      start.value = toLocalInputValue(begin);
      end.value = toLocalInputValue(finish);
    }
  }
}

async function refreshSession() {
  try {
    currentUser = await api("/users/me");
    const roleTag = currentUser.role === "admin" ? " · admin" : "";
    els.sessionLabel.textContent = `Signed in as ${currentUser.first_name} ${currentUser.last_name}${roleTag}`;
    els.loginRow.hidden = true;
    els.logoutBtn.hidden = false;
    updateActionButtons();
    updateAdminPanel();
  } catch {
    currentUser = null;
    els.sessionLabel.textContent = "Not signed in";
    els.loginRow.hidden = false;
    els.logoutBtn.hidden = true;
    updateActionButtons();
    updateAdminPanel();
  }
}

function updateActionButtons() {
  const ready = Boolean(selectedEvent && currentUser);
  els.buyBtn.disabled = !ready || els.ticketType.options.length === 0;
  els.reviewBtn.disabled = !ready;
}

function renderEventList() {
  if (!events.length) {
    els.eventList.innerHTML = `<p class="empty">No events found.</p>`;
    return;
  }

  els.eventList.innerHTML = "";
  for (const event of events) {
    const button = document.createElement("button");
    button.type = "button";
    button.className =
      "event-card" +
      (selectedEvent && selectedEvent.event_id === event.event_id ? " active" : "");
    const venue = event.venue
      ? `${event.venue.name} · ${event.venue.city}`
      : "Venue TBA";
    button.innerHTML = `
      <strong>${event.title}</strong>
      <div class="meta">${venue}</div>
      <div class="meta">${formatWhen(event.start_time)}</div>
      <span class="badge">${event.status}</span>
    `;
    button.addEventListener("click", () => selectEvent(event.event_id));
    els.eventList.appendChild(button);
  }
}

function fillTicketTypes(event) {
  els.ticketType.innerHTML = "";
  if (!event.ticket_types || !event.ticket_types.length) {
    els.ticketType.disabled = true;
    els.ticketType.innerHTML = `<option value="">No ticket types</option>`;
    return;
  }

  els.ticketType.disabled = false;
  for (const tt of event.ticket_types) {
    const option = document.createElement("option");
    option.value = tt.ticket_type_id;
    option.textContent = `${tt.name} — ${formatMoney(tt.price)} (${tt.available_quantity} left)`;
    els.ticketType.appendChild(option);
  }
}

async function selectEvent(eventId) {
  try {
    // Single cross-DB endpoint: Postgres + Mongo + Redis
    const eventResult = await api(`/events/${eventId}`, { withHeaders: true });
    const detail = eventResult.data;
    const cacheStatus =
      eventResult.headers.get("X-Cache") || detail.cache_status || "n/a";

    // New API nests relational data; fall back if shape ever changes
    const event = detail.relational || detail;
    const content = detail.content ?? null;

    selectedEvent = event;
    renderEventList();
    fillTicketTypes(event);
    updateActionButtons();

    els.detailTitle.textContent = detail.title || event.title;
    els.detailHint.textContent =
      `Event #${event.event_id} · ${event.status} · Redis ${cacheStatus}` +
      (detail.popularity_score != null
        ? ` · trending ${detail.popularity_score}`
        : "");

    const venueLine = event.venue
      ? `${event.venue.name}, ${event.venue.city}${
          event.venue.state ? ", " + event.venue.state : ""
        } (${event.venue.country})`
      : "No venue";

    const ticketsHtml = (event.ticket_types || [])
      .map(
        (tt) => `
        <div class="ticket-chip">
          <span>${tt.name}</span>
          <span>${formatMoney(tt.price)} · ${tt.available_quantity}/${tt.total_quantity}</span>
        </div>`
      )
      .join("");

    const contentJson = content
      ? JSON.stringify(content, null, 2)
      : "No MongoDB content for this event.";

    els.detailBody.innerHTML = `
      <div class="meta">${venueLine}</div>
      <div class="meta">${formatWhen(event.start_time)} → ${formatWhen(event.end_time)}</div>
      <div class="meta">
        Cross-DB · X-Cache: <strong>${escapeHtml(String(cacheStatus))}</strong>
        · score: <strong>${escapeHtml(String(detail.popularity_score ?? "n/a"))}</strong>
      </div>
      <div class="detail-block">
        <h3>PostgreSQL (event / venue / tickets)</h3>
        <div class="ticket-list">${ticketsHtml || '<p class="empty">None</p>'}</div>
      </div>
      <div class="detail-block">
        <h3>MongoDB (event_content)</h3>
        <pre>${escapeHtml(contentJson)}</pre>
      </div>
      <div class="detail-block">
        <h3>Full cross-database JSON</h3>
        <pre>${escapeHtml(JSON.stringify(detail, null, 2))}</pre>
      </div>
    `;
  } catch (err) {
    els.detailBody.innerHTML = `<p class="status error">${escapeHtml(err.message)}</p>`;
  }
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

async function loadEvents() {
  try {
    events = await api("/events");
    renderEventList();
    fillAdminEventSelect();
    if (events.length) {
      await selectEvent(events[0].event_id);
    }
  } catch (err) {
    els.eventList.innerHTML = `<p class="status error">${escapeHtml(err.message)}</p>`;
  }
}

els.loginAs?.addEventListener("change", applyLoginAccount);
applyLoginAccount();

els.loginBtn.addEventListener("click", async () => {
  applyLoginAccount();
  try {
    await api("/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email: els.email.value.trim(),
        password: els.password.value,
      }),
    });
    await refreshSession();
  } catch (err) {
    els.sessionLabel.textContent = `Login failed: ${err.message}`;
  }
});

els.logoutBtn.addEventListener("click", async () => {
  try {
    await api("/auth/logout", { method: "POST", body: "{}" });
  } catch {
    // ignore
  }
  await refreshSession();
});

els.buyBtn.addEventListener("click", async () => {
  setStatus(els.buyStatus, "Purchasing…");
  try {
    const result = await api("/orders/purchase", {
      method: "POST",
      body: JSON.stringify({
        ticket_type_id: Number(els.ticketType.value),
        quantity: Number(els.quantity.value),
      }),
    });
    setStatus(
      els.buyStatus,
      `Order #${result.order_id} paid · ${formatMoney(result.total_amount)} · codes: ${result.ticket_codes.join(", ")}`,
      "ok"
    );
    if (selectedEvent) {
      await selectEvent(selectedEvent.event_id);
    }
  } catch (err) {
    setStatus(els.buyStatus, err.message, "error");
  }
});

els.reviewBtn.addEventListener("click", async () => {
  if (!selectedEvent) return;
  setStatus(els.reviewStatus, "Posting…");
  try {
    await api(`/events/${selectedEvent.event_id}/reviews`, {
      method: "POST",
      body: JSON.stringify({
        rating: Number(els.rating.value),
        comment: els.comment.value.trim() || "Great event",
      }),
    });
    setStatus(els.reviewStatus, "Review saved to MongoDB.", "ok");
    els.comment.value = "";
    await selectEvent(selectedEvent.event_id);
  } catch (err) {
    setStatus(els.reviewStatus, err.message, "error");
  }
});

document.querySelectorAll("[data-analytics]").forEach((button) => {
  button.addEventListener("click", async () => {
    const key = button.getAttribute("data-analytics");
    els.analyticsOut.textContent = "Loading…";
    try {
      const data = await api(`/analytics/${key}`);
      els.analyticsOut.textContent = JSON.stringify(data, null, 2);
    } catch (err) {
      els.analyticsOut.textContent = err.message;
    }
  });
});

const trendingOut = document.getElementById("trendingOut");
document.getElementById("trendingBtn").addEventListener("click", async () => {
  trendingOut.textContent = "Loading…";
  try {
    const data = await api("/trending");
    trendingOut.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    trendingOut.textContent = err.message;
  }
});

const perfStatus = document.getElementById("perfStatus");
const perfResults = document.getElementById("perfResults");
const perfTableBody = document.querySelector("#perfTable tbody");
const perfChart = document.getElementById("perfChart");
const perfOut = document.getElementById("perfOut");

function renderPerfTable(data) {
  const rows = [
    ["Minimum", data.without_redis.minimum_ms, data.with_redis.minimum_ms],
    ["Maximum", data.without_redis.maximum_ms, data.with_redis.maximum_ms],
    ["Average", data.without_redis.average_ms, data.with_redis.average_ms],
    ["Median", data.without_redis.median_ms, data.with_redis.median_ms],
  ];
  perfTableBody.innerHTML = rows
    .map(
      ([metric, dbMs, redisMs]) => `
      <tr>
        <td>${metric}</td>
        <td>${dbMs} ms</td>
        <td>${redisMs} ms</td>
      </tr>`
    )
    .join("");
}

function renderPerfChart(data) {
  const dbAvg = data.without_redis.average_ms;
  const redisAvg = data.with_redis.average_ms;
  const maxAvg = Math.max(dbAvg, redisAvg, 0.001);

  perfChart.innerHTML = `
    <div class="perf-bar-row">
      <div class="perf-bar-label">No Redis</div>
      <div class="perf-bar-track">
        <div class="perf-bar-fill db" style="width:${(dbAvg / maxAvg) * 100}%"></div>
      </div>
      <div class="perf-bar-value">${dbAvg} ms</div>
    </div>
    <div class="perf-bar-row">
      <div class="perf-bar-label">Redis cache</div>
      <div class="perf-bar-track">
        <div class="perf-bar-fill redis" style="width:${(redisAvg / maxAvg) * 100}%"></div>
      </div>
      <div class="perf-bar-value">${redisAvg} ms</div>
    </div>
    <p class="hint" style="margin:0.4rem 0 0">
      Average speedup: <strong>${data.speedup_average}x</strong>
      · TTL: ${data.ttl_seconds}s · event ${data.event_id} · ${data.iterations} runs each
    </p>
  `;
}

document.getElementById("perfBtn").addEventListener("click", async () => {
  setStatus(perfStatus, "Running experiment…");
  perfResults.hidden = true;
  try {
    const data = await api("/performance/cache-experiment", {
      method: "POST",
      body: JSON.stringify({
        event_id: Number(document.getElementById("perfEventId").value) || 1,
        iterations: Number(document.getElementById("perfIterations").value) || 10,
      }),
    });
    renderPerfTable(data);
    renderPerfChart(data);
    perfOut.textContent = JSON.stringify(data, null, 2);
    perfResults.hidden = false;
    setStatus(
      perfStatus,
      `Done — Redis averaged ${data.speedup_average}x faster than uncached DB lookups.`,
      "ok"
    );
  } catch (err) {
    setStatus(perfStatus, err.message, "error");
  }
});

const adminEventSelect = document.getElementById("adminEventSelect");
if (adminEventSelect) {
  adminEventSelect.addEventListener("change", fillAdminTicketTypeSelect);
}

document.getElementById("adminCreateEventBtn")?.addEventListener("click", async () => {
  const statusEl = document.getElementById("adminEventStatus");
  setStatus(statusEl, "Creating…");
  try {
    const created = await api("/admin/events", {
      method: "POST",
      body: JSON.stringify({
        venue_id: Number(document.getElementById("adminVenue").value),
        title: document.getElementById("adminTitle").value.trim(),
        start_time: localInputToIso(document.getElementById("adminStart").value),
        end_time: localInputToIso(document.getElementById("adminEnd").value),
        status: document.getElementById("adminStatus").value,
      }),
    });
    setStatus(statusEl, `Created event #${created.event_id}: ${created.title}`, "ok");
    await loadEvents();
  } catch (err) {
    setStatus(statusEl, err.message, "error");
  }
});

document.getElementById("adminCreateTtBtn")?.addEventListener("click", async () => {
  const statusEl = document.getElementById("adminTtStatus");
  const eventId = Number(document.getElementById("adminEventSelect").value);
  setStatus(statusEl, "Creating…");
  try {
    const created = await api(`/admin/events/${eventId}/ticket-types`, {
      method: "POST",
      body: JSON.stringify({
        name: document.getElementById("adminTtName").value.trim(),
        price: document.getElementById("adminTtPrice").value,
        total_quantity: Number(document.getElementById("adminTtQty").value),
      }),
    });
    setStatus(
      statusEl,
      `Added ${created.name} (#${created.ticket_type_id}) · ${formatMoney(created.price)}`,
      "ok"
    );
    await loadEvents();
  } catch (err) {
    setStatus(statusEl, err.message, "error");
  }
});

document.getElementById("adminUpdateTtBtn")?.addEventListener("click", async () => {
  const statusEl = document.getElementById("adminTtUpdateStatus");
  const ticketTypeId = Number(document.getElementById("adminTtSelect").value);
  if (!ticketTypeId) {
    setStatus(statusEl, "Select a ticket type first", "error");
    return;
  }
  setStatus(statusEl, "Updating…");
  try {
    const updated = await api(`/admin/ticket-types/${ticketTypeId}`, {
      method: "PATCH",
      body: JSON.stringify({
        available_quantity: Number(document.getElementById("adminTtAvail").value),
        price: document.getElementById("adminTtNewPrice").value,
      }),
    });
    setStatus(
      statusEl,
      `Updated ${updated.name}: avail ${updated.available_quantity}/${updated.total_quantity} · ${formatMoney(updated.price)}`,
      "ok"
    );
    await loadEvents();
  } catch (err) {
    setStatus(statusEl, err.message, "error");
  }
});

document.querySelectorAll("[data-admin-report]").forEach((button) => {
  button.addEventListener("click", async () => {
    const key = button.getAttribute("data-admin-report");
    const out = document.getElementById("adminOut");
    out.textContent = "Loading…";
    try {
      const data = await api(`/admin/${key}`);
      out.textContent = JSON.stringify(data, null, 2);
    } catch (err) {
      out.textContent = err.message;
    }
  });
});

refreshSession().then(loadEvents);
