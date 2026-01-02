const ws = new WebSocket("ws://127.0.0.1:8000/ws"); // или wss://твой_сервер/ws
const grid = document.getElementById("grid");

ws.onmessage = e => {
    const msg = JSON.parse(e.data);

    if (msg.type === "init") {
        grid.innerHTML = "";
        msg.data.forEach(draw);
    }
    if (msg.type === "add") draw(msg.item);
    if (msg.type === "delete") document.getElementById(msg.id)?.remove();
    if (msg.type === "edit") {
        const card = document.getElementById(msg.id);
        if (card) {
            card.dataset.text = msg.text;
            card.querySelector("p").innerText = msg.text;
        }
    }
};

function add() {
    const t = document.getElementById("inputText");
    if (!t.value) return;

    ws.send(JSON.stringify({ type: "add", text: t.value }));
    t.value = "";
}

function draw(item) {
    const d = document.createElement("div");
    d.className = "card";
    d.id = item.id;
    d.dataset.text = item.text;

    d.innerHTML = `
        <p>${item.text}</p>
        <div class="buttons">
            <button onclick="edit('${item.id}')">✏️</button>
            <button onclick="del('${item.id}')">❌</button>
            ${MODE === "output" ? `<button onclick="obs('${item.id}')">🎬</button>` : ""}
        </div>
    `;
    grid.appendChild(d);
}

function edit(id) {
    const card = document.getElementById(id);
    const oldText = card.dataset.text;

    const newText = prompt("Новый текст:", oldText);
    if (!newText) return;

    ws.send(JSON.stringify({ type: "edit", id, text: newText }));
}

function del(id) {
    ws.send(JSON.stringify({ type: "delete", id }));
}

function obs(id) {
    const card = document.getElementById(id);
    const text = card.dataset.text;

    // 1️⃣ WebSocket всем
    ws.send(JSON.stringify({ type: "obs", text }));

    // 2️⃣ OBS напрямую
    sendToOBS(text);
}
