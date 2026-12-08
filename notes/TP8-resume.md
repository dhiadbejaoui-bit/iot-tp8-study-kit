# 📘 TP8 — Expose the device with a REST API (FastAPI) — the easy résumé

> Course: *IoT Appli et Plates-formes* — ISIMa, LCS3-GLSI (Dr. Ahmed Bannour), 2026-2027.
> The exam is about TP8, but TP8 is built **on top of** TP3, TP4, TP5 and TP7. So part 0 is a quick refresher of what you MUST know from them. Skip it and you're cooked 💀🙏

---

## 🗺️ The big picture in one line

```
TP2/TP3 device  →  TP4 MQTT broker  →  TP7 MongoDB  →  TP8 REST API  →  any app (web, mobile…)
                         ↑                                   |
                         └────── TP5 commands (via MQTT) ←───┘
```

TP8 = we put a **door** (the REST API) in front of everything, so any app can **read the data** and **control the machine** without knowing MQTT or MongoDB. That's the whole vibe fr.

---

## 0. 🔁 What you must remember from the previous TPs

### From TP3 — the machine states
| State | When |
|---|---|
| `RUNNING` | normal operation |
| `WARNING` | a value is getting close to a limit (ex. temperature ≥ 80 °C, vibration ≥ 3.2, pressure ≤ 4.5) |
| `FAULT` | critical (ex. temperature ≥ 88 °C, pressure ≤ 4.0) |
| `STOPPED` | stopped (in TP5, by a `STOP` command) |

- FAULT rules are tested **before** WARNING rules, so a critical case is never hidden.
- Each telemetry message has a `"state"` field. ➜ **TP8's `/events/warnings` route searches documents where `state == "WARNING"`.**

### From TP4 — MQTT basics
- **MQTT** = a light "publish / subscribe" messaging system. Devices **publish** messages on a **topic**; the **broker** (Mosquitto, port **1883**) sends them to everyone **subscribed**.
- **Topic** = an address like a folder path: `factory/production-line-2/machine/MCH-007/telemetry`
- Wildcards (TP1): `+` = exactly one level, `#` = all levels below (only at the end).
- **QoS** (Quality of Service = how sure we are the message arrives):
  - QoS 0 = at most once (fire and forget, may be lost)
  - QoS 1 = at least once (may arrive twice)
  - QoS 2 = exactly once (slowest)
- `client_id` must be **unique**: two clients with the same id kick each other off the broker.
- Library: **Paho MQTT** → `mqtt.Client(client_id=...)`, `connect()`, `publish()`, `subscribe()`, `loop_start()`.

### From TP5 — commands + ACK (two-way communication)
| Topic | Direction | Role |
|---|---|---|
| `.../MCH-007/telemetry` | device → broker | measurements |
| `.../MCH-007/command` | app → device | orders (START / STOP / STATUS) |
| `.../MCH-007/ack` | device → app | acknowledgement (accusé de réception) |

- The device **subscribes** to `command` in `on_connect()`.
- `on_message()` = **validate first, act after**: invalid JSON → `REJECTED`; unknown command → `REJECTED`; otherwise change state and send `SUCCESS`.
- Supported commands: `START` (→ RUNNING), `STOP` (→ STOPPED), `STATUS` (changes nothing, just answers with an ACK).
- The ACK carries the same `request_id` as the command → the app knows which command was answered.

### From TP6 — security (TP8 says "we skipped it on purpose")
- 3 pillars: **authentication** (who are you? username/password, certificates), **encryption** (TLS, port **8883**), **authorization** (what are you allowed to do? → ACL).
- TP8's "towards production" box talks about the same ideas for the API.

### From TP7 — MongoDB
- Database `aiot_platform`, collection `telemetry`, port **27017**, Python library **PyMongo**.
- 1 **document** = 1 telemetry message (JSON-like, flexible schema).
- Index on `timestamp` → fast "latest / sorted by time" queries.
- `mqtt_to_mongodb.py` = **ingestion service**: subscribes to the telemetry topic and does `insert_one()` for each message. It **decouples** the device from the database.
- Every document gets an `_id` of type **ObjectId** ➜ this is why TP8 needs `serialize()`.
- Aggregation pipeline: `$match` (filter) + `$group` (min / max / avg, like SQL `GROUP BY`).

---

