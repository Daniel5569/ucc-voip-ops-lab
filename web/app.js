const stages = [
  "Presa in carico",
  "Verifica ordine",
  "Disponibilita apparati",
  "Pianificazione",
  "Sopralluogo",
  "Configurazione",
  "Collaudo",
  "Chiusura tecnica",
  "Chiusura amministrativa",
];

const orders = [
  {
    id: "ORD-2026-0142",
    customer: "Roma Energia S.p.A.",
    crm: "Remedy",
    stage: "Collaudo",
    priority: "high",
    due: "12 Lug 17:00",
    city: "Roma",
    service: "SIP Trunk + UCC seat migration",
    channels: 60,
    extensions: 240,
    did: "+3906123400-+3906123499",
    vlan: 30,
    qos: "DSCP EF 46",
    rtp: "10000-20000",
    sipProxy: "sip.roma-energia.example",
    window: "11 Lug 14:00-17:00",
    devices: { sbc: 2, ip_phone: 35, ata: 4, poe_switch: 1 },
    risk: "watch",
    tasks: [
      ["Ordine validato", "Back office", "done"],
      ["Apparati prenotati", "Magazzino", "done"],
      ["Sopralluogo completato", "Field", "done"],
      ["Configurazione SBC/PBX", "VoIP specialist", "done"],
      ["Collaudo chiamate", "NOC", "active"],
      ["Chiusura tecnica", "PMO", "todo"],
    ],
  },
  {
    id: "ORD-2026-0156",
    customer: "Gruppo Adriatica Retail",
    crm: "Dewa",
    stage: "Pianificazione",
    priority: "medium",
    due: "15 Lug 12:00",
    city: "Pescara",
    service: "Hosted PBX + contact center basic",
    channels: 30,
    extensions: 86,
    did: "+3908522100-+3908522149",
    vlan: 22,
    qos: "DSCP EF 46",
    rtp: "12000-22000",
    sipProxy: "sip.adriatica-retail.example",
    window: "14 Lug 09:00-13:00",
    devices: { sbc: 1, ip_phone: 24, ata: 2, poe_switch: 1 },
    risk: "ok",
    tasks: [
      ["Ordine validato", "Back office", "done"],
      ["Apparati prenotati", "Magazzino", "active"],
      ["Sopralluogo da schedulare", "Field", "todo"],
      ["Configurazione trunk", "VoIP specialist", "todo"],
      ["Collaudo chiamate", "NOC", "todo"],
    ],
  },
  {
    id: "ORD-2026-0168",
    customer: "Sanita Nord Ambulatori",
    crm: "Simple",
    stage: "Verifica ordine",
    priority: "urgent",
    due: "13 Lug 09:00",
    city: "Milano",
    service: "UCC resilient voice breakout",
    channels: 45,
    extensions: 130,
    did: "+3902328800-+3902328879",
    vlan: 42,
    qos: "DSCP EF 46",
    rtp: "10000-20000",
    sipProxy: "sip.sanitanord.example",
    window: "12 Lug 10:00-12:00",
    devices: { sbc: 2, ip_phone: 18, ata: 6, poe_switch: 1 },
    risk: "watch",
    tasks: [
      ["Controllo dati ordine", "Back office", "active"],
      ["Verifica numerazioni", "Carrier", "todo"],
      ["Disponibilita apparati", "Magazzino", "todo"],
      ["Pianificazione sopralluogo", "Field", "todo"],
    ],
  },
];

const inventory = [
  ["Virtual SBC HA license", "sbc", 8, 3, 2],
  ["IP phone standard PoE", "ip_phone", 74, 42, 20],
  ["IP phone executive display", "ip_phone_exec", 16, 9, 6],
  ["ATA 2 FXS", "ata", 18, 11, 5],
  ["Switch 24p PoE voice ready", "poe_switch", 6, 4, 2],
];

const ownerByStage = {
  "Presa in carico": "Back office",
  "Verifica ordine": "Back office",
  "Disponibilita apparati": "Magazzino",
  Pianificazione: "Service delivery",
  Sopralluogo: "Field operations",
  Configurazione: "VoIP specialist",
  Collaudo: "NOC",
  "Chiusura tecnica": "PMO",
  "Chiusura amministrativa": "Amministrazione",
};

