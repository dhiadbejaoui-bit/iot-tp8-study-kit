# 📝 TP8 — MCQs + open questions

Try first, THEN open the answer. Peeking first = you're cooked 💀

**51 MCQs** (most on TP8, a few refreshers from TP1/3/4/5/6/7) + **16 open questions**.

> Want it scored with instant feedback? Use the interactive site (see the README).

## Part A — MCQs

**1. [TP8] What is the main goal of TP8?**

- A) Store telemetry in MongoDB
- B) Expose telemetry and device control through a REST API
- C) Encrypt MQTT with TLS
- D) Train a TinyML model

<details><summary>Show answer</summary>

**B) Expose telemetry and device control through a REST API** — TP8 builds a FastAPI REST API that reads telemetry from MongoDB and sends commands via MQTT.
</details>

**2. [TP8] Why add a REST API when MQTT and MongoDB already work?**

- A) MQTT is too slow
- B) HTTP is the universal web language: any app can use the data without knowing MQTT or MongoDB
- C) MongoDB can't store JSON
- D) To replace the MQTT broker

<details><summary>Show answer</summary>

**B) HTTP is the universal web language: any app can use the data without knowing MQTT or MongoDB** — The API becomes the single entry point for websites, mobile apps and other services.
</details>

**3. [TP8] Which two Python packages run the API itself?**

- A) flask + gunicorn
- B) fastapi + uvicorn
- C) django + daphne
- D) paho + pymongo

<details><summary>Show answer</summary>

**B) fastapi + uvicorn** — FastAPI is the framework, uvicorn is the server: `uvicorn api:app --reload`.
</details>

**4. [TP8] In `uvicorn api:app --reload`, what is `app`?**

- A) The folder name
- B) The FastAPI object created inside api.py
- C) A uvicorn option
- D) The MongoDB database

<details><summary>Show answer</summary>

**B) The FastAPI object created inside api.py** — `api` = module api.py, `app` = the variable `app = FastAPI(...)`.
</details>

**5. [TP8] What does `--reload` do?**

- A) Reloads MongoDB data
- B) Restarts the server automatically when the code changes
- C) Reconnects to MQTT every minute
- D) Clears the cache

<details><summary>Show answer</summary>

**B) Restarts the server automatically when the code changes** — Useful in development only.
</details>

**6. [TP8] Where is the automatic interactive documentation?**

- A) /swagger.json
- B) /api
- C) /docs
- D) /help

<details><summary>Show answer</summary>

**C) /docs** — http://127.0.0.1:8000/docs — Swagger UI, generated without writing any HTML.
</details>

**7. [TP8] Default port of uvicorn?**

- A) 1883
- B) 8000
- C) 8883
- D) 27017

<details><summary>Show answer</summary>

**B) 8000** — 1883 = MQTT, 8883 = MQTT+TLS, 27017 = MongoDB, 8000 = uvicorn.
</details>

**8. [TP8] What is the role of `mongo_repository.py`?**

- A) Define the routes
- B) Be the only place that reads MongoDB (Repository pattern)
- C) Publish MQTT commands
- D) Store configuration

<details><summary>Show answer</summary>

**B) Be the only place that reads MongoDB (Repository pattern)** — The API never manipulates MongoDB directly; it calls TelemetryRepository.
</details>

**9. [TP8] Main benefit of separating the repository from api.py?**

- A) Faster queries
- B) Separation of concerns: cleaner, testable, DB can change without touching routes
- C) MongoDB requires it
- D) It removes the need for indexes

<details><summary>Show answer</summary>

**B) Separation of concerns: cleaner, testable, DB can change without touching routes** — Classic verification question of the TP.
</details>

**10. [TP8] What does `serverSelectionTimeoutMS=5000` mean?**

- A) Queries are cached 5 s
- B) If MongoDB can't be reached, give up after 5 seconds
- C) Max 5000 documents
- D) Reconnect every 5 s

<details><summary>Show answer</summary>

**B) If MongoDB can't be reached, give up after 5 seconds** — Without it, the API could hang a long time when MongoDB is down.
</details>