## 1. 🤔 Why a REST API?

Before TP8, only apps that "speak MQTT" or that query MongoDB directly can use the data.

A **REST API** = a set of web addresses (URLs) that answer with JSON over **HTTP**. HTTP is the universal language of the web: a website, a mobile app or another service can all use it.

➜ The API becomes the **single entry point** (point d'entrée unique):
- it **reads** telemetry from **MongoDB** (filled by TP7),
- it **sends commands** to the device through **MQTT** (like TP5).

**FastAPI** = a Python framework to build APIs fast. **uvicorn** = the server that runs it.

Install: `pip install fastapi uvicorn pymongo paho-mqtt`

---

## 2. 📁 The 4 files of TP8

| File | Job (simple words) |
|---|---|
| `config.py` | all the settings in one place (4 dictionaries) |
| `mongo_repository.py` | the **only** file that talks to MongoDB (reading) |
| `mqtt_commands.py` | the **only** file that sends MQTT commands |
| `api.py` | the FastAPI app: routes (URLs) |

### 2.1 `config.py`
```python
DEVICE_CONFIG  = {"device_id": "MCH-007"}
MQTT_CONFIG    = {"broker_host": "localhost", "broker_port": 1883, "keepalive": 60,
                  "command_topic_template": "factory/production-line-2/machine/{device_id}/command",
                  "qos": 0}
MONGODB_CONFIG = {"uri": "mongodb://localhost:27017", "database": "aiot_platform", "collection": "telemetry"}
API_CONFIG     = {"title": "Enterprise AIoT Device API", "version": "1.0.0"}
```
- `{device_id}` is a **placeholder**: `.format(device_id="MCH-007")` fills it → the same API can command **any** machine.
- Commands are sent with **QoS 0** here.

### 2.2 `mongo_repository.py` — the Repository pattern
**Repository** = a class that hides the database. The API asks "give me the latest data", and doesn't care how MongoDB does it. Separation of concerns = clean code, easy to test, easy to change DB later.

```python
class TelemetryRepository:
    def __init__(self):
        self.client = MongoClient(MONGODB_CONFIG["uri"], serverSelectionTimeoutMS=5000)
        self.collection = self.client[...database][...collection]
    def ping(self):      self.client.admin.command("ping")
    def latest(self, device_id):
        return self.collection.find_one({"device_id": device_id}, sort=[("timestamp", DESCENDING)])
    def history(self, device_id, limit=20):
        limit = max(1, min(limit, 100))
        return list(self.collection.find({"device_id": device_id}).sort("timestamp", DESCENDING).limit(limit))
    def warnings(self, device_id, limit=20):
        limit = max(1, min(limit, 100))
        return list(self.collection.find({"device_id": device_id, "state": "WARNING"})
                    .sort("timestamp", DESCENDING).limit(limit))
    def close(self):     self.client.close()
```
Key points:
- `serverSelectionTimeoutMS=5000` → if MongoDB is down, give up after **5 seconds** instead of waiting forever.
- `ping()` → checks that MongoDB is alive (used by `/health` and at startup).
- `latest()` → `find_one` + sort by `timestamp` **DESCENDING** (newest first) = the most recent document. Returns `None` if nothing.
- `history()` → newest first, at most `limit` docs.
- `max(1, min(limit, 100))` = **clamp**: forces limit between 1 and 100 (protection against `limit=1000000`).
- `warnings()` → same as history but adds the filter `"state": "WARNING"` (TP3 states!).

### 2.3 `mqtt_commands.py` — `MQTTCommandPublisher`
```python
class MQTTCommandPublisher:
    def __init__(self):
        self.connected = False
        self.client = mqtt.Client(client_id="aiot-restapi")
        self.client.on_connect = self._on_connect
        self.client.connect(host, port, keepalive)
        self.client.loop_start()
    def _on_connect(self, client, userdata, flags, rc):
        self.connected = (rc == 0)
    def send_command(self, device_id, command, reason=None):
        if not self.connected: raise RuntimeError("Broker MQTT non connecté.")
        correlation_id = f"CMD-{uuid.uuid4().hex[:10].upper()}"
        payload = {"command": command.upper(), "correlation_id": correlation_id}
        if reason: payload["reason"] = reason
        topic = MQTT_CONFIG["command_topic_template"].format(device_id=device_id)
        self.client.publish(topic, json.dumps(payload), qos=MQTT_CONFIG["qos"])
        return {"topic": topic, "correlation_id": correlation_id, "command": command.upper()}
    def close(self):
        self.client.loop_stop(); self.client.disconnect()
```
Key points:
- `client_id="aiot-restapi"` → its **own** id, different from the device (`MCH-007`). Same id = they'd kick each other out.
- `loop_start()` → runs the MQTT network loop in a **background thread**, so the API isn't blocked. (Compare TP7 `loop_forever()` which **blocks**.)
- `_on_connect`: `rc == 0` means connection OK → `connected = True`.
- `correlation_id` like `CMD-3F9A0B12C4` → a unique id to **follow** (trace) a command.
- Same idea as TP5's `command_publisher.py`, but triggered by an **HTTP call** instead of the keyboard.

> ⚠️ **Sneaky detail (bonus points):** TP5's device reads `request_id` from the command, but TP8's API sends `correlation_id`. So the device doesn't find `request_id` and makes a new random one with `uuid4()` → the ACK won't carry the API's id. Easy fix: send the id under the name the device expects (`request_id`), or make the device read both. Spotting this = big brain 🧠

### 2.4 `api.py` — the FastAPI app

**a) `lifespan` — start & stop**
```python
@asynccontextmanager
async def lifespan(app):
    global repository, command_publisher
    repository = TelemetryRepository(); repository.ping()
    command_publisher = MQTTCommandPublisher()
    yield                       # ← the API is running here
    command_publisher.close(); repository.close()
app = FastAPI(title=..., version=..., lifespan=lifespan)
```
- Code **before** `yield` = runs once at **startup** (connect to MongoDB + MQTT).
- Code **after** `yield` = runs once at **shutdown** (close connections cleanly).
- Connections are created **once**, not on every request (that would be slow af).