const taskLabelByStage = {
  "Presa in carico": "Presa in carico ordine",
  "Verifica ordine": "Controllo dati ordine",
  "Disponibilita apparati": "Disponibilita apparati",
  Pianificazione: "Pianificazione attivita",
  Sopralluogo: "Sopralluogo tecnico",
  Configurazione: "Configurazione SBC/PBX",
  Collaudo: "Collaudo chiamate",
  "Chiusura tecnica": "Chiusura tecnica",
  "Chiusura amministrativa": "Chiusura amministrativa",
};

let selectedId = orders[0].id;
let activeFilter = "all";
let searchTerm = "";
let consoleMode = "idle";
let lastWorkflowAction = "";

const els = {
  board: document.querySelector("#workflowBoard"),
  detail: document.querySelector("#orderDetail"),
  inventory: document.querySelector("#inventoryList"),
  schedule: document.querySelector("#scheduleList"),
  console: document.querySelector("#testConsole"),
  topologyCustomer: document.querySelector("#topologyCustomer"),
  filterLabel: document.querySelector("#filterLabel"),
  openOrders: document.querySelector("#openOrders"),
  openOrdersDelta: document.querySelector("#openOrdersDelta"),
  riskOrders: document.querySelector("#riskOrders"),
  blockedOrders: document.querySelector("#blockedOrders"),
  passedTests: document.querySelector("#passedTests"),
  testStatus: document.querySelector("#testStatus"),
  search: document.querySelector("#searchInput"),
  toast: document.querySelector("#toast"),
  mobileFilter: document.querySelector("#mobileFilter"),
};

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function completion(stage) {
  const index = stages.indexOf(stage);
  return index < 0 ? 0 : Math.round((index / (stages.length - 1)) * 100);
}

function selectedOrder() {
  return orders.find((order) => order.id === selectedId) || orders[0];
}

function orderMatchesFilter(order) {
  if (activeFilter === "risk" && order.risk !== "watch") return false;
  if (activeFilter === "field" && !["Pianificazione", "Sopralluogo"].includes(order.stage)) return false;
  if (activeFilter === "test" && order.stage !== "Collaudo") return false;
  if (!searchTerm) return true;
  const haystack = `${order.id} ${order.customer} ${order.crm} ${order.city} ${order.service}`.toLowerCase();
  return haystack.includes(searchTerm);
}

function renderKpis() {
  const riskCount = orders.filter((order) => order.risk === "watch").length;
  const closedCount = orders.filter((order) => order.stage === "Chiusura amministrativa").length;
  els.openOrders.textContent = orders.length;
  els.openOrdersDelta.textContent = `${orders.length - closedCount} non chiusi`;
  els.riskOrders.textContent = riskCount;
  els.blockedOrders.textContent = orders.filter((order) => order.risk === "late").length;
  els.passedTests.textContent = "6";
}

function taskLedger(order) {
  const currentIndex = stages.indexOf(order.stage);
  return stages.slice(1).map((stage, index) => {
    const stageIndex = index + 1;
    let status = "todo";
    if (stageIndex < currentIndex) status = "done";
    if (stageIndex === currentIndex) status = "active";
    return [taskLabelByStage[stage], ownerByStage[stage], status];
  });
}

function renderBoard() {
  const filtered = orders.filter(orderMatchesFilter);
  els.filterLabel.textContent =
    activeFilter === "all" ? "Tutti gli ordini" : `${filtered.length} risultati`;

  if (filtered.length === 0) {
    els.board.innerHTML = `
      <div class="empty-state">
        <strong>Nessun ordine trovato</strong>
        <span>Modifica ricerca o filtro per tornare al workflow operativo.</span>
      </div>`;
    return;
  }

  els.board.innerHTML = filtered
    .map((order) => {
      const priorityClass = `priority-${order.priority}`;
      return `
        <article class="order-row ${order.id === selectedId ? "selected" : ""}">
          <span class="stage-pill">${escapeHtml(order.stage)}</span>
          <div class="order-main">
            <button type="button" data-select="${escapeHtml(order.id)}" aria-label="Apri ordine ${escapeHtml(order.id)}">
              <span class="order-title">
                <strong>${escapeHtml(order.customer)}</strong>
                <span class="crm-label">${escapeHtml(order.crm)}</span>
              </span>
              <span class="order-meta">
                <span>${escapeHtml(order.id)}</span>
                <span>${escapeHtml(order.city)}</span>
                <span>${order.channels} canali</span>
                <span>SLA ${escapeHtml(order.due)}</span>
              </span>
            </button>
          </div>
          <div>
            <span class="priority-pill ${priorityClass}">${order.priority}</span>
            <div class="progress" aria-label="Avanzamento ${completion(order.stage)}%">
              <span style="width:${completion(order.stage)}%"></span>
            </div>
          </div>
        </article>`;
    })
    .join("");
}