**11. [TP8] `latest()` uses `find_one(..., sort=[("timestamp", DESCENDING)])`. Why DESCENDING?**

- A) To get the oldest document
- B) To get the most recent document first
- C) To sort by device_id
- D) It's required by find_one

<details><summary>Show answer</summary>

**B) To get the most recent document first** — Descending = newest first, so find_one returns the latest measurement.
</details>

**12. [TP8] `limit = max(1, min(limit, 100))` with limit = 500 gives:**

- A) 500
- B) 1
- C) 100
- D) Error

<details><summary>Show answer</summary>

**C) 100** — min(500,100)=100, max(1,100)=100. This is clamping.
</details>

**13. [TP8] Same formula with limit = 0 gives:**

- A) 0
- B) 1
- C) 100
- D) None

<details><summary>Show answer</summary>

**B) 1** — min(0,100)=0, max(1,0)=1.
</details>

**14. [TP8] Which extra filter does `warnings()` add?**

- A) "state": "FAULT"
- B) "state": "WARNING"
- C) "status.warning": true
- D) temperature > 80

<details><summary>Show answer</summary>

**B) "state": "WARNING"** — It reuses the TP3 state field: `{"device_id": ..., "state": "WARNING"}`.
</details>

**15. [TP8] Which client_id does the API's MQTT publisher use?**

- A) MCH-007
- B) MCH-007-Device
- C) aiot-restapi
- D) terminal_subscriber

<details><summary>Show answer</summary>

**C) aiot-restapi** — It must differ from the device's id, otherwise the broker disconnects one of them.
</details>

**16. [TP8] Why does MQTTCommandPublisher call `loop_start()`?**

- A) To block until a message arrives
- B) To run the MQTT network loop in a background thread without blocking the API
- C) To start the broker
- D) To subscribe to all topics

<details><summary>Show answer</summary>

**B) To run the MQTT network loop in a background thread without blocking the API** — `loop_forever()` (TP7) blocks; `loop_start()` runs in the background.
</details>

**17. [TP8] In `_on_connect`, when is `self.connected` True?**

- A) Always
- B) When rc == 0
- C) When rc == 1
- D) When flags is empty

<details><summary>Show answer</summary>

**B) When rc == 0** — rc 0 = connection accepted.
</details>

**18. [TP8] What does `send_command` do if the broker is not connected?**

- A) Returns None
- B) Raises RuntimeError("Broker MQTT non connecté.")
- C) Retries forever
- D) Stores the command in MongoDB

<details><summary>Show answer</summary>

**B) Raises RuntimeError("Broker MQTT non connecté.")** — The route catches it and answers 503.
</details>

**19. [TP8] Which format looks like a correlation_id made by TP8?**

- A) REQ-1A2B3C4D
- B) CMD-3F9A0B12C4
- C) MCH-007
- D) 550e8400-e29b

<details><summary>Show answer</summary>

**B) CMD-3F9A0B12C4** — `f"CMD-{uuid.uuid4().hex[:10].upper()}"` → CMD + 10 uppercase hex chars. REQ-… was TP5's keyboard publisher.
</details>

**20. [TP8] How is the command topic built for a given device?**

- A) Hard-coded for MCH-007
- B) `command_topic_template.format(device_id=device_id)`
- C) Read from MongoDB
- D) Using the # wildcard

<details><summary>Show answer</summary>

**B) `command_topic_template.format(device_id=device_id)`** — The template contains `{device_id}`, so the same API can command any machine.
</details>

**21. [TP8] Which QoS does TP8 use for commands (MQTT_CONFIG)?**

- A) 0
- B) 1
- C) 2
- D) It depends on the command

<details><summary>Show answer</summary>

**A) 0** — `"qos": 0` → at most once.
</details>

**22. [TP8] In the `lifespan` function, the code BEFORE `yield` runs…**

- A) On every request
- B) Once, at startup
- C) Once, at shutdown
- D) Never

<details><summary>Show answer</summary>

**B) Once, at startup** — Before yield = startup (create repository, ping, create publisher). After yield = shutdown (close).
</details>