**b) `serialize(doc)`**
MongoDB's `_id` is an **ObjectId**, which JSON doesn't understand → we convert it with `str()`. Returns `None` if the doc is empty.

**c) The routes**

| Method | URL | What it does | Errors |
|---|---|---|---|
| GET | `/health` | is MongoDB OK? is MQTT OK? | — (always answers, says "degraded") |
| GET | `/devices/{device_id}/telemetry/latest` | last measurement | **404** if no data |
| GET | `/devices/{device_id}/telemetry?limit=10` | recent history | **422** if limit < 1 or > 100 |
| GET | `/devices/{device_id}/events/warnings` | only WARNING docs | **422** if bad limit |
| POST | `/devices/{device_id}/commands` | send START/STOP/STATUS | **400** bad command, **503** broker down |

Vocabulary:
- `{device_id}` = **path parameter** (part of the URL path).
- `?limit=10` = **query parameter** (after the `?`). `Query(20, ge=1, le=100)` → default 20, ge = "greater or equal" 1, le = "less or equal" 100. FastAPI checks it **automatically** and answers **422** if wrong.
- History/warnings answer `{"device_id", "count", "records": [...]}`.

**d) `/health` logic**
```python
mongo = "healthy" if ping works else "unavailable"
mqtt  = "healthy" if command_publisher and command_publisher.connected else "unavailable"
status = "healthy" if mongo == mqtt == "healthy" else "degraded"
```
➜ **Exam classic:** broker stopped, MongoDB OK →
`{"status": "degraded", "services": {"mongodb": "healthy", "mqtt": "unavailable"}}`

> 🧠 Big-brain detail: the code has no `on_disconnect` callback, so `connected` never goes back to `False`. If the broker dies **after** the API started, `/health` would still say `healthy` and POST would still say `accepted`. If it is down **before** start, the API doesn't start at all. Give the expected answer (`degraded` / `503`), then mention this as a remark. Fix: an `on_disconnect` that sets `connected = False`.

