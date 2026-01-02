from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import json, uuid

# OBS
from obswebsocket import obsws, requests as obs_requests

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

FILE = "messages.json"

OBS_HOST = "localhost"
OBS_PORT = 4455
OBS_PASSWORD = "123456"
OBS_SOURCE = "Text_site"

# ----------------------
# Функции загрузки и сохранения текстов
# ----------------------
def load():
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ----------------------
# Отправка текста в OBS
# ----------------------
def send_to_obs(text):
    ws = obsws(OBS_HOST, OBS_PORT, OBS_PASSWORD)
    ws.connect()
    ws.call(
        obs_requests.SetInputSettings(
            inputName=OBS_SOURCE,
            inputSettings={"text": text},
            overlay=True
        )
    )
    ws.disconnect()

# ----------------------
# WebSocket менеджер
# ----------------------
class WSManager:
    def __init__(self):
        self.connections = []

    async def connect(self, ws):
        await ws.accept()
        self.connections.append(ws)

    def disconnect(self, ws):
        self.connections.remove(ws)

    async def send_all(self, data):
        for ws in self.connections:
            await ws.send_json(data)

manager = WSManager()

# ----------------------
# Страницы
# ----------------------
@app.get("/input", response_class=HTMLResponse)
def input_page(request: Request):
    return templates.TemplateResponse("input.html", {"request": request})

@app.get("/output", response_class=HTMLResponse)
def output_page(request: Request):
    return templates.TemplateResponse("output.html", {"request": request})

# ----------------------
# WebSocket
# ----------------------
@app.websocket("/ws")
async def ws(ws: WebSocket):
    await manager.connect(ws)
    await ws.send_json({"type": "init", "data": load()})

    try:
        while True:
            msg = await ws.receive_json()
            data = load()

            if msg["type"] == "add":
                item = {"id": str(uuid.uuid4()), "text": msg["text"]}
                data.append(item)
                save(data)
                await manager.send_all({"type": "add", "item": item})

            if msg["type"] == "edit":
                for m in data:
                    if m["id"] == msg["id"]:
                        m["text"] = msg["text"]
                save(data)
                await manager.send_all({"type": "edit", "id": msg["id"], "text": msg["text"]})

            if msg["type"] == "delete":
                data = [m for m in data if m["id"] != msg["id"]]
                save(data)
                await manager.send_all({"type": "delete", "id": msg["id"]})

            if msg["type"] == "obs":
                send_to_obs(msg["text"])

    except WebSocketDisconnect:
        manager.disconnect(ws)