**23. [TP8] Why does the API need `serialize(doc)`?**

- A) To compress the data
- B) Because MongoDB's `_id` is an ObjectId, which JSON can't encode → convert to str
- C) To remove the timestamp
- D) To encrypt the document

<details><summary>Show answer</summary>

**B) Because MongoDB's `_id` is an ObjectId, which JSON can't encode → convert to str** — `doc["_id"] = str(doc["_id"])`; returns None if doc is empty.
</details>

**24. [TP8] GET /devices/MCH-042/telemetry/latest and there is no data for MCH-042. Response?**

- A) 200 with null
- B) 400
- C) 404
- D) 503

<details><summary>Show answer</summary>

**C) 404** — `raise HTTPException(404, "Aucune télémétrie pour MCH-042")`.
</details>

**25. [TP8] GET /devices/MCH-007/telemetry?limit=500. Response?**

- A) 200 with 100 records
- B) 200 with 500 records
- C) 422 (validation error)
- D) 400

<details><summary>Show answer</summary>

**C) 422 (validation error)** — `Query(20, ge=1, le=100)` rejects 500 before the code runs: FastAPI answers 422. (The repository clamp is an extra safety.)
</details>

**26. [TP8] In `/devices/{device_id}/telemetry?limit=10`, `limit` is a…**

- A) Path parameter
- B) Query parameter
- C) Request body
- D) Header

<details><summary>Show answer</summary>

**B) Query parameter** — After `?` = query parameter. `{device_id}` = path parameter.
</details>

**27. [TP8] Default value of `limit` if not given?**

- A) 10
- B) 20
- C) 50
- D) 100

<details><summary>Show answer</summary>

**B) 20** — `Query(20, ge=1, le=100)`.
</details>

**28. [TP8] The broker is stopped but MongoDB works. GET /health returns:**

- A) status "healthy"
- B) status "degraded", mongodb "healthy", mqtt "unavailable"
- C) HTTP 503
- D) status "down"

<details><summary>Show answer</summary>

**B) status "degraded", mongodb "healthy", mqtt "unavailable"** — "healthy" only if both are healthy, otherwise "degraded". Verification question of the TP!
</details>

**29. [TP8] POST /devices/MCH-007/commands with body {"command": "RESTART"}. Response?**

- A) 200 accepted
- B) 400 Bad Request
- C) 404
- D) 422

<details><summary>Show answer</summary>

**B) 400 Bad Request** — Only START, STOP, STATUS are allowed → HTTPException(400).
</details>

**30. [TP8] POST with body {"reason": "test"} (no command field). Response?**

- A) 400
- B) 422
- C) 200
- D) 500

<details><summary>Show answer</summary>

**B) 422** — `command: str = Field(...)` is required; Pydantic validation fails → 422 automatically.
</details>

**31. [TP8] POST {"command": " stop "} — is it accepted?**

- A) No, lowercase is refused
- B) Yes: `.upper().strip()` turns it into "STOP"
- C) No, spaces cause 422
- D) Only with reason

<details><summary>Show answer</summary>

**B) Yes: `.upper().strip()` turns it into "STOP"** — The route cleans the input before checking it.
</details>

**32. [TP8] The POST route answers {"status": "accepted", ...}. What does it guarantee?**

- A) The machine has stopped
- B) The command was published on MQTT — NOT that the device executed it
- C) The ACK was received
- D) The command was saved in MongoDB

<details><summary>Show answer</summary>

**B) The command was published on MQTT — NOT that the device executed it** — The real confirmation is the ACK on the …/ack topic (TP5).
</details>

**33. [TP8] Which exception becomes HTTP 503 in the POST route?**

- A) Any exception raised by send_command (ex. broker not connected)
- B) A wrong command name
- C) A missing body
- D) No data in MongoDB

<details><summary>Show answer</summary>

**A) Any exception raised by send_command (ex. broker not connected)** — `except Exception as exc: raise HTTPException(503, str(exc))`.
</details>

**34. [TP8] What is `CommandRequest`?**

