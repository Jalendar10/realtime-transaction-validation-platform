const defaults = {
  transaction_id: "TXN20260616A001",
  customer_id: "CUST10245",
  account_id: "ACC99881",
  amount: 845.75,
  currency: "USD",
  merchant_id: "MRC5567",
  merchant_name: "QuickMart Edison",
  merchant_category: "GROCERY",
  shop_address: "173 Oak Tree Rd",
  city: "Edison",
  state: "NJ",
  country: "US",
  pincode: "08820",
  latitude: 40.5187,
  longitude: -74.4121,
  device_id: "DEV-98A2",
  ip_address: "172.16.10.25",
  channel: "POS",
  transaction_time: "2026-06-16T20:45:18Z"
};

const numeric = new Set(["amount", "latitude", "longitude"]);
const fields = document.getElementById("fields");
for (const [key, value] of Object.entries(defaults)) {
  const label = document.createElement("label");
  label.textContent = key;
  const input = document.createElement(key === "channel" ? "select" : "input");
  input.name = key;
  if (key === "channel") {
    ["POS", "WEB", "MOBILE", "ATM", "API"].forEach((v) => {
      const opt = document.createElement("option");
      opt.value = v;
      opt.textContent = v;
      input.appendChild(opt);
    });
  } else {
    input.type = numeric.has(key) ? "number" : "text";
    if (numeric.has(key)) input.step = "any";
  }
  input.value = value;
  label.appendChild(input);
  fields.appendChild(label);
}

document.getElementById("txnForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = {};
  new FormData(event.target).forEach((value, key) => {
    payload[key] = numeric.has(key) ? Number(value) : value;
  });
  document.getElementById("requestPayload").textContent = JSON.stringify(payload, null, 2);
  const started = performance.now();
  const response = await fetch("/v1/transactions/validate", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Idempotency-Key": `ui-${payload.transaction_id}`,
      "X-Correlation-ID": `corr-${Date.now()}`
    },
    body: JSON.stringify(payload)
  });
  const data = await response.json();
  document.getElementById("responsePayload").textContent = JSON.stringify(data, null, 2);
  document.getElementById("riskScore").textContent = data.risk_score ?? "-";
  document.getElementById("latency").textContent = `Latency: ${data.latency_ms ?? Math.round(performance.now() - started)} ms`;
  const badge = document.getElementById("decisionBadge");
  badge.className = `badge ${(data.decision || "neutral").toLowerCase()}`;
  badge.textContent = data.decision || "ERROR";
  const reasons = document.getElementById("reasons");
  reasons.innerHTML = "";
  (data.reason_codes || []).forEach((reason) => {
    const chip = document.createElement("span");
    chip.textContent = reason;
    reasons.appendChild(chip);
  });
});