function renderDetail() {
  const order = selectedOrder();
  els.topologyCustomer.textContent = order.customer;
  const ledger = taskLedger(order);
  els.detail.innerHTML = `
    <div class="panel-heading">
      <h2>Dettaglio ordine</h2>
      <span>${escapeHtml(order.id)}</span>
    </div>
    <div class="detail-body">
      <div class="detail-title">
        <div>
          <h2>${escapeHtml(order.customer)}</h2>
          <p>${escapeHtml(order.service)}</p>
        </div>
        <span class="stage-pill">${escapeHtml(order.stage)}</span>
      </div>
      <div class="field-grid">
        <div class="field"><span>CRM</span><strong>${escapeHtml(order.crm)}</strong></div>
        <div class="field"><span>Sede</span><strong>${escapeHtml(order.city)}</strong></div>
        <div class="field"><span>Canali / interni</span><strong>${order.channels} / ${order.extensions}</strong></div>
        <div class="field"><span>Finestra field</span><strong>${escapeHtml(order.window)}</strong></div>
        <div class="field"><span>DID</span><strong>${escapeHtml(order.did)}</strong></div>
        <div class="field"><span>Proxy SIP</span><strong>${escapeHtml(order.sipProxy)}</strong></div>
        <div class="field"><span>VLAN voce</span><strong>${order.vlan}</strong></div>
        <div class="field"><span>QoS / RTP</span><strong>${escapeHtml(order.qos)}, ${escapeHtml(order.rtp)}</strong></div>
      </div>
      <div class="task-list">
        ${ledger
          .map(
            (task) => `
          <div class="task-row">
            <i class="task-dot task-${task[2]}"></i>
            <div><span>${escapeHtml(task[1])}</span><strong>${escapeHtml(task[0])}</strong></div>
            <em>${escapeHtml(task[2])}</em>
          </div>`
          )
          .join("")}
      </div>
    </div>`;
}

function renderInventory() {
  els.inventory.innerHTML = inventory
    .map(([name, category, available, reserved, reorder]) => {
      const used = Math.min(100, Math.round((reserved / (available + reserved)) * 100));
      const lowClass = available <= reorder ? "stock-low" : "";
      return `
        <div class="inventory-item">
          <div class="inventory-top">
            <strong>${escapeHtml(name)}</strong>
            <span>${available} disp. / ${reserved} pren.</span>
          </div>
          <div class="stock-bar ${lowClass}" title="${escapeHtml(category)}">
            <span style="width:${100 - used}%"></span>
          </div>
        </div>`;
    })
    .join("");
}

function renderSchedule() {
  const rows = [
    ["11 Lug", "Roma Energia", "Collaudo finale con NOC e cliente", "watch"],
    ["12 Lug", "Sanita Nord", "Verifica numerazioni e accesso SD-WAN", "watch"],
    ["14 Lug", "Adriatica Retail", "Sopralluogo cablaggio e PoE", "ok"],
    ["15 Lug", "Adriatica Retail", "Configurazione hosted PBX", "ok"],
  ];
  els.schedule.innerHTML = rows
    .map(
      ([date, customer, activity, risk]) => `
      <div class="schedule-row">
        <div class="schedule-time">${escapeHtml(date)}</div>
        <div><strong>${escapeHtml(customer)}</strong><span>${escapeHtml(activity)}</span></div>
        <span class="risk risk-${escapeHtml(risk)}">${escapeHtml(risk)}</span>
      </div>`
    )
    .join("");
}

function configFor(order) {
  const trunk = order.id.toLowerCase().replaceAll("-", "_");
  return `; ${order.id} - ${order.customer}
[trunk_${trunk}]
type=endpoint
context=from-carrier
allow=g711a,g729
aors=trunk_${trunk}
rtp_symmetric=yes
force_rport=yes

[trunk_${trunk}]
type=aor
contact=sip:${order.sipProxy}
qualify_frequency=30

; VLAN ${order.vlan}, ${order.qos}, RTP ${order.rtp}
; DID ${order.did}, channels ${order.channels}`;
}