- A) A MongoDB collection
- B) A Pydantic BaseModel describing the JSON body (command required, reason optional)
- C) An MQTT topic
- D) A FastAPI middleware

<details><summary>Show answer</summary>

**B) A Pydantic BaseModel describing the JSON body (command required, reason optional)** — Pydantic validates the body automatically.
</details>

**35. [TP8] Why is the command sent with POST and not GET?**

- A) GET can't carry JSON at all
- B) It has a side effect (changes the device); GET must be safe, and can be called automatically by caches/prefetch
- C) POST is faster
- D) FastAPI forbids GET

<details><summary>Show answer</summary>

**B) It has a side effect (changes the device); GET must be safe, and can be called automatically by caches/prefetch** — GET = read without side effect. POST = action that changes something.
</details>

**36. [TP8] History route response shape:**

- A) A plain list
- B) {"device_id", "count", "records": [...]}
- C) {"data": ...}
- D) A single document

<details><summary>Show answer</summary>

**B) {"device_id", "count", "records": [...]}** — `count = len(docs)`, records are serialized.
</details>

**37. [TP8] Which 3 programs must run to test TP8?**

- A) Broker only
- B) TP7 ingestion (mqtt_to_mongodb.py) + TP5 device (device_two_way.py) + uvicorn api:app
- C) TP9 + TP10 + API
- D) MongoDB Compass only

<details><summary>Show answer</summary>

**B) TP7 ingestion (mqtt_to_mongodb.py) + TP5 device (device_two_way.py) + uvicorn api:app** — Plus the Mosquitto broker and MongoDB running in the background.
</details>

**38. [TP8] TP5's device reads `request_id`, TP8 sends `correlation_id`. Consequence?**

- A) The device rejects the command
- B) The device executes it but generates a new random request_id: the ACK can't be matched to the API call
- C) The broker blocks it
- D) Nothing changes

<details><summary>Show answer</summary>

**B) The device executes it but generates a new random request_id: the ACK can't be matched to the API call** — `data.get("request_id", str(uuid.uuid4()))` → fallback id. Fix: same field name on both sides.
</details>

**39. [TP8] Which is NOT in TP8's "towards production" list?**

- A) Rate limiting
- B) Audit logging
- C) Secrets management
- D) Kinesis streaming

<details><summary>Show answer</summary>

**D) Kinesis streaming** — The list: authentication, authorization, TLS, rate limiting, secrets, audit logging.
</details>

**40. [TP7] Name of MongoDB database and collection used in TP7/TP8?**

- A) iot / data
- B) aiot_platform / telemetry
- C) factory / machines
- D) mch007 / readings

<details><summary>Show answer</summary>

**B) aiot_platform / telemetry** — Also `daily_summary` collection for the TP7 aggregates.
</details>

**41. [TP7] Why index the `timestamp` field?**

- A) It's the _id
- B) Queries sort and filter by time (latest, history, last 24h) → much faster
- C) MongoDB requires it
- D) To save disk space

<details><summary>Show answer</summary>

**B) Queries sort and filter by time (latest, history, last 24h) → much faster** — `collection.create_index("timestamp")`.
</details>

**42. [TP7] In an aggregation pipeline, `$group` is like…**

- A) SQL WHERE
- B) SQL GROUP BY
- C) SQL JOIN
- D) SQL ORDER BY

<details><summary>Show answer</summary>

**B) SQL GROUP BY** — `$match` filters (like WHERE), `$group` computes min/max/avg per device.
</details>

**43. [TP7] The ingestion service mqtt_to_mongodb.py…**

- A) Publishes telemetry
- B) Subscribes to the telemetry topic and inserts each message into MongoDB
- C) Serves HTTP
- D) Encrypts data

<details><summary>Show answer</summary>

**B) Subscribes to the telemetry topic and inserts each message into MongoDB** — It decouples the device from the database.
</details>

**44. [TP5] Which commands does the TP5 device support?**

- A) ON, OFF
- B) START, STOP, STATUS
- C) START, STOP, RESET
- D) GET, SET

<details><summary>Show answer</summary>

