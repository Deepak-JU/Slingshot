const riskScoreEl = document.getElementById("riskScore");
const threatTypeEl = document.getElementById("threatType");
const explanationEl = document.getElementById("explanation");
const actionEl = document.getElementById("action");
const flagsEl = document.getElementById("flags");
const telemetryFeedEl = document.getElementById("telemetryFeed");

const wsProtocol = window.location.protocol === "https:" ? "wss" : "ws";
const ws = new WebSocket(`${wsProtocol}://${window.location.host}/ws/telemetry`);

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);

    riskScoreEl.textContent = data.risk_score;
    threatTypeEl.textContent = data.threat_type;
    explanationEl.textContent = data.explanation;
    actionEl.textContent = data.recommended_action;

    flagsEl.innerHTML = "";
    data.zero_trust_flags.forEach(flag => {
        const li = document.createElement("li");
        li.textContent = flag;
        flagsEl.appendChild(li);
    });

    if (data.risk_score > 70) {
        riskScoreEl.classList.add("high-risk");
    } else {
        riskScoreEl.classList.remove("high-risk");
    }
};

ws.onopen = function() {
    console.log("Connected to Thanatos Telemetry Stream");
};

ws.onerror = function(error) {
    console.error("WebSocket error:", error);
};

ws.onclose = function() {
    console.log("WebSocket closed");
};

// Simulated Telemetry for Demo Mode
function sendDemoTelemetry() {
    const demoData = {
        cpu_usage: Math.random() * 100,
        memory_usage: Math.random() * 100,
        running_processes: Array.from({length: Math.floor(Math.random()*250)}, (_, i) => `process_${i}`),
        network_activity: { outbound_kb: Math.random() * 1000 },
        device_id: "demo-device",
        location: "Unknown",
        login_time: new Date().toISOString()
    };

    telemetryFeedEl.textContent = JSON.stringify(demoData, null, 2);

    ws.send(JSON.stringify(demoData));
}

setInterval(sendDemoTelemetry, 5000);