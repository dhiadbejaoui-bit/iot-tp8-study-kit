# One video. scenes = list of dict(title, diagram, vibe, steps=[(bullet, narration)])
CH = {}
CH[8] = dict(
    name="TP8", title="Expose the device with a REST API (FastAPI)",
    subtitle="MongoDB for reading · MQTT for commands · one API for everyone",
    scenes=[
        dict(title="The big picture", diagram="big_picture", vibe="TP8 = the front door of the whole system", steps=[
            ("TP2/TP3: the device makes telemetry", "Hey! This video is all about TP8, the REST API. But TP8 sits on top of the previous labs, so first, the big picture. In TP2 and TP3, we built a fake machine in Python, called M C H zero zero seven, that produces measurements: temperature, vibration, pressure and energy."),
            ("TP4/TP5: MQTT carries data and commands", "In TP4 and TP5, the machine talks through an MQTT broker. It publishes its telemetry, and it listens for commands."),
            ("TP7: MongoDB stores every message", "In TP7, an ingestion service saves every message into MongoDB, so we keep the history."),
            ("TP8: a REST API in front of everything", "And now TP8 puts a REST API in front of everything. Any app can read the data and control the machine, with simple web requests."),
        ]),
        dict(title="Refresher · TP3 machine states", diagram="states", vibe="WARNING docs = what /events/warnings returns", steps=[
            ("RUNNING · WARNING · FAULT · STOPPED", "Quick refresher from TP3. The machine has four states: running, warning, fault and stopped."),
            ("WARNING = close to a limit, FAULT = critical", "Warning means a value is getting close to a limit, like temperature above eighty degrees. Fault means it is critical, like temperature above eighty eight."),
            ("Every message has a \"state\" field", "Every telemetry message contains a field called state. Remember this, because one TP8 route will search only the messages where state equals warning."),
        ]),
        dict(title="Refresher · TP4/TP5 MQTT topics", diagram="mqtt_topics", vibe="validate first, act after. always.", steps=[
            ("telemetry: device → broker", "Now MQTT. It works with publish and subscribe on topics. A topic is just an address, like a folder path. The machine publishes its measurements on the telemetry topic."),
            ("command: app → device (START/STOP/STATUS)", "In TP5, the machine also subscribes to a command topic. It accepts three commands only: start, stop and status."),
            ("ack: device → app (SUCCESS / REJECTED)", "For every command, the machine answers on an ack topic, with success or rejected. Rule from TP5: validate the command first, then act."),
        ]),
        dict(title="Refresher · TP7 MongoDB", diagram="mongo_doc", vibe="ObjectId is not JSON. keep that in mind.", steps=[
            ("aiot_platform › telemetry (port 27017)", "From TP7: MongoDB runs on port two seven zero one seven. The database is called A I o T platform, and the collection is called telemetry."),
            ("1 message = 1 document, index on timestamp", "Each message becomes one document. We put an index on timestamp, so sorting by time is fast."),
            ("Each document gets an _id of type ObjectId", "And MongoDB gives every document an underscore I D of type ObjectId. Remember it, it will cause a small problem later."),
        ]),
        dict(title="Why a REST API?", diagram="why_api", vibe="HTTP = the language every app speaks", steps=[
            ("Before: only MQTT or MongoDB experts can use the data", "So why build a REST API? Before TP8, only programs that speak MQTT, or that query MongoDB directly, can use our data."),
            ("REST = URLs that answer JSON over HTTP", "A REST API is a set of web addresses that answer with JSON, using HTTP. HTTP is the universal language of the web."),
            ("The API = single entry point", "So the API becomes the single entry point. It reads from MongoDB, and it sends commands through MQTT. A website or a mobile app just calls the API, and does not need to know MQTT or MongoDB at all."),
        ]),
        dict(title="The 4 files of TP8", diagram="files", vibe="each file has ONE job", steps=[
            ("config.py: all the settings", "TP8 has four files. config dot py holds all the settings: device, MQTT, MongoDB and the API title."),
            ("mongo_repository.py: reads MongoDB", "mongo repository dot py is the only file that reads MongoDB."),
            ("mqtt_commands.py: sends MQTT commands", "mqtt commands dot py is the only file that sends commands on MQTT."),
            ("api.py: the FastAPI routes", "And api dot py contains the FastAPI application, with all the routes."),
        ]),
        dict(title="config.py · the topic template", diagram="template", vibe="one template, any machine", steps=[
            ("command_topic_template uses {device_id}", "In config, the command topic is a template. It contains a placeholder, device id, between curly braces."),
            (".format(device_id=\"MCH-007\") fills it", "With dot format, we replace the placeholder with the real machine id. So the same API can send commands to any machine, not only M C H zero zero seven."),
            ("Commands are sent with QoS 0", "Also note: in TP8, commands are published with QoS zero, at most once."),
        ]),
        dict(title="The Repository pattern", diagram="repository", vibe="the API never touches MongoDB directly", steps=[
            ("The API never talks to MongoDB directly", "Now a key idea: the repository pattern. The API never talks to MongoDB directly. It asks a class called Telemetry Repository."),
            ("ping · latest · history · warnings · close", "This class has five methods: ping, latest, history, warnings and close."),
            ("Why: clean code, easy to test, easy to change DB", "Why? Each file has one job. The code is cleaner, easier to test, and we could change the database later without touching the routes. This is an exam question, so learn it."),
        ]),
        dict(title="Inside the repository", diagram="repo_methods", vibe="DESCENDING = newest first", steps=[
            ("timeout: serverSelectionTimeoutMS = 5000", "Inside the repository: the Mongo client has a timeout of five thousand milliseconds. If MongoDB is down, we give up after five seconds instead of waiting forever."),
            ("latest = find_one sorted by timestamp DESC", "Latest uses find one, sorted by timestamp in descending order. Descending means newest first, so we get the most recent document."),
            ("warnings = filter state == \"WARNING\"", "History returns the newest documents. Warnings does the same, but adds a filter: state equals warning."),
        ]),
        dict(title="Clamping the limit", diagram="clamp", vibe="limit=999999? nah. 100 max.", steps=[
            ("limit = max(1, min(limit, 100))", "History and warnings take a limit. The code does max of one, and min of limit and one hundred. This is called clamping."),
            ("Always between 1 and 100", "The result is always between one and one hundred. If you ask for zero, you get one. If you ask for five hundred, you get one hundred. It protects the server from huge requests."),
        ]),
        dict(title="MQTTCommandPublisher", diagram="publisher", vibe="loop_start = background thread, no blocking", steps=[
            ("Own client_id: \"aiot-restapi\"", "Next, the MQTT command publisher. It connects with its own client id: A I o T rest API. It must be different from the machine's id, otherwise they kick each other off the broker."),
            ("loop_start(): network loop in a background thread", "It calls loop start, which runs the MQTT network loop in a background thread, so the API is never blocked. On connect, if r c equals zero, connected becomes true."),
            ("send_command: correlation_id \"CMD-…\" + publish", "send command checks the connection, creates a correlation id, like C M D dash and ten characters, builds the JSON payload, fills the topic template, and publishes. Same idea as TP5, but triggered by an HTTP call instead of the keyboard."),
        ]),
        dict(title="lifespan: startup and shutdown", diagram="lifespan", vibe="connect once, not on every request", steps=[
            ("Before yield: connect (startup)", "In api dot py, the lifespan function controls start and stop. The code before yield runs once at startup: create the repository, ping MongoDB, and create the MQTT publisher."),
            ("yield: the API is running", "At yield, the API is running and serving requests."),
            ("After yield: close everything (shutdown)", "The code after yield runs once at shutdown, to close the connections cleanly. So we connect once, not on every request."),
        ]),
        dict(title="serialize(): ObjectId → string", diagram="serialize", vibe="JSON said: who is ObjectId??", steps=[
            ("JSON does not understand ObjectId", "Remember the ObjectId? JSON does not understand it, so FastAPI cannot send it as is."),
            ("doc[\"_id\"] = str(doc[\"_id\"])", "The serialize function copies the document and converts underscore I D into a simple string. If the document is empty, it returns None."),
        ]),
        dict(title="The 5 routes", diagram="routes", vibe="4 GETs to look, 1 POST to act", steps=[
            ("GET /health", "Now the five routes. Get health checks that MongoDB and MQTT are alive."),
            ("GET /devices/{id}/telemetry/latest  ·  /telemetry  ·  /events/warnings", "Three GET routes read data: the latest measurement, the history, and the warning events."),
            ("POST /devices/{id}/commands", "And one POST route sends a command to the machine."),
            ("{device_id} = path param · ?limit=10 = query param", "Vocabulary: device id inside the path is a path parameter. Limit after the question mark is a query parameter. Query twenty, g e one, l e one hundred means: default twenty, minimum one, maximum one hundred. If it's wrong, FastAPI answers four twenty two automatically."),
        ]),
        dict(title="GET /health logic", diagram="health", vibe="broker down = degraded, not dead", steps=[
            ("Each service: \"healthy\" or \"unavailable\"", "Health checks each service. MongoDB is healthy if ping works. MQTT is healthy if the publisher is connected."),
            ("Both healthy → \"healthy\", else → \"degraded\"", "If both are healthy, the status is healthy. Otherwise, it is degraded."),
            ("Broker down + Mongo OK → degraded", "Classic exam question: the broker is stopped, but MongoDB works. Answer: status degraded, MongoDB healthy, MQTT unavailable. Don't get cooked on this one."),
        ]),
        dict(title="POST a command, step by step", diagram="post_flow", vibe="\"accepted\" ≠ \"executed\"", steps=[
            ("Pydantic body: command (required), reason (optional)", "The POST route receives a JSON body, described by a Pydantic model: command is required, reason is optional. If command is missing, FastAPI answers four twenty two."),
            ("upper().strip() then check START/STOP/STATUS → else 400", "The command is cleaned with upper and strip, then checked. If it's not start, stop or status, we answer four hundred, bad request. Validate before acting, like in TP5."),
            ("Publish fails → 503 · success → \"accepted\"", "If publishing fails, for example the broker is down, we answer five oh three, service unavailable. Otherwise we answer accepted."),
            ("Real confirmation = the ACK on MQTT", "Careful! Accepted only means the command was published on MQTT. It does not mean the machine executed it. The real confirmation is the ack message from TP5."),
        ]),
        dict(title="Status codes to know", diagram="codes", vibe="memorize these 5, easy points", steps=[
            ("200 OK · 400 bad command · 404 no telemetry", "Status codes. Two hundred: OK. Four hundred: bad request, like an unknown command. Four oh four: not found, when there is no telemetry for this device."),
            ("422 validation (FastAPI auto) · 503 broker down", "Four twenty two: validation error, sent automatically by FastAPI, for example a bad limit. Five oh three: service unavailable, when the broker is down."),
        ]),
        dict(title="GET vs POST", diagram="get_post", vibe="a GET that stops the machine? bro no", steps=[
            ("GET = read, no side effect", "The TP's simple rule. GET is for reading data, with no side effect."),
            ("POST = action that changes the device", "POST is for an action that changes something on the device, like a command."),
            ("Why not GET? caches, links, prefetch may call it", "Why not use GET for a command? Browsers, caches and link previews can call GET URLs by themselves. Your machine could stop by accident. That's why the command uses POST."),
        ]),
        dict(title="Run and test it", diagram="run", vibe="/docs = free test UI, zero HTML", steps=[
            ("3 terminals: ingestion · device · uvicorn", "To run TP8, open three terminals. One: the TP7 ingestion service. Two: the TP5 two-way device. Three: uvicorn api colon app dash dash reload."),
            ("Open http://127.0.0.1:8000/docs", "Then open one two seven dot zero dot zero dot one, port eight thousand, slash docs. FastAPI generates an interactive documentation page, called Swagger, automatically."),
            ("Test: health → latest → history → warnings → STOP → START", "Test in this order: health, latest, history, warnings, then send stop, then start, and watch the machine change state in terminal two."),
        ]),
        dict(title="Sneaky detail: request_id vs correlation_id", diagram="trap", vibe="spot this = big brain", steps=[
            ("TP5 device reads \"request_id\"", "A bonus detail. The TP5 device reads a field called request id from the command."),
            ("TP8 API sends \"correlation_id\"", "But the TP8 API sends a field called correlation id."),
            ("→ device invents a new id, ACK can't be matched", "So the device doesn't find request id, and creates a new random one. The ack will not carry the API's id. The fix: use the same field name on both sides."),
        ]),
        dict(title="Towards production", diagram="prod", vibe="skipped on purpose, not forgotten", steps=[
            ("auth · authorization · TLS · rate limiting · secrets · audit logs", "Last thing. The TP skips security on purpose. A real system would add authentication, authorization, TLS, rate limiting, secret management and audit logs. It's the same spirit as TP6 for MQTT."),
        ]),
        dict(title="Recap: learn these by heart", diagram="recap", vibe="now go do the quiz. you got this.", steps=[
            ("Ports 1883 · 27017 · 8000 — /docs — limit 1..100 (default 20)", "Final recap. Ports: MQTT one eight eight three, MongoDB two seven zero one seven, uvicorn eight thousand. Swagger is at slash docs. The limit is between one and one hundred, default twenty."),
            ("Repository · lifespan · serialize · degraded · accepted ≠ executed", "Remember the repository pattern, lifespan, serialize, the degraded health status, and that accepted does not mean executed. Now go take the quiz. You've got this, no cap."),
        ]),
    ])