**B) START, STOP, STATUS** — RESET is only the optional challenge.
</details>

**45. [TP5] In TP5, what does the STATUS command do?**

- A) Stops the machine
- B) Doesn't change the state; just triggers an ACK
- C) Resets the machine
- D) Changes the sampling interval

<details><summary>Show answer</summary>

**B) Doesn't change the state; just triggers an ACK** — START → RUNNING, STOP → STOPPED, STATUS → ACK only.
</details>

**46. [TP5] On which topic does the device answer a command?**

- A) …/telemetry
- B) …/command
- C) …/ack
- D) …/event

<details><summary>Show answer</summary>

**C) …/ack** — ACK with status SUCCESS or REJECTED.
</details>

**47. [TP4] QoS 1 means…**

- A) At most once
- B) At least once (duplicates possible)
- C) Exactly once
- D) No delivery

<details><summary>Show answer</summary>

**B) At least once (duplicates possible)** — QoS 0 at most once · QoS 1 at least once · QoS 2 exactly once.
</details>

**48. [TP4] Two MQTT clients connect with the same client_id. What happens?**

- A) Both work normally
- B) The broker disconnects the older one: they keep kicking each other off
- C) Messages are duplicated
- D) The broker crashes

<details><summary>Show answer</summary>

**B) The broker disconnects the older one: they keep kicking each other off** — Why the API uses "aiot-restapi".
</details>

**49. [TP3] Why are FAULT conditions tested before WARNING in evaluate_state?**

- A) Alphabetical order
- B) So a critical case is never hidden by a less serious one
- C) It's faster
- D) WARNING doesn't exist

<details><summary>Show answer</summary>

**B) So a critical case is never hidden by a less serious one** — Hierarchy of rules.
</details>

**50. [TP6] Authentication vs authorization?**

- A) Same thing
- B) Authentication = who are you; authorization = what you're allowed to do
- C) Authentication = encryption
- D) Authorization = TLS

<details><summary>Show answer</summary>

**B) Authentication = who are you; authorization = what you're allowed to do** — In MQTT: password_file (authN), aclfile (authZ), TLS on 8883 (encryption).
</details>

**51. [TP1] MQTT wildcard `+` matches…**

- A) All sub-levels
- B) Exactly one level
- C) Only numbers
- D) Nothing

<details><summary>Show answer</summary>

**B) Exactly one level** — `#` = all levels below, only at the end of the topic.
</details>

## Part B — Open questions (exam style)

**1. Draw/describe the TP8 architecture and the role of each component.**

<details><summary>Model answer</summary>