**e) POST `/commands` + Pydantic**
```python
class CommandRequest(BaseModel):
    command: str = Field(..., description="START, STOP ou STATUS")   # ... = required
    reason: Optional[str] = None                                     # optional

@app.post("/devices/{device_id}/commands")
def send_command(device_id: str, request: CommandRequest):
    command = request.command.upper().strip()
    if command not in {"START", "STOP", "STATUS"}: raise HTTPException(400, ...)
    try:    result = command_publisher.send_command(device_id, command, request.reason)
    except Exception as exc: raise HTTPException(503, str(exc))
    return {"status": "accepted", "message": "Commande publiée sur MQTT.", **result}
```
- **Pydantic** `BaseModel` = describes the JSON body; FastAPI validates it (missing `command` → **422**).
- `.upper().strip()` → `" stop "` becomes `"STOP"`.
- **Validate before acting** (same rule as TP5).
- `"accepted"` = "I **published** it on MQTT", **NOT** "the machine executed it". The real confirmation is the **ACK** on the `ack` topic (TP5). Don't mix those up, that's a trap 🪤
- `**result` = unpacks the dict (adds topic, correlation_id, command into the response).

---

## 3. 🌐 HTTP cheat sheet

**GET vs POST** (the TP's simple rule)
- **GET** = *look* at data, **no side effect** (history, latest, warnings). Can be cached, bookmarked, re-sent safely.
- **POST** = *do* something that **changes** stuff on the device (send a command).
- Why not GET for a command? A browser, a cache or a link preview may call GET by itself → the machine could stop by accident. Ain't no way 😭

**Status codes**
| Code | Meaning | In TP8 |
|---|---|---|
| 200 | OK | normal answer |
| 400 | Bad Request (your request is wrong) | command not START/STOP/STATUS |
| 404 | Not Found | no telemetry for this device |
| 422 | Unprocessable Entity (validation failed) | auto by FastAPI: bad `limit`, missing `command` |
| 503 | Service Unavailable (a dependency is down) | MQTT broker not connected |

---

## 4. ▶️ How to run & test

3 terminals:
1. `python mqtt_to_mongodb.py` (TP7 ingestion)
2. `python device_two_way.py` (TP5 device)
3. `uvicorn api:app --reload` (the API) — `api` = file `api.py`, `app` = the FastAPI object, `--reload` = restart when code changes.

Then open **http://127.0.0.1:8000/docs** → **Swagger UI**, an interactive doc generated **automatically** (no HTML to write). Port **8000** is uvicorn's default.

Test scenario:
1. `GET /health` → both "healthy"
2. `GET /devices/MCH-007/telemetry/latest`
3. `GET /devices/MCH-007/telemetry?limit=10`
4. `GET /devices/MCH-007/events/warnings`
5. `POST /devices/MCH-007/commands` body `{"command": "STOP", "reason": "Test maintenance"}`
6. `POST` START → watch terminal 2 change state.

Same thing with curl:
```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/devices/MCH-007/commands \
     -H "Content-Type: application/json" -d '{"command":"STOP","reason":"Test maintenance"}'
```

---

## 5. 🏭 Towards production (skipped in the TP on purpose)
authentication · authorization · TLS (HTTPS) · rate limiting (limit requests per client) · secrets management (no passwords in code) · audit logging (who did what, when).

---

## 6. ✅ Answers to the TP's verification questions

1. **Why separate `mongo_repository.py` from `api.py`?** Separation of concerns: routes handle HTTP, the repository handles the DB. Cleaner, reusable, easy to test (fake repository), and we can change the database without touching the routes.
2. **Why POST and not GET for the command?** The command has a side effect (changes the machine state). GET must be safe (read-only) and may be repeated/cached/pre-fetched automatically.
3. **`/health` with broker down but MongoDB up?** `{"status": "degraded", "services": {"mongodb": "healthy", "mqtt": "unavailable"}}`.

---

## 7. 🧠 Last-minute memory list (no cap, learn these)
- Ports: MQTT **1883**, MQTT+TLS **8883**, MongoDB **27017**, uvicorn **8000**
- Swagger: **/docs**
- Launch: `uvicorn api:app --reload`
- Limit: default **20**, between **1** and **100**
- Timeout Mongo: **5000 ms**
- API's MQTT client_id: **aiot-restapi** · command QoS: **0**
- Command id format: `CMD-` + 10 hex chars (uppercase)
- Commands allowed: **START, STOP, STATUS**
- `/health` → `healthy` only if **both** OK, else `degraded`
- `latest` 404 · bad command 400 · bad limit 422 · broker down 503
- `serialize` = ObjectId → str
- `lifespan` = before `yield` startup, after `yield` shutdown
- `loop_start()` = background thread, non-blocking