function runTests(order) {
  return [
    ["PASS", "SIP OPTIONS", "200 OK in 42 ms"],
    ["PASS", "Inbound DID", order.did],
    ["PASS", "Outbound CLI", "trusted CLI accepted"],
    ["PASS", "Codec negotiation", "G.711A, G.729"],
    ["PASS", "RTP quality", "MOS 4.4, loss 0.2%"],
    ["PASS", "Post dial delay", "1.8s"],
  ];
}

function renderConsole(mode = "idle") {
  const order = selectedOrder();
  if (mode === "config") {
    els.testStatus.textContent = "Config pronta";
    els.console.textContent = configFor(order);
    return;
  }
  if (mode === "test") {
    els.testStatus.textContent = "Collaudo passato";
    els.console.textContent = runTests(order)
      .map((row) => `${row[0]}  ${row[1].padEnd(20)} ${row[2]}`)
      .join("\n");
    return;
  }
  if (mode === "advanced") {
    els.testStatus.textContent = "Workflow aggiornato";
    els.console.textContent = `${lastWorkflowAction}

CRM target: ${order.crm}
Nuovo stage: ${order.stage}
Owner operativo: ${ownerByStage[order.stage]}
Prossima evidenza richiesta: ${taskLabelByStage[order.stage]}`;
    return;
  }
  els.testStatus.textContent = "Pronto";
  els.console.textContent = `Selezionato ${order.id}
Cliente: ${order.customer}
Stage: ${order.stage}
CRM: ${order.crm}

Output operativo disponibile:
- configurazione trunk SIP
- esito collaudo chiamate
- evidenza per chiusura tecnica`;
}

function advanceSelectedOrder() {
  const order = selectedOrder();
  const currentIndex = stages.indexOf(order.stage);
  if (currentIndex < stages.length - 1) {
    const previousStage = order.stage;
    order.stage = stages[currentIndex + 1];
    if (order.stage === "Chiusura tecnica" || order.stage === "Chiusura amministrativa") {
      order.risk = "ok";
    }
    lastWorkflowAction = `${order.id}: ${previousStage} -> ${order.stage}`;
    consoleMode = "advanced";
    showToast(lastWorkflowAction);
  } else {
    lastWorkflowAction = `${order.id}: workflow gia chiuso`;
    consoleMode = "advanced";
    showToast(lastWorkflowAction);
  }
  renderAll();
}

function showToast(message) {
  els.toast.textContent = message;
  els.toast.classList.add("visible");
  window.setTimeout(() => els.toast.classList.remove("visible"), 2400);
}

function syncFilterControls() {
  document.querySelectorAll(".segment").forEach((item) => {
    const active = item.dataset.filter === activeFilter;
    item.classList.toggle("active", active);
    item.setAttribute("aria-pressed", String(active));
  });
  els.mobileFilter.value = activeFilter;
}

function bindEvents() {
  document.addEventListener("click", (event) => {
    const selectButton = event.target.closest("[data-select]");
    if (selectButton) {
      selectedId = selectButton.dataset.select;
      consoleMode = "idle";
      renderAll();
    }

    const segment = event.target.closest(".segment");
    if (segment) {
      activeFilter = segment.dataset.filter;
      syncFilterControls();
      renderBoard();
    }

    const navItem = event.target.closest(".nav-item");
    if (navItem) {
      document.querySelectorAll(".nav-item").forEach((item) => item.classList.remove("active"));
      navItem.classList.add("active");
      document.querySelector(`#${navItem.dataset.view}`).scrollIntoView({ behavior: "smooth", block: "start" });
    }
  });

  document.querySelector("#configButton").addEventListener("click", () => {
    consoleMode = "config";
    renderConsole("config");
  });
  document.querySelector("#testButton").addEventListener("click", () => {
    consoleMode = "test";
    renderConsole("test");
  });
  document.querySelector("#activateButton").addEventListener("click", advanceSelectedOrder);
  els.search.addEventListener("input", (event) => {
    searchTerm = event.target.value.trim().toLowerCase();
    renderBoard();
  });
  els.mobileFilter.addEventListener("change", (event) => {
    activeFilter = event.target.value;
    syncFilterControls();
    renderBoard();
  });
}

function renderAll() {
  renderKpis();
  renderBoard();
  renderDetail();
  renderInventory();
  renderSchedule();
  syncFilterControls();
  renderConsole(consoleMode);
}

bindEvents();
renderAll();