Client (browser, mobile app, Swagger) → HTTP → FastAPI API. The API READS telemetry from MongoDB (filled by TP7's ingestion service that listens to MQTT) through TelemetryRepository, and SENDS commands to the device by publishing on the MQTT command topic via MQTTCommandPublisher. The device (TP5) executes and answers on the ack topic.
</details>

**2. Why separate mongo_repository.py from api.py instead of writing MongoDB queries in the routes?**

<details><summary>Model answer</summary>

Separation of concerns (Repository pattern): routes handle HTTP, the repository handles data access. Code is cleaner and reusable, easy to test (we can fake the repository), and we can change the database or the queries without touching the routes.
</details>

**3. Why is the command sent with POST rather than GET?**

<details><summary>Model answer</summary>

Because it has a side effect: it changes the state of the device. GET must be safe/read-only; browsers, caches, crawlers or link previews can call GET automatically or repeat it, which could stop the machine by accident.
</details>

**4. What does GET /health return if the MQTT broker is stopped but MongoDB works? Explain.**

<details><summary>Model answer</summary>

{"status": "degraded", "services": {"mongodb": "healthy", "mqtt": "unavailable"}}. Mongo ping succeeds → healthy; publisher.connected is False → unavailable; the global status is "healthy" only if both are healthy, otherwise "degraded".
</details>

**5. Explain the lifespan function. Why not connect to MongoDB inside each route?**

<details><summary>Model answer</summary>

lifespan is an async context manager: code before yield runs once at startup (create TelemetryRepository, ping, create MQTTCommandPublisher); code after yield runs once at shutdown (close both). Connecting on every request would be slow and waste connections; here they are created once and reused.
</details>

**6. Why is serialize() needed? What does it do?**

<details><summary>Model answer</summary>

MongoDB adds an _id of type ObjectId, which is not JSON serializable. serialize() returns None for an empty doc; otherwise copies it to a dict and converts _id to a string with str().
</details>

**7. Explain `limit: int = Query(20, ge=1, le=100)` and `limit = max(1, min(limit, 100))`. Aren't they redundant?**

<details><summary>Model answer</summary>

Query(...) declares a query parameter with default 20, ≥ 1 and ≤ 100; FastAPI validates it automatically and returns 422 otherwise. The repository clamp forces the value between 1 and 100. It's defense in depth: the repository stays safe even if called from another place than the API.
</details>

**8. List the HTTP status codes the API can return and when.**

<details><summary>Model answer</summary>

200 OK (normal). 400 unknown command. 404 no telemetry for the device (latest). 422 validation error from FastAPI/Pydantic (bad limit, missing command). 503 the MQTT publish failed / broker not connected.
</details>

**9. The API answers {"status": "accepted"}. Is the machine stopped? How can we know for sure?**

<details><summary>Model answer</summary>

No. accepted only means the command was published on MQTT. The device may be offline (QoS 0, message may be lost). The confirmation is the ACK published by the device on …/ack (SUCCESS/REJECTED) with the matching id. An improvement: the API subscribes to the ack topic, or stores ACKs in MongoDB and exposes them.
</details>

**10. Why does MQTTCommandPublisher use client_id "aiot-restapi" and loop_start()?**

<details><summary>Model answer</summary>

A unique client_id is mandatory: if it were MCH-007 the broker would disconnect the device (same id). loop_start() runs the Paho network loop in a background thread so the API can keep handling HTTP requests (loop_forever would block).
</details>

**11. How does the API send a command to a machine other than MCH-007?**

<details><summary>Model answer</summary>

The topic is a template: factory/production-line-2/machine/{device_id}/command. send_command fills it with .format(device_id=device_id) using the path parameter of the URL, e.g. POST /devices/MCH-042/commands.
</details>

**12. Find the inconsistency between TP5's device and TP8's API in the command payload, and propose a fix.**

<details><summary>Model answer</summary>

TP5's on_message reads data.get("request_id", uuid4()) but TP8 sends "correlation_id". The device creates a random request_id, so the ACK cannot be matched with the API call. Fix: send "request_id" from the API (or both fields), or make the device read correlation_id too.
</details>

**13. Write the route that returns the last 5 WARNING events of MCH-007 and give the URL.**

<details><summary>Model answer</summary>

GET /devices/MCH-007/events/warnings?limit=5 → warning_events(device_id, limit) → repository.warnings(device_id, 5) → find({device_id, state: "WARNING"}).sort(timestamp, DESCENDING).limit(5); response {device_id, count, records}.
</details>

**14. What would you add to make this API production-ready?**

<details><summary>Model answer</summary>

Authentication (API keys/JWT), authorization (who can send commands), TLS/HTTPS, rate limiting, secrets management (no passwords in config.py), audit logging of every command; also MQTT security from TP6 (TLS 8883, password, ACL) and QoS 1 for commands.
</details>

**15. Give the curl command to stop MCH-007 with reason "maintenance".**

<details><summary>Model answer</summary>

curl -X POST http://127.0.0.1:8000/devices/MCH-007/commands -H "Content-Type: application/json" -d '{"command": "STOP", "reason": "maintenance"}'
</details>

**16. Add a route GET /devices/{device_id}/telemetry/count returning the number of documents. Which files do you modify?**

<details><summary>Model answer</summary>

mongo_repository.py: def count(self, device_id): return self.collection.count_documents({"device_id": device_id}). api.py: @app.get("/devices/{device_id}/telemetry/count") def count(device_id: str): return {"device_id": device_id, "count": repository.count(device_id)}. The route never touches MongoDB directly.
</details>
