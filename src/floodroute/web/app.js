/* FloodRoute offline dispatcher console - simulation-only frontend.
 * No external requests, no remote assets, no real alerting.
 * Every graph, unit, report and alert shown here is a synthetic fixture. */
(function () {
  "use strict";

  // ------------------------------------------------------------------
  // Small utilities
  // ------------------------------------------------------------------

  const ESCAPES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };

  function esc(value) {
    return String(value === null || value === undefined ? "" : value).replace(/[&<>"']/g, (ch) => ESCAPES[ch]);
  }

  function isNum(value) {
    return value !== null && value !== undefined && value !== "" && Number.isFinite(Number(value));
  }

  function num(value, digits = 1) {
    return isNum(value) ? Number(value).toFixed(digits) : "—";
  }

  function int(value) {
    return isNum(value) ? String(Math.round(Number(value))) : "—";
  }

  function seconds(value, digits = 1) {
    return isNum(value) ? `${Number(value).toFixed(digits)} s` : "—";
  }

  function metres(value, digits = 1) {
    if (!isNum(value)) return "—";
    const n = Number(value);
    return n >= 1000 ? `${(n / 1000).toFixed(digits)} km` : `${Math.round(n)} m`;
  }

  function pct(value, total, digits = 1) {
    if (!isNum(value) || !isNum(total) || Number(total) <= 0) return "—";
    return `${((Number(value) / Number(total)) * 100).toFixed(digits)}%`;
  }

  function titleCase(text) {
    const s = String(text || "");
    return s.charAt(0).toUpperCase() + s.slice(1);
  }

  function clamp(value, low, high) {
    return Math.min(high, Math.max(low, value));
  }

  function shortList(items, empty = "none") {
    if (!items || !items.length) return empty;
    return items.join(", ");
  }

  function capitalizeFirst(text) {
    const s = String(text || "");
    return s.charAt(0).toUpperCase() + s.slice(1);
  }

  // ------------------------------------------------------------------
  // Inline icon set (no external assets or icon fonts)
  // ------------------------------------------------------------------

  const ICON_PATHS = {
    alert: '<path d="M12 3 2.6 19.2a1 1 0 0 0 .9 1.5h17a1 1 0 0 0 .9-1.5L12 3Z"/><path d="M12 9v4.6"/><path d="M12 17.1h.01"/>',
    check: '<path d="m4.5 12.6 4.7 4.7L19.5 6.9"/>',
    x: '<path d="M6 6l12 12M18 6 6 18"/>',
    info: '<circle cx="12" cy="12" r="9.2"/><path d="M12 10.6v5.6"/><path d="M12 7.4h.01"/>',
    swap: '<path d="M4 8h14l-3.4-3.4"/><path d="M20 16H6l3.4 3.4"/>',
    arrowRight: '<path d="M4 12h15"/><path d="m13 6 6 6-6 6"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7.2V12l3.2 2"/>',
    pin: '<path d="M12 21s7-6.1 7-11.2A7 7 0 0 0 5 9.8C5 14.9 12 21 12 21Z"/><circle cx="12" cy="9.8" r="2.5"/>',
    eye: '<path d="M2.4 12S6 5.6 12 5.6 21.6 12 21.6 12 18 18.4 12 18.4 2.4 12 2.4 12Z"/><circle cx="12" cy="12" r="2.8"/>',
    shield: '<path d="M12 3 4.8 6v5.3c0 4.6 3 8 7.2 9.7 4.2-1.7 7.2-5.1 7.2-9.7V6L12 3Z"/><path d="m9 12 2.2 2.2L15.2 10"/>',
    layers: '<path d="m12 3 9 4.7-9 4.7-9-4.7L12 3Z"/><path d="m3.6 12.2 8.4 4.4 8.4-4.4"/><path d="m3.6 16.5 8.4 4.4 8.4-4.4"/>',
    route: '<circle cx="6" cy="18.5" r="2.2"/><circle cx="18" cy="5.5" r="2.2"/><path d="M8.2 18.5H15a3.2 3.2 0 0 0 0-6.4H9a3.2 3.2 0 0 1 0-6.4h6.8"/>',
    bellOff: '<path d="M8.6 5.6A6 6 0 0 1 18 11c0 2 .5 3.4 1.2 4.5"/><path d="M6 10.4c.1-1 .4-1.9 1-2.7"/><path d="M4.2 15.5c1-1.2 1.6-2.7 1.7-5.1"/><path d="M2.5 19h15"/><path d="M10 21a2.3 2.3 0 0 0 4 0"/><path d="m3 3 18 18"/>',
    list: '<path d="M8.5 6.5H21"/><path d="M8.5 12H21"/><path d="M8.5 17.5H21"/><circle cx="4" cy="6.5" r="1"/><circle cx="4" cy="12" r="1"/><circle cx="4" cy="17.5" r="1"/>',
    map: '<path d="M9.2 4 3.2 6.4v13.4l6-2.4 5.6 2.4 6-2.4V4l-6 2.4L9.2 4Z"/><path d="M9.2 4v13.4"/><path d="M14.8 6.4V19.8"/>',
    play: '<path d="M7.5 5.2v13.6L19 12 7.5 5.2Z"/>',
    refresh: '<path d="M20 11.5A8 8 0 0 0 6.3 6.2L3.5 8.8"/><path d="M3.5 4.2v4.6h4.6"/><path d="M4 12.5a8 8 0 0 0 13.7 5.3l2.8-2.6"/><path d="M20.5 19.8v-4.6h-4.6"/>',
    spark: '<path d="M12 3.2 13.9 9l5.8 1.9-5.8 1.9L12 18.6l-1.9-5.8-5.8-1.9L10.1 9 12 3.2Z"/>',
    lock: '<rect x="4.5" y="10.2" width="15" height="10.3" rx="2.4"/><path d="M8 10.2V7.6a4 4 0 0 1 8 0v2.6"/>',
    wave: '<path d="M2.5 7.5c2.2-2.2 4.4-2.2 6.6 0s4.4 2.2 6.6 0 4.4-2.2 5.8 0"/><path d="M2.5 12.2c2.2-2.2 4.4-2.2 6.6 0s4.4 2.2 6.6 0 4.4-2.2 5.8 0"/><path d="M2.5 16.9c2.2-2.2 4.4-2.2 6.6 0s4.4 2.2 6.6 0 4.4-2.2 5.8 0"/>',
    medical: '<circle cx="12" cy="12" r="9"/><path d="M12 8v8"/><path d="M8 12h8"/>',
    flame: '<path d="M12 21c3.9 0 6.6-2.7 6.6-6.4 0-3.5-2.3-5.4-3.6-8.8-1 1.8-2 2.7-3.1 3.4C11 7.3 10 4.6 8.4 2.8c-.4 3-1.3 4.9-2.3 6.8-1 1.9-1.7 3.3-1.7 5C4.4 18.3 7.9 21 12 21Z"/><path d="M12 21c1.8 0 3.2-1.4 3.2-3.2 0-1.8-1.4-2.6-2.4-4.4-1 1.8-4 2.4-4 4.4 0 1.8 1.4 3.2 3.2 3.2Z"/>',
    building: '<path d="M4 21V5.5L12 3v18"/><path d="M12 9h8v12"/><path d="M2.5 21h19"/><path d="M7.5 8h1.5M7.5 12h1.5M7.5 16h1.5M15 13h2M15 17h2"/>',
    users: '<circle cx="9" cy="8" r="3.4"/><path d="M2.6 20c.4-3.6 2.8-5.6 6.4-5.6s6 2 6.4 5.6"/><path d="M16 5.2a3.2 3.2 0 0 1 0 6.2"/><path d="M17.6 14.8c2.2.6 3.5 2.3 3.8 5.2"/>',
    send: '<path d="M21 3 10.2 13.8"/><path d="M21 3 14.4 21l-4.2-7.2L3 9.6 21 3Z"/>',
    user: '<circle cx="12" cy="8" r="3.8"/><path d="M4.6 20.2c.6-4 3.1-6.2 7.4-6.2s6.8 2.2 7.4 6.2"/>',
    radio: '<circle cx="12" cy="12" r="2.2"/><path d="M7.8 7.8a6 6 0 0 0 0 8.4M16.2 7.8a6 6 0 0 1 0 8.4"/><path d="M5 5a10 10 0 0 0 0 14M19 5a10 10 0 0 1 0 14"/>',
    flag: '<path d="M5 21V4"/><path d="M5 5h11.5l-2.2 3.6L16.5 12H5"/>',
    replay: '<path d="M4 5v5h5"/><path d="M5.2 10.2A8 8 0 1 1 6.6 17"/>'
  };

  const EMERGENCY_ICON = { flood: "wave", medical: "medical", fire: "flame", collapse: "building", other: "alert" };
  const EMERGENCY_LABEL = {
    flood: "Flood / trapped by water",
    medical: "Medical emergency",
    fire: "Fire / smoke",
    collapse: "Building collapse",
    other: "Other emergency"
  };
  const SEVERITY_LABEL = { low: "Low", medium: "Medium", high: "High" };
  const SEVERITY_TONE = { low: "mint", medium: "amber", high: "coral" };
  const QUEUE_STATUS_SHORT = {
    awaiting_review: "New · review",
    revision_review: "Revision",
    en_route: "En route",
    arrived: "Arrived",
    rejected: "Rejected",
    referred: "Referred",
    expired: "Expired",
    error: "Error",
    starting: "Starting"
  };
  const STATUS_LABEL = {
    awaiting_review: "Awaiting dispatcher review",
    revision_review: "Revised route awaiting review",
    en_route: "Responder en route",
    arrived: "Arrived on scene",
    rejected: "No unit sent — recommendation rejected",
    referred: "Referred to a dispatcher for manual review",
    expired: "Session no longer in memory",
    error: "Simulation session error",
    starting: "Preparing simulated route"
  };

  function icon(name, size = 16) {
    const body = ICON_PATHS[name] || ICON_PATHS.info;
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${body}</svg>`;
  }

  const LOGO_MARK = `<svg width="27" height="27" viewBox="0 0 64 64" fill="none" aria-hidden="true" focusable="false">
    <path d="M8 22c7-6 13-6 20 0s13 6 20 0" stroke="#8ff5db" stroke-width="5" stroke-linecap="round"/>
    <path d="M8 35c7-6 13-6 20 0s13 6 20 0" stroke="#59dcbc" stroke-width="5" stroke-linecap="round" opacity=".6"/>
    <path d="M15 51c5-6 11-9 17-9 7 0 11-4 14-10" stroke="#ffc26b" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 8"/>
    <circle cx="48" cy="30" r="4.6" fill="#ffc26b"/>
    <circle cx="15" cy="51" r="4.6" fill="#8ff5db"/>
  </svg>`;

  // ------------------------------------------------------------------
  // Static labels
  // ------------------------------------------------------------------

  const ACTION_LABEL = { confirm: "Confirm", reject: "Reject", override: "Override" };
  const STAGE_LABEL = { initial: "Initial decision", replan: "Revised route", referral: "After referral", attempt: "Attempt" };

  const RISK_STATUS = {
    reported_closed: { label: "Reported closed", cls: "is-closed", map: "is-closed", tag: "Closed" },
    residual_risk: { label: "Residual risk", cls: "is-residual", map: "is-residual", tag: "Residual" },
    reopened_residual: { label: "Reopened · residual risk", cls: "is-residual", map: "is-residual", tag: "Reopened" },
    conflict: { label: "Conflicting reports", cls: "is-conflict", map: "is-conflict", tag: "Conflict" },
    stale_only: { label: "Stale only · ignored", cls: "is-stale", map: "is-stale", tag: "Stale" },
    clear: { label: "Cleared", cls: "is-clear", map: "is-clear", tag: "Clear" }
  };

  const CHANNEL_LABEL = {
    simulated_field_report: "Field report (sim)",
    simulated_dispatch_log: "Dispatch log (sim)"
  };

  // ------------------------------------------------------------------
  // Application state
  // ------------------------------------------------------------------

  const state = {
    meta: null,
    session: null,
    scenarioKey: "normal",
    method: "P2",
    view: "portal",
    bootError: null,
    gateError: null,
    busy: false,
    selectedAction: "confirm",
    selectedUnit: "",
    reason: "",
    evidenceTab: "reports",
    auditOpen: false,
    helpOpen: false,
    pollTimer: null,
    pollToken: 0,
    focusSel: null,
    queue: [],
    queueSignature: "",
    queueTimer: null,
    dispatchLoading: false,
    portal: {
      form: {
        node_id: "D1",
        emergency_type: "flood",
        severity: "high",
        requester_name: "",
        contact: "",
        description: "",
        people_affected: ""
      },
      activeRequestId: null,
      submitting: false,
      error: null
    }
  };

  function requestsSignature(items) {
    return JSON.stringify((items || []).map((r) => [
      r.request_id,
      r.method,
      r.tracking ? r.tracking.status : "",
      r.tracking ? r.tracking.phase : "",
      r.tracking ? r.tracking.unit_id : "",
      r.tracking ? r.tracking.route_node_path : []
    ]));
  }

  function findRequest(requestId) {
    return (state.queue || []).find((r) => r.request_id === requestId) || null;
  }

  function portalForm() {
    return state.portal.form;
  }

  // ------------------------------------------------------------------
  // HTTP helpers (loopback only, same origin, credentials omitted)
  // ------------------------------------------------------------------

  async function api(path, options = {}) {
    const res = await fetch(path, {
      method: options.method || "GET",
      headers: { Accept: "application/json", "Content-Type": "application/json" },
      body: options.body,
      credentials: "omit",
      cache: "no-store"
    });
    let data = null;
    try {
      data = await res.json();
    } catch (err) {
      data = null;
    }
    if (!res.ok) {
      const error = new Error((data && data.error) || `Request failed (HTTP ${res.status})`);
      error.status = res.status;
      error.payload = data;
      throw error;
    }
    return data;
  }

  function toast(message, tone = "mint") {
    const root = document.getElementById("toast-root");
    if (!root) return;
    const el = document.createElement("div");
    el.className = `toast is-${tone}`;
    el.setAttribute("role", "status");
    el.innerHTML = `${icon(tone === "coral" ? "alert" : "info", 15)}<span>${esc(message)}</span>`;
    root.appendChild(el);
    window.setTimeout(() => {
      if (el.parentNode) el.parentNode.removeChild(el);
    }, 4200);
  }

  // ------------------------------------------------------------------
  // Session lifecycle
  // ------------------------------------------------------------------

  function decisionFor(session) {
    return session.pending_replan ? session.pending_replan.decision : session.decision;
  }

  function isOverrideDecision(session, decision) {
    if (!decision || decision.status !== "recommend") return false;
    if (session.initial_decision && session.initial_decision.status === "abstain") return true;
    const accepted = (session.human_actions || []).filter((a) => a.accepted && a.action === "override");
    return accepted.length > 0 && !session.pending_replan;
  }

  function syncComposer(snap, isNew) {
    const phase = snap.phase;
    if (isNew) state.selectedAction = phase === "abstain" ? "override" : "confirm";
    if (phase === "pending_replan") {
      if (state.selectedAction !== "confirm" && state.selectedAction !== "reject") state.selectedAction = "confirm";
    } else if (phase === "abstain") {
      state.selectedAction = "override";
    } else if (["awaiting_human", "traveling", "completed", "error"].includes(phase)) {
      if (!["confirm", "reject", "override"].includes(state.selectedAction)) state.selectedAction = "confirm";
    }
    const decision = decisionFor(snap);
    const recId = decision && decision.recommendation ? decision.recommendation.unit_id : null;
    const available = snap.units.filter((u) => u.available);
    const currentOk = state.selectedUnit && state.selectedUnit !== recId &&
      available.some((u) => u.unit_id === state.selectedUnit);
    if (!currentOk) {
      const preferred = available.find((u) => u.unit_id !== recId) || available[0];
      state.selectedUnit = preferred ? preferred.unit_id : "";
    }
  }

  function applySnapshot(snap, options = {}) {
    const previousId = state.session ? state.session.session_id : null;
    const isNew = Boolean(options.newSession) || previousId !== snap.session_id;
    state.session = snap;
    state.scenarioKey = snap.request ? "request" : snap.scenario.key;
    state.method = snap.method;
    if (isNew) {
      state.reason = "";
      state.gateError = null;
      state.evidenceTab = "reports";
      state.auditOpen = false;
    }
    syncComposer(snap, isNew);
  }

  function stopPolling() {
    state.pollToken += 1;
    if (state.pollTimer) {
      window.clearTimeout(state.pollTimer);
      state.pollTimer = null;
    }
  }

  function startPolling() {
    stopPolling();
    if (!state.session) return;
    const id = state.session.session_id;
    const token = state.pollToken;
    let failures = 0;
    const tick = async () => {
      if (token !== state.pollToken) return;
      if (!state.session || state.session.session_id !== id) return;
      try {
        const snap = await api(`/api/sessions/${id}`);
        if (token !== state.pollToken || !state.session || state.session.session_id !== id) return;
        failures = 0;
        applySnapshot(snap);
        render();
        if (snap.phase === "traveling") {
          state.pollTimer = window.setTimeout(tick, 260);
        } else {
          state.pollTimer = null;
          refreshQueue();
        }
      } catch (err) {
        if (token !== state.pollToken) return;
        failures += 1;
        if (failures >= 3) {
          state.gateError = `Lost contact with the local simulation server: ${err.message}`;
          render();
          return;
        }
        state.pollTimer = window.setTimeout(tick, 450);
      }
    };
    state.pollTimer = window.setTimeout(tick, 380);
  }

  function closeRemoteSession(id) {
    if (!id) return;
    fetch(`/api/sessions/${id}/close`, { method: "POST", credentials: "omit", keepalive: true }).catch(() => {});
  }

  function updateHash(view, skip) {
    if (skip) return;
    const target = view === "dispatch" ? "#/dispatch" : "#/request";
    if (window.location.hash !== target) {
      try {
        window.history.replaceState(null, "", target);
      } catch (err) {
        window.location.hash = target;
      }
    }
  }

  async function refreshQueue(options = {}) {
    try {
      const data = await api("/api/requests");
      const items = Array.isArray(data.requests) ? data.requests : [];
      const sig = requestsSignature(items);
      const changed = sig !== state.queueSignature;
      state.queue = items;
      state.queueSignature = sig;
      if (changed && options.rerender !== false && !state.busy) {
        if (options.focusSel) state.focusSel = options.focusSel;
        render();
      }
      return changed;
    } catch (err) {
      return false;
    }
  }

  function startQueuePolling() {
    if (state.queueTimer) window.clearInterval(state.queueTimer);
    state.queueTimer = window.setInterval(() => {
      if (!document.hidden && !state.busy) refreshQueue();
    }, 3000);
  }

  function currentSessionPayload(method) {
    const nextMethod = method || state.method || "P2";
    if (state.session && state.session.request) {
      return { request_id: state.session.request.request_id, method: nextMethod };
    }
    return { scenario: state.scenarioKey || "normal", method: nextMethod };
  }

  async function startSession(payload) {
    if (state.busy) return;
    stopPolling();
    const prevSession = state.session;
    state.busy = true;
    state.gateError = null;
    state.bootError = null;
    render();
    try {
      const snap = await api("/api/sessions", {
        method: "POST",
        body: JSON.stringify(payload)
      });
      applySnapshot(snap, { newSession: true });
      state.busy = false;
      if (prevSession && prevSession.session_id !== snap.session_id && !prevSession.request) {
        closeRemoteSession(prevSession.session_id);
      }
      if (snap.phase === "traveling") startPolling();
      await refreshQueue({ rerender: false });
    } catch (err) {
      state.busy = false;
      state.gateError = `Could not start the session: ${err.message}`;
    }
    render();
  }

  async function openRequest(requestId) {
    const req = findRequest(requestId);
    const method = req && req.method ? req.method : "P2";
    state.view = "dispatch";
    updateHash("dispatch");
    const prev = state.session;
    if (prev && prev.request && prev.request.request_id === requestId && prev.method === method) {
      render();
      return;
    }
    await startSession({ request_id: requestId, method });
  }

  function setView(view, options = {}) {
    const next = view === "dispatch" ? "dispatch" : "portal";
    state.view = next;
    updateHash(next, options.skipHash);
    state.gateError = null;
    render();
    if (next === "dispatch") {
      refreshQueue({ rerender: false });
      ensureDispatchSession();
    }
  }

  function validatePortalForm(form) {
    const localities = (state.meta.request_form && state.meta.request_form.localities) || [];
    if (!localities.some((l) => l.node_id === form.node_id)) {
      return "Choose a junction on the synthetic locality map.";
    }
    if (!EMERGENCY_LABEL[form.emergency_type]) return "Choose an emergency type.";
    if (!SEVERITY_LABEL[form.severity]) return "Choose a severity.";
    const people = String(form.people_affected === null || form.people_affected === undefined ? "" : form.people_affected).trim();
    if (people && (!/^\d+$/.test(people) || Number(people) < 1 || Number(people) > 1000)) {
      return "People affected must be a whole number from 1 to 1000, or left blank.";
    }
    if (String(form.description || "").length > 500) return "Description must be 500 characters or fewer.";
    return null;
  }

  async function submitRequest() {
    if (state.portal.submitting) return;
    const form = portalForm();
    const nameEl = document.getElementById("request-name");
    const contactEl = document.getElementById("request-contact");
    const descEl = document.getElementById("request-description");
    const peopleEl = document.getElementById("request-people");
    if (nameEl) form.requester_name = nameEl.value;
    if (contactEl) form.contact = contactEl.value;
    if (descEl) form.description = descEl.value;
    if (peopleEl) form.people_affected = peopleEl.value;
    const problem = validatePortalForm(form);
    if (problem) {
      state.portal.error = problem;
      render();
      return;
    }
    state.portal.submitting = true;
    state.portal.error = null;
    render();
    try {
      const people = String(form.people_affected || "").trim();
      const data = await api("/api/requests", {
        method: "POST",
        body: JSON.stringify({
          node_id: form.node_id,
          emergency_type: form.emergency_type,
          severity: form.severity,
          requester_name: form.requester_name.trim() || null,
          contact: form.contact.trim() || null,
          description: form.description.trim() || null,
          people_affected: people ? Number(people) : null,
          method: state.method || "P2"
        })
      });
      state.portal.submitting = false;
      state.portal.activeRequestId = data.request.request_id;
      state.portal.form.description = "";
      state.portal.form.people_affected = "";
      applySnapshot(data.session, { newSession: true });
      const item = { ...data.request, tracking: data.tracking };
      state.queue = [item, ...(state.queue || []).filter((r) => r.request_id !== item.request_id)];
      state.queueSignature = requestsSignature(state.queue);
      toast(`Simulated request ${item.request_id} queued for dispatcher review.`, "mint");
      render();
      refreshQueue();
    } catch (err) {
      state.portal.submitting = false;
      state.portal.error = err.message || "The simulated request could not be submitted.";
      render();
    }
  }

  async function submitDecision() {
    if (state.busy || !state.session) return;
    const textarea = document.getElementById("decision-reason");
    if (textarea) state.reason = textarea.value;
    const select = document.getElementById("override-unit");
    if (select) state.selectedUnit = select.value;

    const phase = state.session.phase;
    let action = state.selectedAction;
    if (phase === "abstain") action = "override";
    if (phase === "pending_replan" && action === "override") return;
    if (action === "override" && !state.selectedUnit) {
      state.gateError = "Choose an available unit before overriding.";
      render();
      return;
    }
    const body = {
      action,
      reason: state.reason.trim() ? state.reason.trim() : null,
      override_unit_id: action === "override" ? state.selectedUnit : null
    };
    const id = state.session.session_id;
    state.busy = true;
    state.gateError = null;
    render();
    try {
      const snap = await api(`/api/sessions/${id}/decision`, {
        method: "POST",
        body: JSON.stringify(body)
      });
      state.reason = "";
      state.busy = false;
      applySnapshot(snap);
      if (snap.phase === "traveling") startPolling();
      await refreshQueue({ rerender: false });
    } catch (err) {
      state.busy = false;
      state.gateError = err.message || "The console could not record that decision.";
      if (err.payload && err.payload.session) applySnapshot(err.payload.session);
      await refreshQueue({ rerender: false });
    }
    render();
  }

  // ------------------------------------------------------------------
  // Render root
  // ------------------------------------------------------------------

  function bootMarkup() {
    const error = state.bootError
      ? `<div class="boot-error" role="alert"><strong>The console could not reach its local server.</strong><br>${esc(state.bootError)}</div>
         <button type="button" class="btn btn-primary" style="width:auto;margin-top:14px" data-action="boot-retry">Retry connection</button>`
      : "";
    return `<div class="boot-screen">
      <div class="boot-mark" aria-hidden="true">
        <svg viewBox="0 0 64 64" width="64" height="64" fill="none">
          <rect x="2" y="2" width="60" height="60" rx="18" fill="#0d2a33" stroke="rgba(143,245,219,.35)" stroke-width="1.5"/>
          <path d="M15 23c6-5 11-5 17 0s11 5 17 0" stroke="#8ff5db" stroke-width="3.2" stroke-linecap="round"/>
          <path d="M15 34c6-5 11-5 17 0s11 5 17 0" stroke="#5fe3c0" stroke-width="3.2" stroke-linecap="round" opacity=".65"/>
          <path d="M20 47c4-5 9-8 14-8 6 0 9-3 12-8" stroke="#ffc26b" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="1 8"/>
          <circle cx="46" cy="31" r="3.4" fill="#ffc26b"/>
          <circle cx="20" cy="47" r="3.4" fill="#8ff5db"/>
        </svg>
      </div>
      <div class="boot-title">FloodRoute</div>
      <div class="boot-sub">Preparing the synthetic dispatch console…</div>
      <div class="boot-loader" aria-hidden="true"><span></span><span></span><span></span><span></span></div>
      ${error}
      <p class="boot-note">Simulation only · not for real dispatch</p>
    </div>`;
  }

  function render() {
    const app = document.getElementById("app");
    if (!app) return;
    if (!state.meta) {
      app.innerHTML = bootMarkup();
      return;
    }
    app.innerHTML = state.view === "portal" ? renderPortalApp() : renderShell();
    afterRender();
  }

  function afterRender() {
    const dialog = document.getElementById("help-dialog");
    if (dialog) {
      dialog.addEventListener("close", () => {
        state.helpOpen = false;
      });
      dialog.addEventListener("click", (event) => {
        if (event.target === dialog) dialog.close();
      });
      if (state.helpOpen && !dialog.open) {
        try {
          dialog.showModal();
        } catch (err) {
          dialog.setAttribute("open", "");
        }
      }
    }
    if (state.focusSel) {
      const target = document.querySelector(state.focusSel);
      state.focusSel = null;
      if (target) {
        try {
          target.focus({ preventScroll: true });
        } catch (err) {
          target.focus();
        }
      }
    }
  }

  function rerenderWithFocus(selector) {
    state.focusSel = selector || null;
    render();
  }

  async function ensureDispatchSession() {
    if (state.session || state.busy) return;
    await startSession({ scenario: state.scenarioKey || "normal", method: state.method || "P2" });
    if (state.gateError && !state.session) toast(state.gateError, "coral");
  }

  async function boot() {
    render();
    let meta;
    let queueData;
    try {
      const results = await Promise.all([api("/api/meta"), api("/api/requests")]);
      meta = results[0];
      queueData = results[1];
    } catch (err) {
      state.bootError = err.message || "Unknown error";
      render();
      return;
    }
    state.meta = meta;
    const items = queueData && Array.isArray(queueData.requests) ? queueData.requests : [];
    state.queue = items;
    state.queueSignature = requestsSignature(items);
    const rf = meta.request_form || {};
    const defaults = rf.defaults || {};
    const local = (rf.localities || []).find((l) => l.node_id === defaults.node_id) || (rf.localities || [])[0];
    if (local) portalForm().node_id = local.node_id;
    portalForm().emergency_type = defaults.emergency_type || "flood";
    portalForm().severity = defaults.severity || "high";
    state.scenarioKey = meta.defaults.scenario || "normal";
    state.method = meta.defaults.method || "P2";
    const hash = window.location.hash || "";
    const hashView = hash.indexOf("dispatch") >= 0 ? "dispatch" : (hash.indexOf("request") >= 0 ? "portal" : null);
    state.view = hashView || (meta.defaults.view === "dispatch" ? "dispatch" : "portal");
    updateHash(state.view);
    startQueuePolling();
    render();
    if (state.view === "dispatch") await ensureDispatchSession();
  }

  // ------------------------------------------------------------------
  // Map (SVG rendered locally from the agent-visible graph snapshot)
  // ------------------------------------------------------------------

  const MAP_W = 1000;
  const MAP_H = 520;
  const MAP_PAD_X = 88;
  const MAP_PAD_TOP = 70;
  const MAP_PAD_BOTTOM = 88;

  function buildProjection(graph) {
    const nodes = (graph.nodes || []).filter((n) => isNum(n.lat) && isNum(n.lon));
    if (!nodes.length) {
      return { W: MAP_W, H: MAP_H, project: () => ({ x: MAP_W / 2, y: MAP_H / 2 }) };
    }
    const lats = nodes.map((n) => Number(n.lat));
    const midLat = (Math.min(...lats) + Math.max(...lats)) / 2;
    const kx = Math.cos((midLat * Math.PI) / 180) || 1;
    const xs = nodes.map((n) => Number(n.lon) * kx);
    const ys = nodes.map((n) => -Number(n.lat));
    const minX = Math.min(...xs);
    const maxX = Math.max(...xs);
    const minY = Math.min(...ys);
    const maxY = Math.max(...ys);
    const rawW = Math.max(maxX - minX, 1e-9);
    const rawH = Math.max(maxY - minY, 1e-9);
    const availW = MAP_W - MAP_PAD_X * 2;
    const availH = MAP_H - MAP_PAD_TOP - MAP_PAD_BOTTOM;
    const scale = Math.min(availW / rawW, availH / rawH);
    const drawW = rawW * scale;
    const drawH = rawH * scale;
    const offX = (MAP_W - drawW) / 2;
    const offY = MAP_PAD_TOP + (availH - drawH) / 2;
    return {
      W: MAP_W,
      H: MAP_H,
      project(lat, lon) {
        return {
          x: offX + (Number(lon) * kx - minX) * scale,
          y: offY + (-Number(lat) - minY) * scale
        };
      }
    };
  }

  function mapBannerInfo(session) {
    switch (session.phase) {
      case "awaiting_human":
        return { text: "Proposed route · awaiting human review", tone: "mint", iconName: "clock" };
      case "pending_replan":
        return { text: "Revised route · awaiting human review", tone: "amber", iconName: "swap" };
      case "traveling":
        return { text: "Simulated trip in progress", tone: "mint", iconName: "route" };
      case "abstain":
        return { text: "No route proposed · case referred", tone: "coral", iconName: "alert" };
      case "completed": {
        const executed = session.trip && session.trip.traversals && session.trip.traversals.length > 0;
        if (!executed) return { text: "No simulated trip executed", tone: "coral", iconName: "x" };
        const outcome = session.outcome || {};
        if (outcome.status === "arrived_unsafe") {
          return { text: "Executed route · true closure crossed", tone: "coral", iconName: "alert" };
        }
        if (session.trip.abstained) {
          return { text: "Partially executed · stopped mid-route", tone: "amber", iconName: "alert" };
        }
        return { text: "Executed route · arrived at incident node", tone: "mint", iconName: "check" };
      }
      default:
        return { text: "Simulation session", tone: "mint", iconName: "info" };
    }
  }

  function buildMapSvg(session, proj) {
    const graph = session.graph;
    const nodeById = {};
    for (const node of graph.nodes || []) nodeById[node.id] = node;
    const pointOf = (id) => {
      const node = nodeById[id];
      if (!node) return null;
      return proj.project(node.lat, node.lon);
    };
    const pointsAttr = (points) => points.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
    const seqPoints = (ids) => {
      const pts = (ids || []).map(pointOf).filter(Boolean);
      return pts.length >= 2 ? pointsAttr(pts) : null;
    };

    const overlay = session.risk_overlay;
    const pending = session.pending_replan;
    const trip = session.trip;
    const decision = pending ? pending.decision : session.decision;
    const phase = session.phase;
    const executed = Boolean(trip && trip.traversals && trip.traversals.length > 0);
    const overrideView = isOverrideDecision(session, decision);
    const completedTone = executed ? executedTone(session) : "mint";

    // Base road segments, one polyline per undirected segment.
    const segments = new Map();
    for (const edge of graph.edges || []) {
      const key = edge.segment_id || edge.id;
      let seg = segments.get(key);
      if (!seg) {
        seg = { key, roadClass: edge.road_class || "unclassified", edge, geometry: null };
        segments.set(key, seg);
      }
      if ((!seg.geometry || seg.geometry.length < 2) && Array.isArray(edge.geometry) && edge.geometry.length >= 2) {
        seg.geometry = edge.geometry;
      }
    }
    const roadEls = [];
    for (const seg of segments.values()) {
      let latLon = null;
      if (seg.geometry) {
        latLon = seg.geometry.filter((pt) => Array.isArray(pt) && pt.length >= 2);
      }
      if (!latLon || latLon.length < 2) {
        const a = nodeById[seg.edge.u];
        const b = nodeById[seg.edge.v];
        if (!a || !b) continue;
        latLon = [[a.lat, a.lon], [b.lat, b.lon]];
      }
      const pts = pointsAttr(latLon.map((pt) => proj.project(pt[0], pt[1])));
      const risk = overlay && overlay.edges ? overlay.edges[seg.key] : null;
      const riskCls = risk && RISK_STATUS[risk.status] ? RISK_STATUS[risk.status].map : "";
      const roadClass = String(seg.roadClass).replace(/[^a-z0-9_-]/gi, "");
      roadEls.push(`<polyline class="road rc-${roadClass} ${riskCls}" points="${pts}"/>`);
    }

    // Route layers: exploited truth does not exist here; only decisions and
    // executed traversals returned by the session snapshot are drawn.
    let routePoints = null;
    let ghostPoints = null;
    let routeTone = "mint";
    let ghostOnly = false;

    if (executed) {
      const nodeSeq = [trip.traversals[0].from_node, ...trip.traversals.map((t) => t.to_node)];
      routePoints = seqPoints(nodeSeq);
      routeTone = completedTone;
      if (trip.replans && trip.replans.length && trip.replans[0].old_route) {
        ghostPoints = seqPoints(trip.replans[0].old_route.node_path);
      }
    } else if (phase === "awaiting_human" || phase === "pending_replan" || phase === "traveling") {
      const rec = decision && decision.recommendation;
      if (rec && rec.route) routePoints = seqPoints(rec.route.node_path);
      if (pending) {
        routeTone = "amber";
        ghostPoints = seqPoints(pending.previous_route);
      } else if (overrideView) {
        routeTone = "violet";
      } else {
        routeTone = "mint";
      }
    } else if (phase === "completed") {
      if (trip && trip.human_rejected && trip.initial_decision && trip.initial_decision.recommendation) {
        ghostPoints = seqPoints(trip.initial_decision.recommendation.route.node_path);
        ghostOnly = true;
      }
    }

    let routeSvg = "";
    if (routePoints) {
      const pts = routePoints.split(" ").map((pair) => {
        const parts = pair.split(",");
        return { x: Number(parts[0]), y: Number(parts[1]) };
      });
      const start = pts[0];
      const end = pts[pts.length - 1];
      routeSvg = `<g class="route-group tone-${routeTone}">
        ${ghostPoints ? `<polyline class="route-ghost" points="${ghostPoints}"/>` : ""}
        <polyline class="route-halo" points="${routePoints}"/>
        <polyline class="route-line" points="${routePoints}"/>
        <polyline class="route-flow" points="${routePoints}"/>
        <circle class="route-end" cx="${start.x.toFixed(1)}" cy="${start.y.toFixed(1)}" r="5.5"/>
        <circle class="route-end" cx="${end.x.toFixed(1)}" cy="${end.y.toFixed(1)}" r="7"/>
      </g>`;
    } else if (ghostPoints) {
      routeSvg = `<g class="route-group is-ghost"><polyline class="route-line" points="${ghostPoints}"/></g>`;
    }

    // Nodes and labels.
    const inc = session.incident;
    const incidentNodeId = inc && inc.snapped
      ? (session.initial_decision && session.initial_decision.incident_node) || (decision && decision.incident_node)
      : null;
    const nodeEls = (graph.nodes || []).map((node) => {
      const p = proj.project(node.lat, node.lon);
      const onRight = p.x < proj.W - 120;
      const lx = onRight ? p.x + 10 : p.x - 10;
      const anchor = onRight ? "start" : "end";
      const ring = node.id === incidentNodeId ? " is-incident" : "";
      return `<circle class="node-dot${ring}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="4.6"/>` +
        `<text class="node-label" x="${lx.toFixed(1)}" y="${(p.y + 4).toFixed(1)}" text-anchor="${anchor}">${esc(node.id)}</text>`;
    }).join("");

    // Units: the active unit (executed, recommended or overridden) is drawn last.
    let activeUnit = null;
    let activeTone = routeTone;
    if (trip && trip.executed_unit_id) {
      activeUnit = trip.executed_unit_id;
      activeTone = completedTone;
    } else if (decision && decision.recommendation) {
      activeUnit = decision.recommendation.unit_id;
      activeTone = routeTone;
    }
    const units = [...(session.units || [])].sort(
      (a, b) => Number(a.unit_id === activeUnit) - Number(b.unit_id === activeUnit)
    );
    const unitEls = units.map((unit) => {
      const p = pointOf(unit.node_id);
      if (!p) return "";
      const selected = unit.unit_id === activeUnit;
      const cls = ["unit-marker", selected ? `is-selected tone-${activeUnit === unit.unit_id ? activeTone : "mint"}` : (unit.available ? "is-idle" : "is-offline")].join(" ");
      return `<g class="${cls}" transform="translate(${p.x.toFixed(1)},${p.y.toFixed(1)})" data-unit="${esc(unit.unit_id)}">
        ${selected ? `<circle class="unit-halo" cx="0" cy="-21" r="23"/><circle cx="0" cy="-21" r="18" fill="rgba(127,240,212,.10)"/>` : ""}
        <rect class="unit-box" x="-18" y="-30" width="36" height="18" rx="6"/>
        <text class="unit-text" x="0" y="-17.5" text-anchor="middle">${esc(unit.unit_id)}</text>
      </g>`;
    }).join("");

    // Incident pin at the reported coordinates (snapped incidents only).
    let incidentSvg = "";
    if (inc && inc.snapped) {
      const p = proj.project(inc.lat, inc.lon);
      incidentSvg = `<g class="incident-marker" transform="translate(${p.x.toFixed(1)},${p.y.toFixed(1)})">
        <circle class="incident-halo" cx="0" cy="-12" r="18"/>
        <circle cx="0" cy="-12" r="29" fill="none" stroke="rgba(255,131,124,.32)" stroke-width="1.2" stroke-dasharray="3 5"/>
        <path class="incident-pin" d="M0 6C-6 0-11-5-11-12a11 11 0 1 1 22 0C11-5 6 0 0 6Z"/>
        <circle class="incident-core" cx="0" cy="-12" r="3.6"/>
      </g>`;
    }

    const grid = [];
    for (let gx = 50; gx < MAP_W; gx += 50) {
      grid.push(`<line class="grid-line" x1="${gx}" y1="0" x2="${gx}" y2="${MAP_H}"/>`);
    }
    for (let gy = 50; gy < MAP_H; gy += 50) {
      grid.push(`<line class="grid-line" x1="0" y1="${gy}" x2="${MAP_W}" y2="${gy}"/>`);
    }

    return `<svg class="map-svg" viewBox="0 0 ${MAP_W} ${MAP_H}" role="img" aria-label="Synthetic road network map for graph ${esc(graph.graph_id)}. Route, unit, incident and closure-report states are summarised in the surrounding panels.">
      <g aria-hidden="true">${grid.join("")}</g>
      <g aria-hidden="true">
        ${roadEls.join("")}
        ${routeSvg}
        ${nodeEls}
        ${unitEls}
        ${incidentSvg}
      </g>
    </svg>`;
  }

  function executedTone(session) {
    const trip = session.trip;
    const outcome = session.outcome;
    if (!trip) return "mint";
    if (outcome && outcome.status === "arrived_unsafe") return "coral";
    if (trip.abstained) return "amber";
    return "mint";
  }

  function renderMapLegend() {
    const items = [
      ["lg-route", "Proposed / executed route"],
      ["lg-ghost", "Previous or rejected route"],
      ["lg-closed", "Reported closed"],
      ["lg-conflict", "Conflicting reports"],
      ["lg-residual", "Residual risk"],
      ["lg-stale", "Stale report · ignored"],
      ["lg-road", "Road (unassessed or clear)"],
      ["lg-incident", "Incident"],
      ["lg-unit", "Unit (filled when active)"]
    ];
    return `<ul class="map-legend" aria-label="Map legend">` +
      items.map(([cls, label]) => `<li class="legend-item"><span class="legend-swatch ${cls}" aria-hidden="true"></span>${esc(label)}</li>`).join("") +
      `</ul>`;
  }

  function renderMapPanel(session) {
    const graph = session.graph;
    const proj = buildProjection(graph);
    const svg = buildMapSvg(session, proj);
    const banner = mapBannerInfo(session);
    const inc = session.incident;
    const offmap = inc && !inc.snapped
      ? `<div class="offmap-callout">${icon("pin", 15)}<span><strong>Incident not plotted.</strong> Reported location is ${esc(metres(inc.snap_distance_m))} from the nearest node (snap limit ${esc(metres(inc.snap_distance_limit_m))}, nearest node ${esc(inc.snapped_node || "none")}).</span></div>`
      : "";
    return `<section class="panel map-panel" aria-label="Synthetic road network map">
      <div class="panel-head">
        <div>
          <span class="eyebrow">Synthetic road network · agent-visible</span>
          <h2>${esc(graph.graph_id)}</h2>
        </div>
        <div class="map-meta">
          <span class="chip">${int(graph.node_count)} nodes</span>
          <span class="chip">${int(graph.directed_edge_count)} directed edges</span>
          <span class="chip">${int(graph.segment_count)} segments</span>
          <span class="chip chip-warn">Not OSM</span>
        </div>
      </div>
      <div class="map-stage">
        <div class="map-banner tone-${banner.tone}">${icon(banner.iconName, 13)}<span>${esc(banner.text)}</span></div>
        ${offmap}
        <div class="map-scroll">${svg}</div>
      </div>
      ${renderMapLegend()}
    </section>`;
  }

  // ------------------------------------------------------------------
  // Route guidance (computed locally from the agent-visible graph)
  // ------------------------------------------------------------------

  const COMPASS = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"];
  const ARROWS = ["↑", "↗", "→", "↘", "↓", "↙", "←", "↖"];

  function nodeMap(session) {
    const map = {};
    for (const n of (session.graph && session.graph.nodes) || []) map[n.id] = n;
    return map;
  }

  function edgeLookup(session) {
    const lookup = {};
    for (const e of (session.graph && session.graph.edges) || []) lookup[`${e.u}>${e.v}`] = e;
    return lookup;
  }

  function bearingBetween(a, b) {
    const midLat = (((Number(a.lat) + Number(b.lat)) / 2) * Math.PI) / 180;
    const dx = (Number(b.lon) - Number(a.lon)) * Math.cos(midLat);
    const dy = -(Number(b.lat) - Number(a.lat));
    if (!dx && !dy) return null;
    return ((Math.atan2(dx, dy) * 180) / Math.PI + 360) % 360;
  }

  function compassName(bearing) {
    if (bearing === null || bearing === undefined) return "toward the incident";
    return COMPASS[Math.round(bearing / 45) % 8];
  }

  function bearingArrow(bearing) {
    if (bearing === null || bearing === undefined) return "↑";
    return ARROWS[Math.round(bearing / 45) % 8];
  }

  function turnFromBearings(first, second) {
    if (first === null || second === null) return { key: "straight", label: "Continue", arrow: "↑" };
    const delta = ((second - first + 540) % 360) - 180;
    const magnitude = Math.abs(delta);
    if (magnitude <= 20) return { key: "straight", label: "Continue straight", arrow: "↑" };
    if (magnitude >= 155) return { key: "uturn", label: "Make a U-turn", arrow: "↩" };
    if (delta > 0) {
      if (magnitude < 55) return { key: "slight-right", label: "Bear right", arrow: "↗" };
      if (magnitude < 120) return { key: "right", label: "Turn right", arrow: "→" };
      return { key: "sharp-right", label: "Turn sharply right", arrow: "↘" };
    }
    if (magnitude < 55) return { key: "slight-left", label: "Bear left", arrow: "↖" };
    if (magnitude < 120) return { key: "left", label: "Turn left", arrow: "←" };
    return { key: "sharp-left", label: "Turn sharply left", arrow: "↙" };
  }

  function guidanceRoute(session) {
    const phase = session.phase;
    const trip = session.trip;
    const pending = session.pending_replan;
    const decision = pending ? pending.decision : session.decision;
    const recommendation = decision && decision.recommendation;
    const traversals = trip && Array.isArray(trip.traversals) ? trip.traversals : [];
    if (traversals.length) {
      return {
        mode: "executed",
        nodes: [traversals[0].from_node, ...traversals.map((t) => t.to_node)],
        unitId: trip.executed_unit_id,
        traversals,
        arrived: Boolean(trip.arrived),
        decision,
        pending: null
      };
    }
    if (["awaiting_human", "pending_replan", "traveling"].includes(phase) && recommendation) {
      return {
        mode: phase === "pending_replan" ? "revised" : phase === "traveling" ? "running" : "proposed",
        nodes: [...recommendation.route.node_path],
        unitId: recommendation.unit_id,
        traversals: [],
        arrived: false,
        decision,
        pending
      };
    }
    return null;
  }

  function buildGuidanceSteps(session, info) {
    const nodes = info.nodes || [];
    const edges = edgeLookup(session);
    const byId = nodeMap(session);
    const traversals = info.traversals || [];
    const steps = [];
    let totalDistance = 0;
    let totalTime = 0;
    for (let i = 0; i < nodes.length - 1; i += 1) {
      const from = nodes[i];
      const to = nodes[i + 1];
      const edge = edges[`${from}>${to}`] || edges[`${to}>${from}`] || null;
      const a = byId[from];
      const b = byId[to];
      const bearing = a && b ? bearingBetween(a, b) : null;
      const prevNode = i > 0 ? byId[nodes[i - 1]] : null;
      const prevBearing = prevNode && a ? bearingBetween(prevNode, a) : null;
      const turn = i === 0
        ? { key: "depart", label: "Depart", arrow: bearingArrow(bearing) }
        : turnFromBearings(prevBearing, bearing);
      const distance = edge ? Number(edge.length_m) : null;
      const time = edge ? Number(edge.travel_time_s) : null;
      if (isNum(distance)) totalDistance += Number(distance);
      if (isNum(time)) totalTime += Number(time);
      const segmentId = edge ? edge.segment_id : `${from}--${to}`;
      const travel = traversals[i] || null;
      let status = "pending";
      if (info.mode === "executed") status = travel ? "done" : "pending";
      else if (info.mode === "running") status = i === 0 ? "active" : "pending";
      let instruction;
      if (i === 0) instruction = `Depart ${from} heading ${compassName(bearing)} on synthetic link ${segmentId}`;
      else if (turn.key === "straight") instruction = `Continue on synthetic link ${segmentId} toward ${to}`;
      else instruction = `${turn.label} onto synthetic link ${segmentId} toward ${to}`;
      steps.push({
        kind: "leg",
        index: i + 1,
        from,
        to,
        segmentId,
        arrow: turn.arrow,
        instruction,
        detail: `${metres(distance)} · ${seconds(time)}${edge && edge.road_class ? ` · ${titleCase(edge.road_class)}` : ""}`,
        status,
        time: travel ? travel.exit_time_s : null
      });
    }
    const lastNode = nodes.length ? nodes[nodes.length - 1] : null;
    let arrivalStatus = "pending";
    if (info.mode === "executed") arrivalStatus = info.arrived ? "done" : "halted";
    else if (info.mode === "running") arrivalStatus = "active";
    steps.push({
      kind: "arrive",
      index: steps.length + 1,
      node: lastNode,
      arrow: "flag",
      instruction: nodes.length <= 1
        ? `Unit is already at incident junction ${lastNode || "—"}`
        : `Arrive at incident junction ${lastNode}`,
      detail: nodes.length <= 1
        ? "No movement required — the chosen unit starts at the incident junction"
        : "Target junction for this synthetic incident",
      status: arrivalStatus,
      time: info.mode === "executed" && info.arrived && session.trip && isNum(session.trip.final_time_s) ? session.trip.final_time_s : null
    });
    return { steps, totalDistance, totalTime };
  }

  function guidanceHeader(session, info) {
    if (!info) {
      if (session.phase === "completed" && session.trip && session.trip.human_rejected) {
        return { tone: "amber", iconName: "x", label: "No trip executed" };
      }
      if (session.phase === "abstain" || (session.phase === "completed" && session.trip && session.trip.abstained && !session.trip.human_rejected)) {
        return { tone: "coral", iconName: "alert", label: "No route to guide" };
      }
      return { tone: "mint", iconName: "info", label: "Awaiting route" };
    }
    if (info.mode === "proposed") return { tone: "mint", iconName: "route", label: "Proposed · awaiting confirmation" };
    if (info.mode === "revised") return { tone: "amber", iconName: "swap", label: "Revised · awaiting review" };
    if (info.mode === "running") return { tone: "mint", iconName: "route", label: "Simulated trip running" };
    const outcome = session.outcome || {};
    if (session.phase === "traveling") return { tone: "mint", iconName: "route", label: "Simulated trip running" };
    if (outcome.status === "arrived_unsafe") return { tone: "coral", iconName: "alert", label: "Executed route · evaluator flag" };
    if (session.trip && session.trip.abstained && !info.arrived) return { tone: "amber", iconName: "alert", label: "Partially executed · stopped" };
    if (info.arrived) return { tone: "mint", iconName: "check", label: "Executed route · dispatch guidance" };
    return { tone: "amber", iconName: "info", label: "Route recorded" };
  }

  function renderGuidance(session) {
    const info = guidanceRoute(session);
    const header = guidanceHeader(session, info);
    const phase = session.phase;
    const trip = session.trip;
    const pending = session.pending_replan;
    if (!info) {
      let title = "No route guidance available";
      let text = "The agent has not produced a route for this case.";
      if (phase === "abstain" || (phase === "completed" && trip && trip.abstained && !trip.human_rejected)) {
        const referral = session.referral || (trip && trip.referral) || (session.decision && session.decision.referral) || {};
        title = "No route to guide — case referred";
        text = `The agent abstained${referral.reason_code ? ` (${referral.reason_code})` : ""} and no simulated unit was dispatched. A dispatcher can still attempt a manual override from the decision gate while the session is open.`;
      } else if (phase === "completed" && trip && trip.human_rejected) {
        const rejected = trip.initial_decision && trip.initial_decision.recommendation;
        title = "No trip executed — proposal rejected";
        text = `The dispatcher rejected ${rejected ? `unit ${rejected.unit_id}'s proposed route ${rejected.route.node_path.join(" → ")}` : "the agent's proposal"}. No simulated unit moved and no alert was drafted.`;
      }
      return `<section class="panel guide-panel" aria-label="Route guidance">
        <div class="panel-head">
          <div><span class="eyebrow">Turn-by-turn · synthetic graph</span><h2>Route guidance</h2></div>
          <span class="status-pill tone-${header.tone}">${icon(header.iconName, 13)}${esc(header.label)}</span>
        </div>
        <div class="guide-body">
          <div class="guide-empty">${icon("route", 24)}<div><strong>${esc(title)}</strong><p>${esc(text)}</p></div></div>
        </div>
      </section>`;
    }
    const built = buildGuidanceSteps(session, info);
    const decision = info.decision;
    const rec = decision && decision.recommendation;
    const route = rec ? rec.route : null;
    const method = session.method;
    const unitId = info.unitId || (rec ? rec.unit_id : "—");
    const t0 = Number(session.scenario.decision_time_s || 0);
    const plannedTime = route && isNum(route.travel_time_s) ? Number(route.travel_time_s) : built.totalTime;
    const outcome = session.outcome || {};
    let etaHtml = "—";
    if (info.mode === "executed") {
      if (isNum(outcome.arrival_time_s)) etaHtml = `t = ${esc(num(outcome.arrival_time_s, 1))} s`;
      else if (trip && isNum(trip.final_time_s)) etaHtml = `stopped t = ${esc(num(trip.final_time_s, 1))} s`;
    } else {
      const base = pending ? Number(pending.triggered_at_s) : t0;
      etaHtml = `≈ t = ${esc(num(base + built.totalTime, 1))} s`;
    }
    const cost = route && isNum(route.cost) ? Number(route.cost) : null;
    const banner = (() => {
      if (info.mode === "proposed") return `<div class="notice-strip tone-mint">${icon("info", 15)}<span><strong>Proposed guidance.</strong> This is the lowest-cost route for unit ${esc(unitId)} under ${esc(method)}. It runs only after a dispatcher confirms or overrides in the decision gate.</span></div>`;
      if (info.mode === "revised") return `<div class="notice-strip tone-amber">${icon("swap", 15)}<span><strong>Paused at ${esc(info.nodes[0] || "current node")}.</strong> New reports arrived; this revised guidance replaces the previous route only if the dispatcher confirms it.</span></div>`;
      if (info.mode === "running") return `<div class="notice-strip tone-mint">${icon("route", 15)}<span><strong>Simulated unit moving.</strong> Guidance updates automatically as the trip and any mid-route revision resolve.</span></div>`;
      if (session.phase === "traveling") return `<div class="notice-strip tone-mint">${icon("route", 15)}<span><strong>Simulated unit moving.</strong> The executed route is shown once the trip finishes.</span></div>`;
      if (outcome.status === "arrived_unsafe") return `<div class="notice-strip tone-coral">${icon("alert", 15)}<span><strong>Evaluator flag.</strong> The executed route crossed a segment that was truly closed in hidden truth. The agent never saw that truth.</span></div>`;
      if (trip && trip.abstained && !info.arrived) return `<div class="notice-strip tone-amber">${icon("alert", 15)}<span><strong>Trip stopped mid-route.</strong> The steps below are the legs the simulated unit actually completed; the remaining guidance was not executed.</span></div>`;
      return `<div class="notice-strip tone-mint">${icon("check", 15)}<span><strong>Simulated trip completed.</strong> The steps below are the legs the unit actually traversed.</span></div>`;
    })();
    const stepsHtml = built.steps.map((step) => {
      const isArrive = step.kind === "arrive";
      const stateClass = step.status === "done" ? "is-done" : step.status === "active" ? "is-active" : step.status === "halted" ? "is-halted" : "is-pending";
      const iconMarkup = isArrive ? icon("flag", 15) : esc(step.arrow);
      const timeBit = step.time !== null && step.time !== undefined
        ? `<span class="guide-time">t = ${esc(num(step.time, 1))} s</span>`
        : step.status === "active" ? `<span class="guide-time is-live">In progress</span>`
          : step.status === "halted" ? `<span class="guide-time is-halted">Not executed</span>` : "";
      return `<li class="guide-step ${stateClass}">
        <span class="guide-marker" aria-hidden="true">${step.status === "done" ? "✓" : esc(step.index)}</span>
        <span class="guide-icon ${isArrive ? "is-flag" : ""}" aria-hidden="true">${iconMarkup}</span>
        <div class="guide-copy">
          <strong>${esc(step.instruction)}</strong>
          <span class="guide-detail">${esc(step.detail)}</span>
        </div>
        ${timeBit}
      </li>`;
    }).join("");
    const linkCount = Math.max(0, info.nodes.length - 1);
    const timeNote = isNum(plannedTime) && Math.abs(Number(plannedTime) - built.totalTime) > 0.2 ? "route estimate" : "sum of link times";
    return `<section class="panel guide-panel" aria-label="Route guidance">
      <div class="panel-head">
        <div><span class="eyebrow">Turn-by-turn · synthetic graph</span><h2>Route guidance</h2></div>
        <span class="status-pill tone-${header.tone}">${icon(header.iconName, 13)}${esc(header.label)}</span>
      </div>
      <div class="guide-body">
        ${banner}
        <div class="guide-summary">
          <div class="guide-stat"><span>Unit</span><strong>${esc(unitId)}</strong><small>simulated responder</small></div>
          <div class="guide-stat"><span>Route distance</span><strong>${esc(metres(built.totalDistance))}</strong><small>${linkCount} synthetic link${linkCount === 1 ? "" : "s"}</small></div>
          <div class="guide-stat"><span>Travel time</span><strong>${esc(seconds(plannedTime, 1))}</strong><small>${esc(method)} · ${timeNote}</small></div>
          <div class="guide-stat"><span>${info.mode === "executed" ? "Arrival / stop" : "Estimated arrival"}</span><strong>${etaHtml}</strong><small>${info.mode === "executed" ? "actual simulated time" : "simulated clock"}</small></div>
        </div>
        <div class="guide-route-head">
          ${routeChips(info.nodes)}
          ${cost !== null ? `<span class="guide-cost">Method cost <strong>${esc(num(cost, 1))} s</strong> · ${esc(method)}</span>` : ""}
        </div>
        <ol class="guide-steps" aria-label="Turn-by-turn guidance steps">${stepsHtml}</ol>
        <p class="fine">Guidance is computed locally from the synthetic graph nodes and link geometry; it is not GPS, live tracking or real-world navigation. ${esc(method)} chose this route as the lowest-cost feasible option${cost !== null ? ` (cost ${num(cost, 1)} s)` : ""}${method === "B1" ? " by travel time" : method === "B0" ? " by uniform edge cost" : " using travel time plus risk penalties"}.</p>
      </div>
    </section>`;
  }

  // ------------------------------------------------------------------
  // Shell pieces: top bar, ribbon, rail, footer
  // ------------------------------------------------------------------

  function renderTopbar() {
    const meta = state.meta;
    const requests = state.queue || [];
    const awaiting = requests.filter((r) => r.tracking && r.tracking.status === "awaiting_review").length;
    const badge = requests.length
      ? `<span class="nav-badge ${awaiting ? "is-alert" : ""}" title="${awaiting} awaiting dispatcher review">${requests.length}</span>`
      : "";
    const onPortal = state.view === "portal";
    const onDispatch = state.view === "dispatch";
    return `<header class="topbar">
      <div class="brand">
        <span class="brand-mark">${LOGO_MARK}</span>
        <div class="brand-text">
          <span class="brand-name">Flood<em>Route</em></span>
          <span class="brand-sub">From locality request to guided response · synthetic fixtures only</span>
        </div>
      </div>
      <nav class="app-nav" aria-label="Primary views">
        <button type="button" class="nav-tab ${onPortal ? "is-active" : ""}" data-action="view-portal"${onPortal ? ' aria-current="page"' : ""}>${icon("send", 15)}<span>Request emergency</span></button>
        <button type="button" class="nav-tab ${onDispatch ? "is-active" : ""}" data-action="view-dispatch"${onDispatch ? ' aria-current="page"' : ""}>${icon("radio", 15)}<span>Dispatch team</span>${badge}</button>
      </nav>
      <div class="topbar-chips">
        <span class="chip chip-warn"><span class="pulse-dot" aria-hidden="true"></span>Simulation only</span>
        <span class="chip">Prototype v${esc(meta.version)}</span>
        <button type="button" class="btn btn-quiet" data-action="open-help">${icon("info", 14)} How it works</button>
      </div>
    </header>`;
  }

  function renderRibbon() {
    const disclaimer = state.meta.disclaimer || "";
    const body = disclaimer.replace(/^Simulation only\.\s*/i, "");
    return `<div class="ribbon" role="note" aria-label="Simulation disclaimer">
      ${icon("alert", 15)}
      <span><strong>Simulation only.</strong> ${esc(body)}</span>
    </div>`;
  }

  function renderQueueCards() {
    const requests = state.queue || [];
    if (!requests.length) {
      return `<div class="queue-empty">
        <span class="queue-empty-icon">${icon("send", 18)}</span>
        <p>No locality requests yet. Submit one from the resident portal and it lands here for dispatch review.</p>
        <button type="button" class="btn btn-quiet" data-action="view-portal">${icon("send", 13)} Open request portal</button>
      </div>`;
    }
    const currentId = state.session && state.session.request ? state.session.request.request_id : null;
    return requests.map((req) => {
      const tracking = req.tracking || {};
      const active = req.request_id === currentId;
      const tone = tracking.status_tone || "mint";
      return `<button type="button" class="queue-card tone-${esc(tone)} ${active ? "is-active" : ""}" data-action="open-request" data-request="${esc(req.request_id)}" aria-pressed="${active}" ${state.busy ? "disabled" : ""}>
        <span class="queue-top">
          <span class="queue-id">${esc(req.request_id)}</span>
          <span class="queue-status tone-${esc(tone)}">${esc(QUEUE_STATUS_SHORT[tracking.status] || "Queued")}</span>
        </span>
        <span class="queue-title">${icon(EMERGENCY_ICON[req.emergency_type] || "alert", 14)}<span>${esc(req.emergency_label)}</span></span>
        <span class="queue-sub">${esc(req.locality_label)} · ${esc(SEVERITY_LABEL[req.severity] || req.severity)} severity${tracking.unit_id ? ` · unit ${esc(tracking.unit_id)}` : ""}</span>
      </button>`;
    }).join("");
  }

  function renderRail() {
    const meta = state.meta;
    const session = state.session;
    const requests = state.queue || [];
    const activeMethod = meta.methods.find((m) => m.id === state.method) || meta.methods[0];
    const disabled = state.busy ? "disabled" : "";
    const isRequestSession = Boolean(session && session.request);

    const scenarioButtons = meta.scenarios.map((sc) => {
      const active = !isRequestSession && sc.key === state.scenarioKey;
      return `<button type="button" class="scenario-card ${active ? "is-active" : ""}" data-action="choose-scenario" data-scenario="${esc(sc.key)}" aria-pressed="${active}" title="${esc(sc.expectation)}" ${disabled}>
        <span class="scenario-tag tone-${esc(sc.tone)}">${esc(sc.tag)}</span>
        <span class="scenario-body">
          <span class="scenario-title">${esc(sc.title)}</span>
          <span class="scenario-sub">${esc(sc.subtitle)}</span>
        </span>
        <span class="scenario-arrow" aria-hidden="true">→</span>
      </button>`;
    }).join("");

    const methodButtons = meta.methods.map((m) => {
      const active = m.id === state.method;
      return `<button type="button" class="method-btn ${active ? "is-active" : ""}" data-action="choose-method" data-method="${esc(m.id)}" aria-pressed="${active}" title="${esc(m.description)}" ${disabled}>
        <span class="method-id">${esc(m.id)}</span>
        <span class="method-name">${esc(m.label)}</span>
      </button>`;
    }).join("");

    const facts = session
      ? [
          ["Graph", session.graph.graph_id],
          ["Graph version", session.graph.version],
          ["Nodes / segments", `${int(session.graph.node_count)} / ${int(session.graph.segment_count)}`],
          ["Synthetic units", String((session.units || []).length)],
          ...(session.request
            ? [
                ["Request", session.request.request_id],
                ["Requester", session.request.requester_name],
                ["Submitted", session.request.created_at_utc]
              ]
            : [["Case", session.scenario.case_id]]),
          ["Data label", session.data_notice]
        ]
      : [["Graph", "loading…"]];

    return `<aside class="rail" aria-label="Requests, scenarios and method selection">
      <section class="rail-block">
        <div class="rail-heading"><span class="eyebrow">Locality requests</span><span class="count">${requests.length} in queue</span></div>
        <p class="rail-note">Synthetic emergency requests from the resident portal. Selecting one opens its route case for dispatcher review.</p>
        <div class="queue-list" role="group" aria-label="Locality emergency requests">${renderQueueCards()}</div>
      </section>
      <section class="rail-block">
        <div class="rail-heading"><span class="eyebrow">Scripted demo cases</span><span class="count">${meta.scenarios.length} fixtures</span></div>
        <p class="rail-note">Five deterministic fixtures on a synthetic 5×6 grid or a hand-built three-node corridor.</p>
        <div class="scenario-list" role="group" aria-label="Scripted demo cases">${scenarioButtons}</div>
      </section>
      <section class="rail-block">
        <div class="rail-heading"><span class="eyebrow">Routing method</span><span class="count">${esc(activeMethod.id)}</span></div>
        <div class="method-grid" role="group" aria-label="Routing method">${methodButtons}</div>
        <p class="method-desc"><strong>${esc(activeMethod.id)}</strong> · ${esc(activeMethod.label)} — ${esc(activeMethod.description)}</p>
      </section>
      <section class="rail-block">
        <div class="rail-heading"><span class="eyebrow">Session facts</span></div>
        <dl class="fact-list">${facts.map(([k, v]) => `<div class="fact-row"><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join("")}</dl>
        <p class="fine" style="margin-top:10px">Synthetic fixture only. No OSM extract, real Accra roads or real response units are loaded.</p>
      </section>
    </aside>`;
  }

  function renderFooter() {
    return `<footer class="footer">
      <span><strong>Simulation only.</strong> FloodRoute is a research prototype and not an operational emergency tool or emergency channel. Every graph, unit, closure report, locality request, incident and alert draft here is synthetic; nothing is sent to real services.</span>
      <span class="footer-right">Offline · loopback only · no network feeds</span>
    </footer>`;
  }

  // ------------------------------------------------------------------
  // Case header and stepper
  // ------------------------------------------------------------------

  function phaseInfo(session) {
    const trip = session.trip;
    switch (session.phase) {
      case "awaiting_human":
        return { label: "Awaiting human review", tone: "mint", step: 1 };
      case "pending_replan":
        return { label: "Revised route to review", tone: "amber", step: 2 };
      case "traveling":
        return { label: "Simulated trip running", tone: "mint", step: 2 };
      case "abstain":
        return { label: "Abstained · referred", tone: "coral", step: 1 };
      case "completed": {
        const traversed = Boolean(trip && trip.traversals && trip.traversals.length);
        if (trip && trip.human_rejected) return { label: "Rejected · no trip", tone: "amber", step: 4 };
        if (trip && trip.abstained && !traversed) return { label: "Abstained · no trip", tone: "amber", step: 4 };
        return { label: "Run complete", tone: executedTone(session), step: 4 };
      }
      case "error":
        return { label: "Session error", tone: "coral", step: 0 };
      default:
        return { label: "Starting", tone: "mint", step: 0 };
    }
  }

  function renderCaseHead(session) {
    const info = phaseInfo(session);
    const sc = session.scenario;
    const steps = ["Agent brief", "Human gate", "Simulated trip", "Outcome"];
    const stepHtml = steps.map((label, i) => {
      const link = i ? '<span class="step-link" aria-hidden="true"></span>' : "";
      let cls = "";
      let marker = i + 1;
      if (i < info.step) {
        cls = "is-done";
        marker = "✓";
      } else if (i === info.step) {
        cls = `is-active tone-${info.tone}`;
      }
      return `${link}<span class="step ${cls}"${i === info.step ? ' aria-current="step"' : ""}><span class="step-num">${marker}</span>${esc(label)}</span>`;
    }).join("");

    const req = session.request;
    const sevTone = SEVERITY_TONE[req ? req.severity : "medium"] || "amber";
    const chips = req
      ? [
          `Request <code>${esc(req.request_id)}</code>`,
          `Emergency <strong>${esc(EMERGENCY_LABEL[req.emergency_type] || req.emergency_label)}</strong>`,
          `Severity <strong>${esc(SEVERITY_LABEL[req.severity] || req.severity)}</strong>`,
          `People affected ${req.people_affected === null || req.people_affected === undefined ? "not stated" : esc(int(req.people_affected))}`,
          `Submitted ${esc(req.created_at_utc)}`,
          `Sim clock t₀ = ${esc(num(sc.decision_time_s, 0))} s`,
          `Method <strong>${esc(session.method)}</strong>`,
          `<span class="meta-chip-warn" style="border:0;padding:0;background:none">Fixture request · not a frozen evaluation case</span>`
        ]
      : [
          `Case <code>${esc(sc.case_id)}</code>`,
          `Seed ${esc(sc.seed)}`,
          `Profile ${esc(sc.profile || "—")}`,
          `Sim clock t₀ = ${esc(num(sc.decision_time_s, 0))} s`,
          `Method <strong>${esc(session.method)}</strong>`,
          `<span class="meta-chip-warn" style="border:0;padding:0;background:none">Not a frozen evaluation case</span>`
        ];

    const main = req
      ? `<div class="eyebrow-row">
          <span class="severity-pill tone-${sevTone}">${esc(SEVERITY_LABEL[req.severity] || req.severity)} severity</span>
          <span class="tag tone-${sevTone}">REQUEST</span>
          <span class="eyebrow">${esc(req.request_id)} · ${esc(session.data_notice)}</span>
        </div>
        <div class="request-title-row">
          <span class="case-emergency-icon tone-${sevTone}">${icon(EMERGENCY_ICON[req.emergency_type] || "alert", 22)}</span>
          <div>
            <h1 class="case-title">${esc(EMERGENCY_LABEL[req.emergency_type] || req.emergency_label)}</h1>
            <p class="case-sub">Reported by <strong>${esc(req.requester_name)}</strong> <span aria-hidden="true">·</span> ${esc(req.locality_label)} <span aria-hidden="true">·</span> simulated citizen request</p>
          </div>
        </div>
        <blockquote class="request-quote">
          <span class="eyebrow">What the caller reported</span>
          <p>${esc(req.description || "No further description was provided in the request.")}</p>
          <footer>${req.contact ? `Simulated callback note: “${esc(req.contact)}” · ` : ""}Request received ${esc(req.created_at_utc)} · synthetic fixture only</footer>
        </blockquote>
        <div class="meta-chips">${chips.map((c) => `<span class="meta-chip">${c}</span>`).join("")}</div>`
      : `<div class="eyebrow-row">
          <span class="tag tone-${esc(sc.tone)}">${esc(sc.tag)}</span>
          <span class="eyebrow">${esc(session.data_notice)}</span>
        </div>
        <h1 class="case-title">${esc(sc.title)}</h1>
        <p class="case-sub">${esc(sc.subtitle)} <span aria-hidden="true">·</span> ${esc(sc.source_description || sc.purpose || "")}</p>
        <div class="meta-chips">${chips.map((c) => `<span class="meta-chip">${c}</span>`).join("")}</div>`;

    return `<section class="case-head" aria-label="Case overview">
      <div class="case-head-main">${main}</div>
      <div class="case-head-side">
        <div class="stepper" role="list" aria-label="Workflow progress">${stepHtml}</div>
      </div>
    </section>`;
  }

  // ------------------------------------------------------------------
  // Decision brief
  // ------------------------------------------------------------------

  function routeChips(nodes, muted = false) {
    const list = nodes || [];
    if (!list.length) return `<span class="fine">—</span>`;
    return `<div class="route-line ${muted ? "is-muted" : ""}">` + list.map((n, i) =>
      `${i ? '<span class="route-arrow" aria-hidden="true">→</span>' : ""}<span class="route-node">${esc(n)}</span>`
    ).join("") + `</div>`;
  }

  function statTile(label, valueHtml) {
    return `<div class="metric-tile"><dt>${esc(label)}</dt><dd>${valueHtml}</dd></div>`;
  }

  function miniStat(label, value) {
    return `<div class="mini-stat"><dt>${esc(label)}</dt><dd>${esc(value)}</dd></div>`;
  }

  function formulaStrip(method, config) {
    if (method === "B0" || method === "B1") {
      return `<div class="formula"><code>c(e) = t(e)</code><span>${esc(method)} ignores closure reports and minimises ${method === "B0" ? "uniform edge cost" : "travel time"}; λ is not applied.</span></div>`;
    }
    return `<div class="formula"><code>c(e) = t(e) × (1 + λ × r(e))</code><span>r(e) ∈ [0, 1] is a routing-cost penalty, not a probability of flooding · λ = ${esc(num(config.lambda, 1))} · verified report closures are treated as impassable.</span></div>`;
  }

  function renderCandidates(session, decision) {
    const unitById = {};
    for (const u of session.units || []) unitById[u.unit_id] = u;
    const rows = (decision.candidates || []).map((c) => {
      const unit = unitById[c.unit_id];
      const unavailable = c.note === "unavailable" || (unit && !unit.available);
      let status = "Alternative";
      let tagCls = "";
      if (unavailable) {
        status = "Unavailable";
        tagCls = "is-offline";
      } else if (!c.found) {
        status = "No finite-cost route";
        tagCls = "is-stale";
      } else if (c.selected) {
        status = "Selected";
        tagCls = "is-selected";
      }
      return `<tr class="${c.selected ? "is-selected" : ""}">
        <td><strong>${esc(c.unit_id)}</strong></td>
        <td>${esc(c.start_node || "—")}</td>
        <td><span class="row-tag ${tagCls}">${esc(status)}</span></td>
        <td class="num">${c.cost === null || c.cost === undefined ? "—" : `${esc(num(c.cost, 1))} s`}</td>
        <td class="num">${c.travel_time_s === null || c.travel_time_s === undefined ? "—" : `${esc(num(c.travel_time_s, 1))} s`}</td>
        <td class="num">${c.found ? int(c.nodes_expanded) : "—"}</td>
      </tr>`;
    }).join("");
    return `<div class="table-wrap"><table class="data">
      <thead><tr><th>Unit</th><th>Start</th><th>Status</th><th class="num">Method cost</th><th class="num">Travel time</th><th class="num">Nodes</th></tr></thead>
      <tbody>${rows || `<tr><td colspan="6" class="muted">No candidate units were evaluated.</td></tr>`}</tbody>
    </table></div>`;
  }

  function renderRecommendBrief(session, decision, pending) {
    const rec = decision.recommendation;
    const route = rec.route;
    const config = session.config;
    const overrideView = isOverrideDecision(session, decision);
    const pillLabel = pending
      ? "Revised recommendation"
      : overrideView
        ? "Dispatcher override"
        : session.phase === "awaiting_human"
          ? "Recommendation · awaiting review"
          : "Agent recommendation";
    const pillTone = pending ? "amber" : overrideView ? "violet" : "mint";
    const startNode = (route.node_path && route.node_path[0]) || "—";
    const threshold = Number(config.cost_threshold_s);
    const cost = Number(route.cost);
    const usage = threshold > 0 ? (cost / threshold) * 100 : 0;
    const barTone = usage >= 90 ? "coral" : usage >= 65 ? "amber" : "mint";
    const rs = rec.risk_summary;
    const method = session.method;
    const initialReferral = session.initial_decision && session.initial_decision.referral;

    const overrideNotice = overrideView
      ? `<div class="notice-strip tone-violet">${icon("swap", 15)}<span><strong>Dispatcher override.</strong> The agent originally abstained${initialReferral ? ` <code>${esc(initialReferral.reason_code)}</code> (${esc(initialReferral.message)})` : ""}. This route was built and validated by the engine after an explicit human override; the original referral stays in the audit trail.</span></div>`
      : "";

    const riskCard = (() => {
      if (!rs) {
        return `<div class="risk-route">
          <p class="fine" style="color:var(--ink-2);font-size:12.8px">This method routes on travel time only. Closure reports are shown in the evidence panel for context, but they do not change route cost.</p>
          <div class="risk-chip-row"><span class="risk-chip">${esc(method)} · risk penalty not applied</span></div>
        </div>`;
      }
      const segs = rs.segments_on_route_with_risk || [];
      const chips = segs.map((s) => {
        const meta = RISK_STATUS[s.status] || { cls: "", label: s.status };
        return `<span class="risk-chip ${meta.cls}" title="${esc(s.rationale || "")}">${esc(s.segment_id)} · ${esc(meta.label)} · r=${esc(num(s.risk, 2))}</span>`;
      }).join("");
      const stale = rs.stale_report_ids || [];
      return `<div class="risk-route">
        ${segs.length ? `<div class="risk-chip-row">${chips}</div>` : `<p style="color:var(--ink-2);font-size:12.8px;line-height:1.5">No segments on the chosen route carried modelled risk at decision time.</p>`}
        <p class="fine">Fresh reported closures carry infinite cost and are avoided. Residual risk raises cost through r(e); it is a cost penalty, not a probability of flooding.</p>
        ${stale.length ? `<p class="fine">Stale reports ignored in this assessment: <code>${esc(stale.join(", "))}</code></p>` : ""}
      </div>`;
    })();

    const stats = rs
      ? [
          ["Risk penalty", `${num(rs.total_risk_penalty_s, 1)} s`],
          ["Max r(e) on route", num(rs.max_risk_on_route, 3)],
          ["λ (risk weight)", num(rs.lambda, 1)],
          ["Conflicts at decision", int(rs.conflict_count)],
          ["Reports considered", String((rs.reports_considered || []).length)],
          ["Nodes expanded (all units)", int(decision.nodes_expanded_total)]
        ]
      : [
          ["Risk penalty", "not modelled"],
          ["Max r(e) on route", "not modelled"],
          ["λ (risk weight)", "not applied"],
          ["Conflicts at decision", "not assessed"],
          ["Reports considered", String((decision.reports_considered || []).length)],
          ["Nodes expanded (all units)", int(decision.nodes_expanded_total)]
        ];

    return `<section class="panel brief-panel" aria-label="Agent decision brief">
      <div class="panel-head">
        <div><span class="eyebrow">Agent decision brief</span><h2>Recommendation</h2></div>
        <span class="status-pill tone-${pillTone}">${icon("spark", 13)}${esc(pillLabel)}</span>
      </div>
      <div class="brief-body">
        ${overrideNotice}
        <div class="rec-hero">
          <div class="unit-badge ${overrideView ? "tone-violet" : ""}">${esc(rec.unit_id)}</div>
          <div class="rec-hero-main">
            <div class="rec-hero-title">Unit ${esc(rec.unit_id)} <small>from ${esc(startNode)} · synthetic responder</small></div>
            ${routeChips(route.node_path)}
          </div>
          <dl class="rec-hero-side">
            ${statTile("Travel time", `${esc(num(route.travel_time_s, 1))} <small>s</small>`)}
            ${statTile("Method cost", `${esc(num(route.cost, 1))} <small>s</small>`)}
          </dl>
        </div>
        <div class="threshold-block">
          <div class="threshold-head">
            <span class="threshold-title">Cost-threshold check</span>
            <span class="threshold-value">${esc(num(cost, 1))} s of ${esc(num(threshold, 1))} s · ${esc(num(usage, 1))}% used</span>
          </div>
          <div class="threshold-track" role="img" aria-label="Method cost uses ${esc(num(usage, 1))} percent of the configured abstention threshold">
            <div class="threshold-fill tone-${barTone}" style="width:${clamp(usage, 0, 100).toFixed(1)}%"></div>
          </div>
          <p>The cost threshold is the configured abstention rule: a route is recommended only when its method cost is at or below ${esc(num(threshold, 1))} s. It is a design parameter, not a forecast of outcomes.</p>
        </div>
        <blockquote class="rationale"><span class="eyebrow">Agent rationale</span>${esc(rec.rationale)}</blockquote>
        <div class="brief-grid">
          <div class="sub-card"><h4>Route risk at decision time</h4>${riskCard}</div>
          <div class="sub-card"><h4>Decision statistics</h4><dl class="mini-stats">${stats.map(([k, v]) => miniStat(k, v)).join("")}</dl></div>
        </div>
        <div class="sub-card">
          <h4>Candidate units evaluated</h4>
          ${renderCandidates(session, decision)}
          <p class="fine" style="margin-top:8px">Each available unit gets one route search under ${esc(method)}; the engine selects the feasible candidate with the lowest method cost. Nodes expanded is summed across all units.</p>
        </div>
        ${formulaStrip(method, config)}
      </div>
    </section>`;
  }

  function renderAbstainBrief(session, decision, phase) {
    const referral = decision.referral || session.referral || (session.trip && session.trip.referral) || {};
    const ev = referral.evidence || {};
    const cards = [];

    if (Array.isArray(ev.conflicts) && ev.conflicts.length) {
      const rows = ev.conflicts.map((c) =>
        `<div class="conflict-row"><strong>${esc(c.segment_id)}</strong><p>Closed: ${esc(shortList(c.closed_report_ids))}<br>Reopened: ${esc(shortList(c.reopened_report_ids))}</p></div>`
      ).join("");
      cards.push(`<div class="evidence-card"><h4>Conflicts at decision time</h4>${rows}</div>`);
    }
    if (isNum(ev.snap_distance_m)) {
      const ratio = clamp((Number(ev.snap_distance_m) / Math.max(Number(ev.threshold_m) || 1, 1)) * 100, 0, 100);
      cards.push(`<div class="evidence-card"><h4>Snap-distance check</h4>
        <p>Reported incident is <strong>${esc(metres(ev.snap_distance_m))}</strong> from nearest node <code>${esc(ev.nearest_node || "—")}</code>; configured limit is ${esc(metres(ev.threshold_m))}.</p>
        <div class="risk-bar is-closed" style="margin-top:8px"><span style="width:${ratio.toFixed(0)}%"></span></div>
      </div>`);
    }
    if (Array.isArray(ev.failed) && ev.failed.length) {
      const rows = ev.failed.map((f) =>
        `<p><code>${esc(f.unit_id)}</code> from ${esc(f.start_node)}: no finite-cost route (${esc(int(f.nodes_expanded))} nodes expanded)</p>`
      ).join("");
      cards.push(`<div class="evidence-card"><h4>Units searched</h4>${rows}</div>`);
    } else if (Array.isArray(ev.available_units_searched) && ev.available_units_searched.length) {
      cards.push(`<div class="evidence-card"><h4>Units searched</h4><p><code>${esc(ev.available_units_searched.join(", "))}</code></p></div>`);
    }
    if (ev.goal_node) {
      cards.push(`<div class="evidence-card"><h4>Incident node</h4><p><code>${esc(ev.goal_node)}</code>${ev.incident_node ? ` · snapped node <code>${esc(ev.incident_node)}</code>` : ""}</p></div>`);
    }
    if (referral.best_available && typeof referral.best_available === "object") {
      const rows = Object.keys(referral.best_available).map((k) => {
        const value = referral.best_available[k];
        const shown = value !== null && typeof value === "object" ? JSON.stringify(value) : String(value);
        return `<p><code>${esc(k)}</code>: ${esc(shown)}</p>`;
      }).join("");
      cards.push(`<div class="evidence-card"><h4>Best available candidate</h4>${rows}</div>`);
    }
    const considered = ev.reports_considered || decision.reports_considered || [];
    const stale = ev.stale_report_ids || [];
    cards.push(`<div class="evidence-card"><h4>Reports considered</h4><p>${considered.length} closure report(s) assessed at t = ${esc(num(decision.decision_time_s, 1))} s.${stale.length ? ` ${stale.length} stale report(s) ignored.` : ""}</p></div>`);

    return `<section class="panel brief-panel" aria-label="Agent decision brief">
      <div class="panel-head">
        <div><span class="eyebrow">Agent decision brief</span><h2>Abstain and refer</h2></div>
        <span class="status-pill tone-coral">${icon("alert", 13)}Abstain &amp; refer</span>
      </div>
      <div class="brief-body">
        <div class="referral-hero">
          <div class="referral-icon">${icon("alert", 21)}</div>
          <div>
            <h3>${esc(referral.message || "The agent referred this case to a human.")}</h3>
            <p>Reason code <code>${esc(referral.reason_code || "not specified")}</code> · no route proposed</p>
          </div>
        </div>
        <div class="referral-action">${icon("arrowRight", 16)}<span><strong>Recommended human action:</strong> ${esc(capitalizeFirst(referral.recommended_human_action || "review this case manually before dispatch."))}</span></div>
        <div class="evidence-grid">${cards.join("")}</div>
        <div class="notice-strip tone-amber">${icon("info", 15)}<span><strong>Abstention is a first-class outcome.</strong> The agent did not propose a route, so no unit is dispatched and no simulated alert is drafted. ${phase === "abstain" ? "An explicit dispatcher override can still be attempted in the decision gate; the engine will re-validate it and may refuse." : "No trip was executed for this case."}</span></div>
        ${formulaStrip(session.method, session.config)}
      </div>
    </section>`;
  }

  function renderBrief(session) {
    const pending = session.pending_replan;
    const decision = pending ? pending.decision : session.decision;
    if (!decision) {
      return `<section class="panel brief-panel"><div class="panel-head"><div><span class="eyebrow">Agent decision brief</span><h2>Waiting for the agent</h2></div></div><div class="brief-body"><p class="fine">The session has not produced a decision yet.</p></div></section>`;
    }
    if (decision.status === "abstain") return renderAbstainBrief(session, decision, session.phase);
    if (!decision.recommendation) return "";
    return renderRecommendBrief(session, decision, pending);
  }

  // ------------------------------------------------------------------
  // Evidence tabs: reports, risk overlay, units, model
  // ------------------------------------------------------------------

  function emptyState(iconName, title, text) {
    return `<div class="empty-state">${icon(iconName, 24)}<strong>${esc(title)}</strong><span>${esc(text)}</span></div>`;
  }

  function riskTreatmentTag(overlay, segmentId, method) {
    if (!overlay) return `<span class="row-tag is-stale">Not used by ${esc(method)}</span>`;
    const edgeRisk = overlay.edges ? overlay.edges[segmentId] : null;
    if (!edgeRisk) return `<span class="row-tag is-clear">No active effect</span>`;
    const meta = RISK_STATUS[edgeRisk.status] || { cls: "", label: edgeRisk.status };
    return `<span class="row-tag ${meta.cls}" title="${esc(edgeRisk.rationale || "")}">${esc(meta.label)}</span>`;
  }

  function renderReportsTab(session, decision) {
    const overlay = session.risk_overlay;
    const reports = session.reports || [];
    const config = session.config;
    const until = session.visible_reports_until_s;
    const assessTime = overlay ? Number(overlay.decision_time_s) : Number(decision.decision_time_s);
    const intro = `<div class="tab-intro">
      <span>Closure reports visible to the agent up to simulated time <strong>t = ${esc(num(until, 1))} s</strong>. Hidden true closures are never shown here.</span>
      ${overlay ? "" : `<span class="row-tag">${esc(session.method)} ignores reports for routing</span>`}
    </div>`;
    if (!reports.length) {
      return intro + emptyState("list", "No reports visible at decision time", "The agent saw no closure reports before its first decision in this scenario.");
    }
    const rows = reports.map((r) => {
      const age = Math.max(0, assessTime - Number(r.report_time_s));
      const statusTag = r.status === "reopened"
        ? `<span class="row-tag is-reopened">Reopened</span>`
        : `<span class="row-tag is-closed">Closed</span>`;
      return `<tr>
        <td><code>${esc(r.report_id)}</code></td>
        <td><code>${esc(r.segment_id || r.edge_id)}</code></td>
        <td>${statusTag}</td>
        <td class="num">${esc(num(r.report_time_s, 1))} s</td>
        <td class="num">${esc(num(age, 1))} s</td>
        <td class="num">${esc(num(r.reliability, 3))}</td>
        <td>${esc(CHANNEL_LABEL[r.channel] || r.channel || "—")}</td>
        <td>${riskTreatmentTag(overlay, r.segment_id || r.edge_id, session.method)}</td>
      </tr>`;
    }).join("");
    return intro + `<div class="table-wrap"><table class="data">
      <thead><tr><th>Report</th><th>Segment</th><th>Status</th><th class="num">Reported at</th><th class="num">Age at assessment</th><th class="num">Reliability</th><th>Channel</th><th>Risk treatment</th></tr></thead>
      <tbody>${rows}</tbody>
    </table></div>
    <p class="fine" style="margin-top:9px">Age is measured against the risk assessment time t = ${esc(num(assessTime, 1))} s. For P1/P2, a closed report inside the hard closure window (${esc(num(config.hard_closure_max_age_s, 0))} s) is treated as impassable; an older closure becomes residual risk; reports older than the stale window (${esc(num(config.report_stale_after_s, 0))} s) are ignored. Report channels and reliabilities are synthetic.</p>`;
  }

  function renderRiskTab(session, decision) {
    const overlay = session.risk_overlay;
    const assessTime = overlay ? Number(overlay.decision_time_s) : Number(decision.decision_time_s);
    const intro = `<div class="tab-intro">
      <span>Agent-visible risk overlay at assessment time <strong>t = ${esc(num(assessTime, 1))} s</strong>. r(e) ∈ [0, 1] is a routing-cost penalty, not a probability of flooding.</span>
      <code>c(e) = t(e) × (1 + λ × r(e))</code>
    </div>`;
    if (!overlay) {
      return intro + emptyState("layers", `No overlay available for method ${session.method}`, `This method routes on travel time only. Switch to P1 or P2 in the left rail to see how closure reports become cost penalties.`);
    }
    const edges = Object.values(overlay.edges || {}).sort(
      (a, b) => Number(b.risk || 0) - Number(a.risk || 0) || String(a.segment_id).localeCompare(String(b.segment_id))
    );
    const items = edges.map((e) => {
      const meta = RISK_STATUS[e.status] || { cls: "", label: e.status };
      const width = clamp(Number(e.risk || 0) * 100, 0, 100).toFixed(1);
      const reports = (e.report_ids || []).length ? ` · reports: ${e.report_ids.join(", ")}` : "";
      return `<div class="risk-item">
        <span class="risk-seg">${esc(e.segment_id)}</span>
        <div class="risk-detail">
          <span class="row-tag ${meta.cls}">${esc(meta.label)}</span>
          <p>${esc(e.rationale || "")}${esc(reports)}</p>
        </div>
        <div class="risk-bar-wrap">
          <span class="risk-value">r = ${esc(num(e.risk, 3))}</span>
          <div class="risk-bar ${meta.cls}" role="img" aria-label="Risk penalty ${esc(num(e.risk, 3))} on ${esc(e.segment_id)}"><span style="width:${width}%"></span></div>
        </div>
      </div>`;
    }).join("");

    const notes = [];
    const conflicts = overlay.conflicts || [];
    if (conflicts.length) {
      const text = conflicts.map((c) => `${c.segment_id}: closed ${shortList(c.closed_report_ids)} vs reopened ${shortList(c.reopened_report_ids)}`).join(" · ");
      notes.push(`<span class="row-tag is-conflict">Conflicts</span> ${esc(text)}`);
    }
    if ((overlay.stale_report_ids || []).length) {
      notes.push(`<span class="row-tag is-stale">Stale ignored</span> <code>${esc(overlay.stale_report_ids.join(", "))}</code>`);
    }
    if ((overlay.ignored_future_report_ids || []).length) {
      notes.push(`<span class="row-tag is-stale">Future ignored</span> <code>${esc(overlay.ignored_future_report_ids.join(", "))}</code>`);
    }
    notes.push(`<span class="row-tag is-clear">Considered</span> <code>${esc(shortList(overlay.considered_report_ids || [], "none"))}</code>`);

    return intro +
      (edges.length
        ? `<div class="risk-list">${items}</div>`
        : emptyState("shield", "No closure-report risk was modelled", "No active closure report touched the graph at this decision time.")) +
      `<div class="tab-intro" style="margin:12px 0 0;gap:6px 12px">${notes.join("")}</div>`;
  }

  function renderUnitsTab(session) {
    const active = decisionFor(session);
    const activeUnit = active && active.recommendation ? active.recommendation.unit_id : null;
    const rows = (session.units || []).map((u) => {
      const onMap = u.unit_id === activeUnit;
      return `<tr class="${onMap ? "is-selected" : ""}">
        <td><strong>${esc(u.unit_id)}</strong></td>
        <td>${esc(u.kind || "responder")}</td>
        <td><code>${esc(u.node_id)}</code></td>
        <td>${u.available ? `<span class="row-tag is-clear">Available</span>` : `<span class="row-tag is-offline">Unavailable</span>`}</td>
        <td>${onMap ? `<span class="row-tag is-selected">Highlighted on map</span>` : `<span class="muted">—</span>`}</td>
      </tr>`;
    }).join("");
    return `<div class="tab-intro"><span>Synthetic responder units at fixture nodes. Availability is fixture data, not a live resource picture.</span></div>
      <div class="table-wrap"><table class="data">
        <thead><tr><th>Unit</th><th>Kind</th><th>Start node</th><th>Status</th><th>Map</th></tr></thead>
        <tbody>${rows}</tbody>
      </table></div>
      <p class="fine" style="margin-top:9px">The engine re-validates the chosen unit on every override and refuses units with no finite-cost route or unavailable status. Mid-trip reassignment to another unit is not implemented in this prototype.</p>`;
  }

  function renderModelTab(session) {
    const c = session.config;
    const speeds = Object.entries(c.speeds_mps || {}).map(([k, v]) => `${k} ${v} m/s`).join(" · ");
    const cells = [
      ["λ (risk weight)", num(c.lambda, 1), "Multiplier on r(e) in the edge cost"],
      ["Cost threshold", `${num(c.cost_threshold_s, 0)} s`, "Abstain if the best route cost exceeds this value"],
      ["Snap distance", `${num(c.snap_distance_m, 0)} m`, "Maximum distance from a distress report to the graph"],
      ["Risk τ (recency)", `${num(c.risk_tau_s, 0)} s`, "Time constant for recency weighting of reports"],
      ["Hard closure window", `${num(c.hard_closure_max_age_s, 0)} s`, "Fresh closed reports within this age count as impassable"],
      ["Report stale after", `${num(c.report_stale_after_s, 0)} s`, "Reports older than this are ignored"],
      ["Conflict window", `${num(c.conflict_window_s, 0)} s`, "Window for detecting closed vs reopened conflicts"],
      ["Max replans", int(c.max_replans), "Mid-trip replanning cap (P2 only)"],
      ["Model config version", c.config_version, "Session snapshot value"],
      ["Speed table", c.speed_table_version, speeds]
    ];
    return `<div class="tab-intro"><span>Method <strong>${esc(session.method)}</strong> · ${esc(session.method_description)}</span><span class="row-tag">${esc(c.status || "prototype defaults")}</span></div>
      <dl class="config-grid">${cells.map(([k, v, note]) => `<div class="config-cell"><dt>${esc(k)}</dt><dd>${esc(v)}<small>${esc(note)}</small></dd></div>`).join("")}</dl>
      <p class="fine" style="margin-top:11px">Source: ${esc(session.scenario.graph_source)} · generator ${esc(session.scenario.generator_version || "fixture")} · ${esc(session.data_notice)}. These are untuned prototype defaults; dev-set tuning has not been performed and the 200-case frozen evaluation has not been run.</p>`;
  }

  function renderEvidence(session) {
    const decision = decisionFor(session);
    const overlay = session.risk_overlay;
    const reports = session.reports || [];
    const tabs = [
      { id: "reports", label: "Field reports", count: reports.length },
      { id: "risk", label: "Risk overlay", count: overlay && overlay.edges ? Object.keys(overlay.edges).length : 0 },
      { id: "units", label: "Units", count: (session.units || []).length },
      { id: "model", label: "Model & data", count: null }
    ];
    let active = state.evidenceTab;
    if (!tabs.some((t) => t.id === active)) active = "reports";
    const tabHtml = tabs.map((t) => `<button type="button" class="tab" role="tab" id="tab-${t.id}" aria-selected="${t.id === active}" aria-controls="evidence-panel" tabindex="${t.id === active ? "0" : "-1"}" data-action="tab" data-tab="${t.id}">${esc(t.label)}${t.count === null ? "" : `<span class="tab-count">${t.count}</span>`}</button>`).join("");
    let panel;
    if (active === "reports") panel = renderReportsTab(session, decision);
    else if (active === "risk") panel = renderRiskTab(session, decision);
    else if (active === "units") panel = renderUnitsTab(session);
    else panel = renderModelTab(session);
    return `<section class="panel evidence-panel" aria-label="Case evidence">
      <div class="tabs" role="tablist" aria-label="Evidence views">${tabHtml}</div>
      <div class="tab-panel" id="evidence-panel" role="tabpanel" aria-labelledby="tab-${active}" tabindex="0">${panel}</div>
    </section>`;
  }

  // ------------------------------------------------------------------
  // Side column: human decision gate
  // ------------------------------------------------------------------

  function gateErrorHtml() {
    if (!state.gateError) return "";
    return `<div class="gate-error" role="alert">${icon("alert", 16)}<div><strong>Decision not recorded</strong>${esc(state.gateError)}</div></div>`;
  }

  function unitSelectHtml(session, decision) {
    const recommended = decision && decision.recommendation ? decision.recommendation.unit_id : null;
    const options = (session.units || []).map((u) => {
      const suffix = !u.available ? " · unavailable" : (u.unit_id === recommended ? " · recommended" : "");
      return `<option value="${esc(u.unit_id)}" ${u.unit_id === state.selectedUnit ? "selected" : ""} ${u.available ? "" : "disabled"}>${esc(u.unit_id)} · node ${esc(u.node_id)}${suffix}</option>`;
    }).join("");
    return `<label class="field">
      <span>Override unit <em>engine re-validates the route</em></span>
      <select id="override-unit" name="override_unit_id" ${state.busy ? "disabled" : ""}>${options}</select>
    </label>`;
  }

  function reasonFieldHtml() {
    const length = (state.reason || "").length;
    return `<label class="field">
      <span>Reason <em>optional · recorded in the audit trail</em></span>
      <textarea id="decision-reason" name="reason" maxlength="400" rows="2" placeholder="e.g. field team confirmed the closure by radio…" ${state.busy ? "disabled" : ""}>${esc(state.reason)}</textarea>
      <span class="char-count" id="char-count" aria-hidden="true">${length}/400</span>
    </label>`;
  }

  function choiceHtml(option) {
    const checked = Boolean(option.checked);
    const disabled = Boolean(option.disabled);
    return `<label class="choice ${checked ? "is-selected" : ""} ${disabled ? "is-disabled" : ""}" data-tone="${esc(option.tone)}">
      <input type="radio" name="decision" value="${esc(option.value)}" data-choice="decision" ${checked ? "checked" : ""} ${disabled || state.busy ? "disabled" : ""}>
      <span class="choice-dot" aria-hidden="true"></span>
      <span class="choice-body">
        <span class="choice-title">${esc(option.title)}</span>
        <span class="choice-sub">${esc(option.sub)}</span>
      </span>
    </label>`;
  }

  function submitButtonHtml(label, tone) {
    const busy = state.busy;
    return `<button type="submit" class="btn btn-primary tone-${esc(tone)}" ${busy ? "disabled" : ""}>${icon(busy ? "clock" : "arrowRight", 16)}<span>${esc(busy ? "Recording decision…" : label)}</span></button>`;
  }

  function renderInitialGate(session) {
    const decision = session.decision;
    const rec = decision.recommendation;
    const startNode = (rec.route.node_path && rec.route.node_path[0]) || "—";
    const actions = [
      { value: "confirm", tone: "mint", title: "Confirm", sub: "Accept the recommendation and draft a simulated alert.", submit: "Confirm and start simulated trip" },
      { value: "reject", tone: "coral", title: "Reject", sub: "Stop the simulated dispatch. No alert is drafted.", submit: "Reject and stop the simulated dispatch" },
      { value: "override", tone: "violet", title: "Override unit", sub: "Send a different unit. The engine re-validates a route before anything moves.", submit: "Override and start simulated trip" }
    ];
    const selected = actions.some((a) => a.value === state.selectedAction) ? state.selectedAction : "confirm";
    const active = actions.find((a) => a.value === selected);
    const choices = actions.map((a) => choiceHtml({ ...a, checked: a.value === selected })).join("");

    return `<section class="panel gate-panel tone-${active.tone}" aria-label="Human decision gate">
      <div class="panel-head">
        <div><span class="eyebrow">Step 2 · Human in the loop</span><h2>Decision gate</h2></div>
        <span class="phase-chip tone-mint"><span class="pulse-dot" aria-hidden="true"></span>Awaiting review</span>
      </div>
      <div class="gate-body">
        <p class="gate-lead">The agent proposes <strong>${esc(rec.unit_id)} from ${esc(startNode)}</strong> via <strong>${esc(rec.route.node_path.join(" → "))}</strong>. Nothing moves until you act. Your action, unit, reason and UTC time are recorded in the audit trail.</p>
        <form class="composer" id="decision-form" novalidate>
          <div class="choice-grid" role="radiogroup" aria-label="Choose a human decision">${choices}</div>
          ${selected === "override" ? unitSelectHtml(session, decision) : ""}
          ${reasonFieldHtml()}
          ${gateErrorHtml()}
          ${submitButtonHtml(active.submit, active.tone)}
          <p class="fine">A decision is submitted only when you press the button. Nothing leaves this browser, and a simulated alert draft is created only after a confirm or override.</p>
        </form>
      </div>
    </section>`;
  }

  function renderReplanGate(session) {
    const pending = session.pending_replan;
    const rec = pending.decision.recommendation;
    const current = (rec.route.node_path && rec.route.node_path[0]) || "the current node";
    const triggerChips = (pending.trigger_reports || []).map((r) =>
      `<span class="trigger-chip">${icon("alert", 11)}${esc(r.report_id)} · ${esc(r.segment_id)} ${esc(r.status)}</span>`
    ).join("");
    const actions = [
      { value: "confirm", tone: "amber", title: "Confirm revised route", sub: "Accept the revised route from the current node and draft a simulated alert update.", submit: "Confirm revised route" },
      { value: "reject", tone: "coral", title: "Reject revision", sub: `Stop the simulated trip at ${current}. No further alert is drafted.`, submit: "Reject revision and stop trip" }
    ];
    const selected = state.selectedAction === "reject" ? "reject" : "confirm";
    const active = actions.find((a) => a.value === selected);
    const choices = actions.map((a) => choiceHtml({ ...a, checked: a.value === selected })).join("") +
      choiceHtml({ value: "override", tone: "violet", title: "Override unit", sub: "Not available mid-trip in this prototype. Confirm the revised route or stop the trip.", disabled: true });

    return `<section class="panel gate-panel tone-amber" aria-label="Human decision gate">
      <div class="panel-head">
        <div><span class="eyebrow">Step 3 · Mid-trip revision</span><h2>Review revised route</h2></div>
        <span class="phase-chip tone-amber"><span class="pulse-dot" aria-hidden="true"></span>Revision paused</span>
      </div>
      <div class="gate-body">
        <p class="gate-lead">New closure reports arrived mid-trip and the simulated unit is paused at <strong>${esc(current)}</strong>. The agent proposes a revised route. The trip stays paused until you decide.</p>
        <div class="diff-card">
          <div class="diff-row"><span class="diff-label">Was</span><div>${routeChips(pending.previous_route, true)}</div></div>
          <div class="diff-row"><span class="diff-label">Now</span><div>${routeChips(rec.route.node_path, false)}</div></div>
          <div class="trigger-list">${triggerChips || '<span class="diff-note">No trigger report ids were returned.</span>'}</div>
          <p class="diff-note">Replan ${int(pending.replan_number)} of max ${int(pending.max_replans)} · triggered at t = ${esc(num(pending.triggered_at_s, 1))} s. Rejecting halts the simulated trip at this node.</p>
        </div>
        <form class="composer" id="decision-form" novalidate>
          <div class="choice-grid" role="radiogroup" aria-label="Choose a decision on the revised route">${choices}</div>
          ${reasonFieldHtml()}
          ${gateErrorHtml()}
          ${submitButtonHtml(active.submit, active.tone)}
          <p class="fine">Confirmed revisions produce a new simulated alert draft for the remainder of the route. Override is disabled mid-trip because reassignment is not implemented in this prototype.</p>
        </form>
      </div>
    </section>`;
  }

  function renderTraveling(session) {
    const isP2 = session.method === "P2";
    const unit = session.decision && session.decision.recommendation ? session.decision.recommendation.unit_id : "the unit";
    return `<section class="panel gate-panel" aria-label="Simulated trip in progress">
      <div class="panel-head">
        <div><span class="eyebrow">Step 3 · Simulated trip</span><h2>Simulation running</h2></div>
        <span class="phase-chip tone-mint"><span class="pulse-dot" aria-hidden="true"></span>Traveling</span>
      </div>
      <div class="gate-body">
        <div class="travel-track" aria-hidden="true"></div>
        <p class="gate-lead">Running the simulated trip for <strong>${esc(unit)}</strong> on the synthetic graph. This panel refreshes automatically.</p>
        <ul class="phase-list">
          <li class="is-muted">${icon("check", 15)}<span>Simulated alert draft created (not sent).</span></li>
          <li class="${isP2 ? "is-ok" : "is-muted"}">${icon(isP2 ? "check" : "info", 15)}<span>${isP2 ? "P2 checks for newly observed reports at each node arrival and may ask you to review a revised route." : `${esc(session.method)} does not re-plan mid-trip; the trip runs to its end or stops.`}</span></li>
        </ul>
      </div>
    </section>`;
  }

  function renderAbstainGate(session) {
    const referral = session.referral || session.decision.referral || (session.trip && session.trip.referral) || {};
    const code = referral.reason_code || "";
    const expectedRefusal = code === "snap_distance_exceeded" || code === "malformed_distress_report";
    const hint = expectedRefusal
      ? `Overrides are expected to be refused for <code>${esc(code)}</code> referrals. You can still attempt one: the engine validates it, refuses it, and the attempt is recorded.`
      : `Only an available unit with a finite-cost route can be overridden. If no such route exists, the engine refuses the override and the attempt is recorded.`;

    return `<section class="panel gate-panel tone-coral" aria-label="Human decision gate">
      <div class="panel-head">
        <div><span class="eyebrow">Step 2 · Human in the loop</span><h2>Case referred</h2></div>
        <span class="phase-chip tone-coral">${icon("alert", 12)}Abstained</span>
      </div>
      <div class="gate-body">
        <p class="gate-lead">The agent abstained and referred this case. No route is proposed and no alert has been drafted.</p>
        <ul class="phase-list">
          <li class="is-bad">${icon("alert", 15)}<span>${esc(referral.message || "The case was referred to a human.")}</span></li>
          <li class="is-warn">${icon("arrowRight", 15)}<span><strong>Recommended:</strong> ${esc(capitalizeFirst(referral.recommended_human_action || "review this case manually."))}</span></li>
          <li class="is-muted">${icon("lock", 15)}<span>No simulated alert exists for this run.</span></li>
        </ul>
        <div class="sub-card">
          <h4>Manual override</h4>
          <form class="composer" id="decision-form" novalidate>
            ${unitSelectHtml(session, session.decision)}
            ${reasonFieldHtml()}
            ${gateErrorHtml()}
            ${submitButtonHtml("Override and dispatch anyway", "violet")}
            <p class="fine">${hint}</p>
          </form>
        </div>
        <p class="fine">An override is an explicit human decision and stays visible in the audit trail alongside the agent's referral. The trip is simulated; the evaluator-only outcome will show whether hidden closures were crossed.</p>
      </div>
    </section>`;
  }

  function outcomeInfo(session) {
    const outcome = session.outcome || {};
    const trip = session.trip || {};
    const unit = trip.executed_unit_id ? `Unit ${trip.executed_unit_id}` : "The simulated unit";
    const referral = (trip.referral && trip.referral.reason_code) ||
      (session.decision && session.decision.referral && session.decision.referral.reason_code);
    switch (outcome.status) {
      case "arrived_safe":
        return {
          tone: "mint", iconName: "check", chip: "Arrived",
          title: "Reached the incident without crossing a true closure",
          body: `${unit} arrived at the incident node at t = ${num(outcome.arrival_time_s, 1)} s. The verdict was computed against the hidden closure intervals only after the trip ended.`
        };
      case "arrived_unsafe":
        return {
          tone: "coral", iconName: "alert", chip: "Closure crossed",
          title: "Arrived through a true closure",
          body: `${unit} reached the incident, but its executed route crossed at least one segment that was truly closed in the hidden scenario. This is the evaluator verdict, not information the agent received.`
        };
      case "mid_trip_abstention":
        return {
          tone: "amber", iconName: "alert", chip: "Stopped mid-route",
          title: "Trip halted after a mid-route abstention",
          body: `${unit} stopped before reaching the incident when a newly observed report triggered a referral${referral ? ` (${referral})` : ""}. No further simulated alert was drafted.`
        };
      case "rejected":
        return {
          tone: "amber", iconName: "x", chip: "Rejected",
          title: "Dispatcher rejected the recommendation",
          body: "No simulated trip was executed and no simulated alert was drafted. The rejected proposal is drawn on the map as a dotted outline."
        };
      case "abstained":
      default:
        return {
          tone: "amber", iconName: "info", chip: "Abstained",
          title: "No trip was executed — the agent abstained",
          body: `The case was referred to a human with reason ${referral || "not specified"}. No simulated alert was drafted. Any override attempt is recorded in the audit trail.`
        };
    }
  }

  function renderOutcome(session) {
    const outcome = session.outcome;
    const trip = session.trip;
    if (!outcome || !trip) {
      return `<section class="panel gate-panel tone-coral"><div class="panel-head"><div><span class="eyebrow">Step 4 · Outcome</span><h2>Outcome unavailable</h2></div></div><div class="gate-body"><p class="gate-lead">The session completed without an outcome snapshot.</p></div></section>`;
    }
    const info = outcomeInfo(session);
    const unsafe = outcome.unsafe_segments || [];
    const unknownPassable = outcome.has_passable_route_at_dispatch === null || outcome.has_passable_route_at_dispatch === undefined;
    const stats = [
      ["Simulated unit", trip.executed_unit_id || "—"],
      ["Departed", outcome.departure_time_s === null || outcome.departure_time_s === undefined ? "—" : `t = ${num(outcome.departure_time_s, 1)} s`],
      ["Arrived", outcome.arrival_time_s === null || outcome.arrival_time_s === undefined ? "—" : `t = ${num(outcome.arrival_time_s, 1)} s`],
      ["Arrival travel time", outcome.travel_time_s === null || outcome.travel_time_s === undefined ? "—" : `${num(outcome.travel_time_s, 1)} s`],
      ["Traversals", int(outcome.traversal_count)],
      ["Nodes expanded (total)", int(trip.nodes_expanded_total)],
      ["Replans", int(trip.replan_count)],
      ["Passable route at dispatch (hidden truth)", unknownPassable ? "—" : outcome.has_passable_route_at_dispatch ? "Yes" : "No"]
    ];
    return `<section class="panel outcome-panel tone-${info.tone}" aria-label="Evaluator-only outcome">
      <div class="panel-head">
        <div><span class="eyebrow">Step 4 · Outcome</span><h2>Run complete</h2></div>
        <span class="phase-chip tone-${info.tone}">${esc(info.chip)}</span>
      </div>
      <div class="gate-body">
        <div class="outcome-hero">
          <div class="outcome-icon tone-${info.tone}">${icon(info.iconName, 22)}</div>
          <div>
            <h3>${esc(info.title)}</h3>
            <p>${esc(info.body)}</p>
          </div>
        </div>
        ${unsafe.length ? `<div class="sub-card"><h4>True closures traversed (hidden truth)</h4><div class="unsafe-list">${unsafe.map((seg) => `<span class="risk-chip is-closed">${esc(seg)}</span>`).join("")}</div></div>` : ""}
        <dl class="outcome-stats">${stats.map(([k, v]) => miniStat(k, v)).join("")}</dl>
        <div class="outcome-foot">
          <span class="badge-evaluator">${icon("eye", 12)} Evaluator-only</span>
          <button type="button" class="btn btn-quiet" data-action="new-run" ${state.busy ? "disabled" : ""}>${icon("refresh", 14)} Run again</button>
        </div>
        <p class="fine">${esc(outcome.note || "Outcome values come from the hidden simulation truth and are computed only after the run ends.")} A fixture outcome is a demo signal, not evidence for the research question.</p>
      </div>
    </section>`;
  }

  // ------------------------------------------------------------------
  // Side column: alert drafts and audit trail
  // ------------------------------------------------------------------

  function alertStageLabel(stage) {
    if (stage === "initial") return "Initial dispatch";
    const match = /^replan_(\d+)$/.exec(stage || "");
    return match ? `Replan ${match[1]}` : String(stage || "Alert");
  }

  function renderAlerts(session) {
    const alerts = session.alerts || [];
    const body = alerts.length
      ? alerts.map((alert) => {
          const stage = alert.stage || "initial";
          const match = (session.human_actions || [])
            .filter((h) => h.accepted && (stage === "initial" ? h.stage === "initial" : h.stage === "replan"))
            .slice(-1)[0];
          const confirmedVia = ACTION_LABEL[alert.confirmation_action] || alert.confirmation_action;
          const reason = alert.confirmation_reason ? `<br>Reason: “${esc(alert.confirmation_reason)}”` : "";
          const when = match ? ` · recorded ${esc(match.recorded_at_utc)}` : "";
          return `<article class="alert-draft">
            <div class="alert-draft-top">
              <span class="alert-stamp">${icon("alert", 11)}${esc(alert.banner || "SIMULATED ALERT DRAFT - NOT FOR REAL DISPATCH")}</span>
              <span class="alert-stage">${esc(alertStageLabel(stage))}</span>
            </div>
            <h4>Incident <code>${esc(alert.incident_id)}</code> → unit ${esc(alert.recommended_unit_id)}</h4>
            ${routeChips(alert.route_node_path)}
            <p style="margin-top:8px">Confirmed by <strong>${esc(alert.confirmed_by || "simulated console dispatcher")}</strong> via ${esc(confirmedVia)}${when}${reason}</p>
            <p class="fine" style="margin-top:6px">Draft only. Simulated and non-authoritative: no alert is sent and no emergency service is contacted.</p>
          </article>`;
        }).join("")
      : `<div class="empty-state">${icon("bellOff", 22)}<span><strong>No simulated alert drafted.</strong> Alerts are drafted only after a human confirms or overrides, and they are never sent.</span></div>`;
    return `<section class="panel alerts-panel" aria-label="Simulated alert drafts">
      <div class="panel-head">
        <div><span class="eyebrow">Simulated output</span><h2>Alert drafts</h2></div>
        <span class="chip chip-warn">Not sent</span>
      </div>
      <div class="alert-list">${body}</div>
    </section>`;
  }

  function eventTone(kind) {
    if (kind === "human_decision" || kind === "replan_human_decision") return "is-human";
    if (kind === "alert_drafted") return "is-alert";
    if (kind === "replan_decision" || kind === "trip_abstained" || kind === "replan_confirmed" || kind === "replan_rejected") return "is-replan";
    if (kind === "arrived") return "is-end";
    return "";
  }

  function describeEvent(ev) {
    const d = ev.details || {};
    switch (ev.kind) {
      case "observation":
        return `Agent observation · ${(d.reports_available || []).length} closure report(s) available · method ${d.method}`;
      case "initial_decision":
        return d.status === "recommend"
          ? `Agent decision: recommend unit ${d.unit_id}`
          : `Agent decision: abstain & refer (${d.referral_reason || "reason not given"})`;
      case "human_decision":
        return `Human ${d.action}${d.override_unit_id ? ` → unit ${d.override_unit_id}` : ""}${d.reason ? ` · “${d.reason}”` : ""}`;
      case "alert_drafted":
        return `Simulated alert draft created for unit ${d.unit_id} (not sent)`;
      case "node_arrived":
        return `Unit arrives at ${d.node} via ${d.segment_id || d.edge_id}`;
      case "reports_observed":
        return `New reports observed: ${(d.report_ids || []).join(", ")}`;
      case "replan_decision":
        return `Replan ${d.replan_number}: ${d.action}${d.new_node_path ? ` → ${d.new_node_path.join(" → ")}` : ""}${d.referral_reason ? ` (${d.referral_reason})` : ""}`;
      case "trip_abstained":
        return `Trip abstained at ${d.node || "current node"} (${d.reason_code || "referral"})`;
      case "replan_human_decision":
        return `Human ${d.action} on replan ${d.replan_number}${d.reason ? ` · “${d.reason}”` : ""}`;
      case "replan_confirmed":
        return `Replan ${d.replan_number} confirmed · simulated alert draft updated`;
      case "replan_rejected":
        return `Replan ${d.replan_number} rejected · simulated trip stopped`;
      case "arrived":
        return `Simulated unit arrives at ${d.node}`;
      default:
        return `${ev.kind}: ${JSON.stringify(d)}`;
    }
  }

  function renderAudit(session) {
    const actions = session.human_actions || [];
    const events = session.trip && session.trip.events ? session.trip.events : [];
    const actionItems = actions.length
      ? actions.map((a) => {
          const stage = STAGE_LABEL[a.stage] || a.stage;
          const title = `${ACTION_LABEL[a.action] || a.action} · ${stage}${a.accepted ? "" : " · refused"}`;
          const bits = [];
          if (a.override_unit_id) bits.push(`unit ${a.override_unit_id}`);
          if (a.reason) bits.push(`reason “${a.reason}”`);
          if (a.note) bits.push(a.note);
          return `<li class="audit-item ${a.accepted ? "" : "is-rejected"}">
            <span class="audit-dot" aria-hidden="true"></span>
            <div>
              <div class="audit-line"><strong>${esc(title)}</strong><span class="audit-time">${esc(a.recorded_at_utc)}</span></div>
              <p>Sim clock t = ${esc(num(a.simulated_time_s, 1))} s${bits.length ? ` · ${esc(bits.join(" · "))}` : ""}</p>
            </div>
          </li>`;
        }).join("")
      : `<li class="empty-state" style="padding:14px">${icon("list", 20)}<span>No human action recorded yet.</span></li>`;

    const eventBlock = state.auditOpen
      ? (events.length
          ? `<ol class="event-list" aria-label="Simulated trip events">${events.map((ev) =>
              `<li class="event-item ${eventTone(ev.kind || "")}"><span class="event-time">${esc(num(ev.time_s, 1))} s</span>${esc(describeEvent(ev))}</li>`
            ).join("")}</ol>`
          : `<p class="fine" style="margin-top:10px">No trip events yet. Confirm or override a recommendation to run a simulated trip.</p>`)
      : "";

    return `<section class="panel audit-panel" aria-label="Audit trail">
      <div class="panel-head">
        <div><span class="eyebrow">Traceability</span><h2>Audit trail</h2></div>
        <button type="button" class="btn btn-quiet" data-action="toggle-audit" aria-expanded="${state.auditOpen}" aria-controls="audit-events">${state.auditOpen ? "Hide events" : `Show events${events.length ? ` (${events.length})` : ""}`}</button>
      </div>
      <div class="audit-body">
        <ul class="audit-list">${actionItems}</ul>
        <div id="audit-events">${eventBlock}</div>
        <p class="fine" style="margin-top:10px">Wall-clock timestamps are UTC at the moment of the action; simulated time is scenario seconds. Every action, refusal and alert draft stays in this session log.</p>
      </div>
    </section>`;
  }

  // ------------------------------------------------------------------
  // Help dialog
  // ------------------------------------------------------------------

  function renderHelpDialog() {
    return `<dialog id="help-dialog" class="help-dialog" aria-labelledby="help-title">
      <div class="help-inner">
        <div class="help-head">
          <div><span class="eyebrow">Simulation only</span><h2 id="help-title">How this console works</h2></div>
          <button type="button" class="icon-btn" data-action="close-help" aria-label="Close help">${icon("x", 18)}</button>
        </div>
        <div class="help-body">
          <div class="help-callout"><strong>Not an operational emergency tool.</strong> FloodRoute is a research prototype. This console runs entirely on loopback with synthetic fixture graphs, synthetic units, synthetic closure reports and simulated alerts. No OSM extract or real Accra data is loaded, no network feeds are read, no alert is sent and no emergency service is contacted.</div>
          <section>
            <h3>A run in four steps</h3>
            <ol class="help-steps">
              <li><strong>Locality request.</strong> In the resident portal, pick a junction on the synthetic locality map, describe the emergency and submit. Nothing is sent anywhere: the request is queued in this local simulation and placed on the fixture graph for the dispatcher.</li>
              <li><strong>Agent brief.</strong> The agent reads only its visible inputs (distress report, agent-visible closure reports, graph, units and config) and either recommends a unit and route or abstains and refers the case.</li>
              <li><strong>Human gate.</strong> You confirm, reject or override. Rejecting stops the run; an override asks the engine to build and validate a route for the unit you chose. A refusal is recorded in the audit trail.</li>
              <li><strong>Guidance and simulated trip.</strong> The route guidance panel turns the proposed route into turn-by-turn steps on the synthetic graph. After a confirm or override, a simulated alert draft appears and the unit moves along the route in simulated time. Under P2, newly observed reports at node arrivals may trigger a revised route that you must confirm or reject.</li>
              <li><strong>Evaluator-only outcome.</strong> After the trip ends, the hidden simulation truth is compared with what the unit actually traversed. The agent never sees this truth.</li>
            </ol>
          </section>
          <section>
            <h3>Reading the numbers</h3>
            <p>For P1 and P2, route cost is <code>c(e) = t(e) × (1 + λ × r(e))</code>. Here <code>t(e)</code> is edge travel time and <code>r(e)</code> in [0, 1] is a risk penalty derived from agent-visible closure reports. It is not a probability of flooding. Fresh reports of a closed segment are treated as impassable; older closures become residual risk; stale reports are ignored.</p>
            <p>The configured cost threshold is an abstention rule: the agent recommends only when the best method cost is at or below it. The threshold does not predict outcomes. Unreported closures remain unknown to the agent, so the map can only show what the agent has observed.</p>
          </section>
          <section>
            <h3>What the controls do</h3>
            <p><strong>Confirm</strong> accepts the recommendation and drafts a simulated alert. <strong>Reject</strong> stops the run without drafting an alert. <strong>Override unit</strong> chooses another available unit; the engine re-validates the route and refuses if none exists. Overrides are not available mid-trip, and snap-distance or malformed-report referrals cannot be overridden.</p>
            <p>Reports, the risk overlay, units and model values are shown in the evidence tabs. Every human action is recorded with its UTC wall-clock time and simulated time.</p>
          </section>
          <section>
            <h3>Honest limits of this demo</h3>
            <p>The five scripted demo cases and every locality request run on fixture data: a synthetic 5×6 grid and a hand-built three-node corridor. A request maps a selected synthetic junction onto the S1 fixture conditions; it is not real Accra geocoding and nothing is sent to any emergency service. Route guidance is computed locally from fixture graph links with no GPS or live tracking. Configuration values are untuned prototype defaults. These runs are not part of the frozen 200-case evaluation, are not findings for the research question, and must not be presented as operational guidance.</p>
          </section>
        </div>
      </div>
    </dialog>`;
  }

  // ------------------------------------------------------------------
  // Shell assembly
  // ------------------------------------------------------------------

  // ------------------------------------------------------------------
  // Resident request portal
  // ------------------------------------------------------------------

  function renderLocalityPicker() {
    const rf = state.meta.request_form || {};
    const localities = rf.localities || [];
    const form = portalForm();
    if (!localities.length) return "";
    const lats = localities.map((l) => Number(l.lat));
    const lons = localities.map((l) => Number(l.lon));
    const midLat = (((Math.min(...lats) + Math.max(...lats)) / 2) * Math.PI) / 180;
    const kx = Math.cos(midLat) || 1;
    const xs = localities.map((l) => Number(l.lon) * kx);
    const ys = localities.map((l) => -Number(l.lat));
    const minX = Math.min(...xs);
    const maxX = Math.max(...xs);
    const minY = Math.min(...ys);
    const maxY = Math.max(...ys);
    const W = 360;
    const H = 310;
    const padX = 46;
    const padY = 44;
    const rawW = Math.max(maxX - minX, 1e-9);
    const rawH = Math.max(maxY - minY, 1e-9);
    const scale = Math.min((W - padX * 2) / rawW, (H - padY * 2) / rawH);
    const offX = (W - rawW * scale) / 2;
    const offY = (H - rawH * scale) / 2;
    const points = localities.map((l) => ({
      ...l,
      x: offX + (Number(l.lon) * kx - minX) * scale,
      y: offY + (-Number(l.lat) - minY) * scale,
      col: Number(String(l.node_id).slice(1))
    }));
    const byKey = {};
    for (const p of points) byKey[`${p.row}|${p.col}`] = p;
    const links = [];
    for (const p of points) {
      const right = byKey[`${p.row}|${p.col + 1}`];
      if (right) links.push(`<line class="loc-link" x1="${p.x.toFixed(1)}" y1="${p.y.toFixed(1)}" x2="${right.x.toFixed(1)}" y2="${right.y.toFixed(1)}"/>`);
      const downRow = String.fromCharCode(p.row.charCodeAt(0) + 1);
      const down = byKey[`${downRow}|${p.col}`];
      if (down) links.push(`<line class="loc-link" x1="${p.x.toFixed(1)}" y1="${p.y.toFixed(1)}" x2="${down.x.toFixed(1)}" y2="${down.y.toFixed(1)}"/>`);
    }
    const selected = points.find((p) => p.node_id === form.node_id) || points[0];
    const nodeEls = points.map((p) => {
      const isSelected = p.node_id === (selected && selected.node_id);
      const labelDy = 21;
      return `<g class="loc-node ${isSelected ? "is-selected" : ""}" data-action="pick-node" data-node="${esc(p.node_id)}" role="button" tabindex="0" aria-label="Select locality ${esc(p.label)}" aria-pressed="${isSelected}">
        ${isSelected ? `<circle class="loc-halo" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="19"/>` : ""}
        <circle class="loc-hit" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="22"/>
        <circle class="loc-dot" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${isSelected ? 7.6 : 5.2}"/>
        <text class="loc-label" x="${p.x.toFixed(1)}" y="${(p.y + labelDy).toFixed(1)}" text-anchor="middle">${esc(p.node_id)}</text>
      </g>`;
    }).join("");
    const pin = selected
      ? `<g class="loc-pin" transform="translate(${selected.x.toFixed(1)},${selected.y.toFixed(1)})" aria-hidden="true">
          <circle cx="0" cy="0" r="26"/>
          <path d="M0 0C-5 -5 -9 -9.5 -9 -14.5a9 9 0 1 1 18 0C9 -9.5 5 -5 0 0Z"/>
          <circle cx="0" cy="-14.5" r="3.2"/>
        </g>`
      : "";
    const options = localities.map((l) => `<option value="${esc(l.node_id)}" ${l.node_id === form.node_id ? "selected" : ""}>${esc(l.label)}</option>`).join("");
    return `<div class="loc-picker">
      <div class="loc-map-wrap">
        <svg class="loc-map" viewBox="0 0 ${W} ${H}" role="group" aria-label="Synthetic locality map. Select a junction to place the emergency.">
          <rect class="loc-bg" x="0" y="0" width="${W}" height="${H}" rx="18"/>
          <g aria-hidden="true">${links.join("")}</g>
          <g aria-hidden="true">${pin}</g>
          ${nodeEls}
        </svg>
        <span class="loc-map-tag">${icon("map", 12)} Synthetic locality · grid A–E × 0–5</span>
      </div>
      <div class="loc-picker-side">
        <div class="loc-selected">
          <span class="eyebrow">Selected junction</span>
          <strong>${esc(selected ? selected.node_id : "—")}</strong>
          <span>${esc(selected ? selected.label : "Choose a junction")}</span>
        </div>
        <label class="form-field">
          <span class="form-label">Or choose from the list</span>
          <select id="request-node" data-portal-field="node_id" ${state.portal.submitting ? "disabled" : ""}>${options}</select>
        </label>
        <p class="fine">${esc(rf.source_note || "Synthetic locality points on the fixture grid, not real places.")} Click a node or use the list.</p>
      </div>
    </div>`;
  }

  function renderRequestForm() {
    const rf = state.meta.request_form || {};
    const form = portalForm();
    const disabled = state.portal.submitting ? "disabled" : "";
    const types = (rf.emergency_types || []).map((t) => `
      <label class="type-chip ${form.emergency_type === t.id ? "is-selected" : ""}">
        <input type="radio" name="request-emergency-type" value="${esc(t.id)}" data-portal-field="emergency_type" ${form.emergency_type === t.id ? "checked" : ""} ${disabled}>
        <span class="type-chip-icon">${icon(EMERGENCY_ICON[t.id] || "alert", 16)}</span>
        <span>${esc(t.label)}</span>
      </label>`).join("");
    const sevs = (rf.severities || []).map((s) => `
      <label class="sev-chip tone-${SEVERITY_TONE[s.id] || "mint"} ${form.severity === s.id ? "is-selected" : ""}">
        <input type="radio" name="request-severity" value="${esc(s.id)}" data-portal-field="severity" ${form.severity === s.id ? "checked" : ""} ${disabled}>
        <span>${esc(s.label)}</span>
      </label>`).join("");
    const descLen = String(form.description || "").length;
    const err = state.portal.error
      ? `<div class="gate-error" role="alert">${icon("alert", 16)}<div><strong>Request not submitted</strong>${esc(state.portal.error)}</div></div>`
      : "";
    return `<section class="portal-card" aria-label="Request emergency help (simulation only)">
      <div class="portal-card-head">
        <span class="eyebrow">Resident request · simulation only</span>
        <h2>Request emergency help</h2>
        <p>Tell us where and what happened. FloodRoute queues the request for the dispatch team, proposes the lowest-cost route for an available unit, and guides the simulated response step by step.</p>
      </div>
      <form id="request-form" class="portal-form" novalidate>
        <fieldset class="form-step">
          <legend><span class="form-step-num">01</span><span><strong>Where is the emergency?</strong><small>Pick a junction on the synthetic locality map.</small></span></legend>
          ${renderLocalityPicker()}
        </fieldset>
        <fieldset class="form-step">
          <legend><span class="form-step-num">02</span><span><strong>What kind of emergency?</strong><small>Choose the closest category and severity.</small></span></legend>
          <div class="type-grid" role="radiogroup" aria-label="Emergency type">${types}</div>
          <div class="form-row">
            <div class="form-field">
              <span class="form-label" id="sev-label">Severity</span>
              <div class="sev-row" role="radiogroup" aria-labelledby="sev-label">${sevs}</div>
            </div>
            <label class="form-field">
              <span class="form-label">People affected <em>optional</em></span>
              <input id="request-people" type="number" inputmode="numeric" min="1" max="1000" step="1" placeholder="e.g. 4" value="${esc(form.people_affected)}" data-portal-field="people_affected" ${disabled}>
            </label>
          </div>
          <label class="form-field">
            <span class="form-label">What is happening? <em>optional · <span id="request-desc-count">${descLen}</span>/500</em></span>
            <textarea id="request-description" rows="3" maxlength="500" placeholder="Briefly describe what you can see: water depth, trapped people, hazards, access…" data-portal-field="description" ${disabled}>${esc(form.description)}</textarea>
          </label>
        </fieldset>
        <fieldset class="form-step">
          <legend><span class="form-step-num">03</span><span><strong>Your details</strong><small>Optional · kept only in this local simulation session.</small></span></legend>
          <div class="form-row">
            <label class="form-field">
              <span class="form-label">Your name <em>optional</em></span>
              <input id="request-name" type="text" maxlength="80" autocomplete="off" placeholder="e.g. Ama Mensah" value="${esc(form.requester_name)}" data-portal-field="requester_name" ${disabled}>
            </label>
            <label class="form-field">
              <span class="form-label">Callback note <em>optional · simulated</em></span>
              <input id="request-contact" type="text" maxlength="60" autocomplete="off" placeholder="e.g. radio channel 2" value="${esc(form.contact)}" data-portal-field="contact" ${disabled}>
            </label>
          </div>
        </fieldset>
        ${err}
        <button type="submit" class="btn btn-primary portal-submit" ${state.portal.submitting ? "disabled" : ""}>${icon(state.portal.submitting ? "clock" : "send", 17)}<span>${state.portal.submitting ? "Sending to dispatch console…" : "Submit simulated request"}</span></button>
        <p class="fine portal-fine">${icon("lock", 12)} <span>Simulation only — no real emergency service is contacted, no call or SMS is placed, and nothing leaves this computer. Routing method for this request: <strong>${esc(state.method || "P2")}</strong> (change it later in the dispatch console).</span></p>
      </form>
    </section>`;
  }

  function requestTrackerInfo(request) {
    const tracking = request.tracking || {};
    const status = tracking.status || "starting";
    const steps = ["Request received", "Dispatcher review", "Unit dispatched", "Simulated response", "Arrived on scene"];
    let stepIndex = 1;
    let headline = STATUS_LABEL[status] || tracking.status_label || "Request received";
    let tone = tracking.status_tone || "mint";
    if (status === "awaiting_review") {
      stepIndex = 1;
      headline = "With the dispatch team for review";
    } else if (status === "revision_review") {
      stepIndex = 3;
      headline = "Revised route awaiting dispatcher review";
      tone = "amber";
    } else if (status === "en_route") {
      stepIndex = 3;
      headline = "Simulated responder en route";
    } else if (status === "arrived") {
      stepIndex = 4;
      headline = "Simulated responder arrived on scene";
    } else if (status === "rejected") {
      stepIndex = 1;
      headline = "Dispatcher rejected the recommendation — no simulated unit sent";
      tone = "amber";
    } else if (status === "referred") {
      stepIndex = 1;
      headline = "Referred to a human dispatcher for manual review";
      tone = "amber";
    } else if (status === "expired" || status === "error") {
      stepIndex = 0;
      tone = "coral";
    }
    let note;
    switch (status) {
      case "awaiting_review":
        note = "A recommendation is ready in the dispatch console. Nothing moves until a dispatcher confirms, rejects or overrides it.";
        break;
      case "revision_review":
        note = "New closure reports arrived mid-route. The dispatcher is reviewing a revised route before the simulated unit continues.";
        break;
      case "en_route":
        note = "The simulated responder is moving along the route under the simulator. This panel refreshes automatically.";
        break;
      case "arrived":
        note = "The simulated responder reached the incident junction. This is a fixture run; evaluator-only truth appears only in the dispatch console.";
        break;
      case "rejected":
        note = "The dispatcher rejected the proposed route. No simulated unit was sent and no alert draft was created.";
        break;
      case "referred":
        note = "The agent abstained or the simulated trip paused on a referral. A human dispatcher must review the case manually; no alert draft was created.";
        break;
      default:
        note = "This simulation session is no longer available. Submit a new request to run another fixture case.";
    }
    return { status, stepIndex, steps, tone, headline, note, tracking };
  }

  function renderRequestTracker(request, info) {
    const tracking = info.tracking || {};
    const doneAll = info.status === "arrived";
    const stepsHtml = info.steps.map((label, i) => {
      let cls = "is-todo";
      if (doneAll || i < info.stepIndex) cls = "is-done";
      else if (i === info.stepIndex) cls = "is-active";
      return `<li class="tracker-step ${cls}"><span class="tracker-dot" aria-hidden="true">${cls === "is-done" ? "✓" : i + 1}</span><span>${esc(label)}</span></li>`;
    }).join("");
    const route = tracking.route_node_path || [];
    const unitText = tracking.unit_id
      ? `${tracking.unit_id}${info.status === "awaiting_review" || info.status === "revision_review" ? " (proposed)" : ""}`
      : info.status === "rejected"
        ? "No unit sent"
        : info.status === "referred"
          ? "No unit dispatched — referred"
          : "Pending dispatcher decision";
    const routeText = route.length
      ? route.join(" → ")
      : info.status === "rejected"
        ? "No route executed"
        : info.status === "referred"
          ? "No route proposed"
          : "—";
    const travelText = isNum(tracking.travel_time_s) ? seconds(tracking.travel_time_s, 1) : "—";
    return `<section class="portal-card tracker-card tone-${esc(info.tone)}" aria-label="Request tracking">
      <div class="tracker-head">
        <div>
          <span class="eyebrow">Simulated request · ${esc(request.created_at_utc)}</span>
          <h2>${esc(request.request_id)} <span class="status-pill tone-${esc(info.tone)}">${esc(QUEUE_STATUS_SHORT[info.status] || "Queued")}</span></h2>
          <p class="tracker-headline">${esc(info.headline)}</p>
        </div>
        <span class="tracker-icon tone-${esc(SEVERITY_TONE[request.severity] || "amber")}">${icon(EMERGENCY_ICON[request.emergency_type] || "alert", 24)}</span>
      </div>
      <ol class="tracker-steps" aria-label="Simulated request progress">${stepsHtml}</ol>
      <div class="tracker-grid">
        <div><span>Emergency</span><strong>${esc(request.emergency_label)}</strong></div>
        <div><span>Location</span><strong>${esc(request.locality_label)}</strong></div>
        <div><span>Severity</span><strong>${esc(SEVERITY_LABEL[request.severity] || request.severity)}</strong></div>
        <div><span>People affected</span><strong>${request.people_affected === null || request.people_affected === undefined ? "Not stated" : esc(String(request.people_affected))}</strong></div>
        <div><span>Reported by</span><strong>${esc(request.requester_name)}</strong></div>
        <div><span>Unit</span><strong>${esc(unitText)}</strong></div>
        <div><span>Route method</span><strong>${esc(tracking.method || request.method || "P2")}</strong></div>
        <div><span>Travel time</span><strong>${esc(travelText)}</strong></div>
      </div>
      <div class="tracker-route"><span class="eyebrow">Synthetic route</span><div>${esc(routeText)}</div></div>
      <p class="tracker-note">${icon("info", 14)}<span>${esc(info.note)}</span></p>
      <div class="tracker-actions">
        <button type="button" class="btn btn-primary" data-action="open-dispatch-request" data-request="${esc(request.request_id)}">${icon("radio", 16)}<span>Open in dispatch team console</span></button>
        <button type="button" class="btn btn-quiet" data-action="new-request">${icon("send", 14)} Submit another request</button>
      </div>
      <p class="fine">Status is simulated and derived from the fixture engine. No alert was sent and no emergency service was contacted.</p>
    </section>`;
  }

  function renderRecentRequests() {
    const requests = state.queue || [];
    if (!requests.length) return "";
    const activeId = state.portal.activeRequestId;
    const rows = requests.map((req) => {
      const tracking = req.tracking || {};
      const tone = tracking.status_tone || "mint";
      return `<li class="recent-item ${req.request_id === activeId ? "is-active" : ""}">
        <span class="recent-icon tone-${esc(SEVERITY_TONE[req.severity] || "amber")}">${icon(EMERGENCY_ICON[req.emergency_type] || "alert", 16)}</span>
        <div class="recent-copy">
          <strong>${esc(req.request_id)} · ${esc(req.emergency_label)}</strong>
          <span>${esc(req.locality_label)} · ${esc(req.created_at_utc)}</span>
        </div>
        <span class="queue-status tone-${esc(tone)}">${esc(QUEUE_STATUS_SHORT[tracking.status] || "Queued")}</span>
        <div class="recent-actions">
          <button type="button" class="btn btn-quiet" data-action="track-request" data-request="${esc(req.request_id)}">Track</button>
          <button type="button" class="btn btn-quiet" data-action="open-dispatch-request" data-request="${esc(req.request_id)}">Open console</button>
        </div>
      </li>`;
    }).join("");
    return `<section class="portal-card recent-card" aria-label="Requests in this simulation run">
      <div class="panel-head" style="padding-bottom:0">
        <div><span class="eyebrow">Simulation queue</span><h3>Requests in this run</h3></div>
        <span class="chip">${requests.length} total</span>
      </div>
      <ul class="recent-list">${rows}</ul>
    </section>`;
  }

  function renderPortalApp() {
    const active = state.portal.activeRequestId ? findRequest(state.portal.activeRequestId) : null;
    const activeInfo = active ? requestTrackerInfo(active) : null;
    return `<div class="portal-page">
      ${renderTopbar()}
      ${renderRibbon()}
      <main class="portal-main" id="workspace" tabindex="-1">
        <section class="portal-hero" aria-label="How FloodRoute works">
          <span class="eyebrow">Locality emergency request · simulation</span>
          <h1>From a call for help<br><em>to a guided response.</em></h1>
          <p class="portal-lead">A resident reports an emergency in their locality. The request lands with the dispatch team, where the agent proposes the lowest-cost route to the incident and keeps a human in control of every decision.</p>
          <ol class="portal-flow">
            <li><span class="flow-num">1</span><div><strong>Resident reports</strong><span>Pick a junction, describe the emergency and send a simulated request.</span></div></li>
            <li><span class="flow-num">2</span><div><strong>Agent proposes</strong><span>Compare available units and compute the lowest-cost route under B0, B1, P1 or P2.</span></div></li>
            <li><span class="flow-num">3</span><div><strong>Dispatcher decides</strong><span>Confirm, reject or override. No simulated unit moves without a human action.</span></div></li>
            <li><span class="flow-num">4</span><div><strong>Guidance and log</strong><span>Turn-by-turn synthetic guidance, draft alerts, replanning and a full audit trail.</span></div></li>
          </ol>
          <div class="portal-warning">
            <span class="portal-warning-icon">${icon("alert", 18)}</span>
            <div><strong>This is not a real emergency service.</strong><span>FloodRoute is a research simulation on synthetic fixture data. If you need real help, contact your local emergency services directly. This page sends nothing to them.</span></div>
          </div>
          <dl class="portal-facts">
            <div><dt>Data</dt><dd>Synthetic 5×6 fixture grid · no OSM extract, no real Accra roads</dd></div>
            <div><dt>Units</dt><dd>4 fixture responders · 1 marked unavailable</dd></div>
            <div><dt>Alerts</dt><dd>Simulated drafts only · never sent</dd></div>
          </dl>
        </section>
        <div class="portal-side">
          ${active ? renderRequestTracker(active, activeInfo) : renderRequestForm()}
          ${renderRecentRequests()}
        </div>
      </main>
      ${renderFooter()}
      ${renderHelpDialog()}
    </div>`;
  }

  function renderErrorPanel(session) {
    return `<section class="panel gate-panel tone-coral" aria-label="Session error">
      <div class="panel-head"><div><span class="eyebrow">Session</span><h2>Something went wrong</h2></div><span class="phase-chip tone-coral">Error</span></div>
      <div class="gate-body">
        <p class="gate-lead">${esc(session.error || "The local session stopped unexpectedly.")}</p>
        <button type="button" class="btn btn-primary" data-action="new-run"><span>Start a new run</span></button>
      </div>
    </section>`;
  }

  function renderSide(session) {
    let primary = "";
    switch (session.phase) {
      case "awaiting_human": primary = renderInitialGate(session); break;
      case "pending_replan": primary = renderReplanGate(session); break;
      case "traveling": primary = renderTraveling(session); break;
      case "abstain": primary = renderAbstainGate(session); break;
      case "completed": primary = renderOutcome(session); break;
      case "error": primary = renderErrorPanel(session); break;
      default: primary = "";
    }
    return `${primary}${renderAlerts(session)}${renderAudit(session)}`;
  }

  function renderWorkspacePlaceholder() {
    const failed = Boolean(state.gateError);
    return `<section class="panel">
      <div class="panel-head"><div><span class="eyebrow">Synthetic fixture console</span><h2>${failed ? "The simulation session could not start" : "Starting the simulation session…"}</h2></div></div>
      <div class="brief-body">
        ${failed
          ? `<div class="gate-error" role="alert">${icon("alert", 16)}<div><strong>Local session error</strong>${esc(state.gateError)}</div></div>
             <div><button type="button" class="btn btn-primary" style="width:auto" data-action="retry-session" ${state.busy ? "disabled" : ""}>${icon("refresh", 16)}<span>Retry</span></button></div>`
          : `<p class="gate-lead">Preparing the local synthetic fixture graph, units and scenario. This usually takes less than a second.</p>`}
      </div>
    </section>`;
  }

  function renderWorkspace(session) {
    return `${renderCaseHead(session)}${renderMapPanel(session)}${renderGuidance(session)}${renderBrief(session)}${renderEvidence(session)}`;
  }

  function renderShell() {
    const session = state.session;
    return `${renderTopbar()}
      ${renderRibbon()}
      <div class="layout">
        ${renderRail()}
        <main class="workspace" id="workspace" tabindex="-1" aria-label="Case workspace">
          ${session ? renderWorkspace(session) : renderWorkspacePlaceholder()}
        </main>
        <aside class="side" aria-label="Human decision gate, alerts and audit trail">
          ${session ? renderSide(session) : ""}
        </aside>
      </div>
      ${renderFooter()}
      ${renderHelpDialog()}`;
  }

  // ------------------------------------------------------------------
  // Event wiring (delegated so full re-renders stay cheap)
  // ------------------------------------------------------------------

  document.addEventListener("click", (event) => {
    if (!event.target || typeof event.target.closest !== "function") return;
    const target = event.target.closest("[data-action]");
    if (!target) return;
    const action = target.getAttribute("data-action");
    if (action === "choose-scenario") {
      const scenario = target.getAttribute("data-scenario");
      if (scenario && !state.busy) startSession({ scenario, method: state.method || "P2" });
    } else if (action === "choose-method") {
      const method = target.getAttribute("data-method");
      if (method && method !== state.method && !state.busy) startSession(currentSessionPayload(method));
    } else if (action === "new-run" || action === "retry-session") {
      if (!state.busy) {
        const req = state.session && state.session.request;
        startSession(req ? { request_id: req.request_id, method: state.method || "P2" } : { scenario: state.scenarioKey || "normal", method: state.method || "P2" });
      }
    } else if (action === "view-portal") {
      if (state.view !== "portal") setView("portal");
    } else if (action === "view-dispatch") {
      if (state.view !== "dispatch") setView("dispatch");
    } else if (action === "open-request") {
      const requestId = target.getAttribute("data-request");
      if (requestId && !state.busy) openRequest(requestId);
    } else if (action === "open-dispatch-request") {
      const requestId = target.getAttribute("data-request");
      if (requestId && !state.busy) openRequest(requestId);
    } else if (action === "track-request") {
      const requestId = target.getAttribute("data-request");
      if (requestId) {
        state.portal.activeRequestId = requestId;
        state.portal.error = null;
        state.focusSel = '[data-action="open-dispatch-request"][data-request="' + requestId + '"]';
        render();
      }
    } else if (action === "new-request") {
      state.portal.activeRequestId = null;
      state.portal.error = null;
      state.focusSel = "#request-description";
      render();
    } else if (action === "pick-node") {
      const nodeId = target.getAttribute("data-node");
      if (nodeId && !state.portal.submitting) {
        portalForm().node_id = nodeId;
        state.portal.error = null;
        state.focusSel = `[data-action="pick-node"][data-node="${nodeId}"]`;
        render();
      }
    } else if (action === "boot-retry") {
      state.bootError = null;
      boot();
    } else if (action === "tab") {
      const tab = target.getAttribute("data-tab");
      if (tab) {
        state.evidenceTab = tab;
        rerenderWithFocus(`#tab-${tab}`);
      }
    } else if (action === "toggle-audit") {
      state.auditOpen = !state.auditOpen;
      rerenderWithFocus('[data-action="toggle-audit"]');
    } else if (action === "open-help") {
      state.helpOpen = true;
      render();
    } else if (action === "close-help") {
      const dialog = document.getElementById("help-dialog");
      state.helpOpen = false;
      if (dialog) dialog.close();
    }
  });

  document.addEventListener("change", (event) => {
    const target = event.target;
    if (!target) return;
    if (target.name === "decision" && target.getAttribute("data-choice") === "decision") {
      state.selectedAction = target.value;
      state.gateError = null;
      rerenderWithFocus(`input[name="decision"][value="${target.value}"]`);
    } else if (target.id === "override-unit") {
      state.selectedUnit = target.value;
    } else if (target.getAttribute && target.getAttribute("data-portal-field")) {
      const field = target.getAttribute("data-portal-field");
      if (field === "node_id") {
        portalForm().node_id = target.value;
        state.portal.error = null;
        state.focusSel = "#request-node";
        render();
      } else if (field === "emergency_type" || field === "severity") {
        portalForm()[field] = target.value;
        state.portal.error = null;
        state.focusSel = field === "emergency_type"
          ? `input[name="request-emergency-type"][value="${target.value}"]`
          : `input[name="request-severity"][value="${target.value}"]`;
        render();
      }
    }
  });

  document.addEventListener("input", (event) => {
    const target = event.target;
    if (target && target.id === "decision-reason") {
      state.reason = target.value;
      const counter = document.getElementById("char-count");
      if (counter) counter.textContent = `${target.value.length}/400`;
    } else if (target && target.getAttribute && target.getAttribute("data-portal-field")) {
      const field = target.getAttribute("data-portal-field");
      if (field === "description") {
        portalForm().description = target.value;
        const counter = document.getElementById("request-desc-count");
        if (counter) counter.textContent = String(target.value.length);
      } else if (field === "requester_name" || field === "contact" || field === "people_affected") {
        portalForm()[field] = target.value;
      }
    }
  });

  document.addEventListener("submit", (event) => {
    if (event.target && event.target.id === "decision-form") {
      event.preventDefault();
      submitDecision();
    } else if (event.target && event.target.id === "request-form") {
      event.preventDefault();
      submitRequest();
    }
  });

  document.addEventListener("keydown", (event) => {
    const target = event.target;
    if (!target) return;
    if (target.getAttribute && target.getAttribute("data-action") === "pick-node" && (event.key === "Enter" || event.key === " ")) {
      event.preventDefault();
      const nodeId = target.getAttribute("data-node");
      if (nodeId && !state.portal.submitting) {
        portalForm().node_id = nodeId;
        state.portal.error = null;
        state.focusSel = `[data-action="pick-node"][data-node="${nodeId}"]`;
        render();
      }
      return;
    }
    if (!target.classList || !target.classList.contains("tab")) return;
    if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
    const tabs = Array.from(document.querySelectorAll(".tab"));
    const index = tabs.indexOf(target);
    if (index < 0) return;
    const next = tabs[(index + (event.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length];
    event.preventDefault();
    state.evidenceTab = next.getAttribute("data-tab");
    rerenderWithFocus(`#tab-${state.evidenceTab}`);
  });

  window.addEventListener("hashchange", () => {
    if (!state.meta) return;
    const next = (window.location.hash || "").indexOf("dispatch") >= 0 ? "dispatch" : "portal";
    if (next !== state.view) setView(next, { skipHash: true });
  });

  boot();
})();
