import math, random
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG = (15, 23, 42); PANEL = (30, 41, 59); PANEL2 = (51, 65, 85)
TXT = (226, 232, 240); MUTED = (148, 163, 184)
CYAN = (34, 211, 238); ORANGE = (251, 146, 60); GREEN = (74, 222, 128)
BLUE = (96, 165, 250); RED = (248, 113, 113); PURPLE = (167, 139, 250); YELLOW = (250, 204, 21)
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def F(size, w="Regular"):
    k = (size, w)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + f"Inter-{w}.otf", size)
    return _fc[k]
def FM(size):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)

def wrap(d, text, font, maxw):
    words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def ctext(d, xy, text, font, fill=TXT, anchor="mm"):
    d.text(xy, text, font=font, fill=fill, anchor=anchor)

def box(d, x0, y0, x1, y1, fill=PANEL, outline=None, r=14, width=2):
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill, outline=outline, width=width)

def arrow(d, p0, p1, col=MUTED, w=4, head=12):
    d.line([p0, p1], fill=col, width=w)
    a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    pts = [p1, (p1[0] - head * math.cos(a - 0.45), p1[1] - head * math.sin(a - 0.45)),
           (p1[0] - head * math.cos(a + 0.45), p1[1] - head * math.sin(a + 0.45))]
    d.polygon(pts, fill=col)

def dot(d, x, y, r=8, fill=BLUE, outline=None, w=3):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=outline, width=w)

def dashed(d, p0, p1, col=MUTED, w=2, dash=10):
    L = math.dist(p0, p1); n = int(L // dash)
    for i in range(0, n, 2):
        a = i / n; b = min((i + 1) / n, 1)
        d.line([(p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a),
                (p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b)], fill=col, width=w)


def FC(size, bold=False):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf" % ("-Bold" if bold else ""), size)

def card(d, x0, y0, x1, y1, title, sub=None, col=CYAN, fill=PANEL, ts=22, ss=16):
    box(d, x0, y0, x1, y1, fill=fill, outline=col)
    cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    if sub:
        ctext(d, (cx, cy - 12), title, F(ts, "Bold"), col); ctext(d, (cx, cy + 16), sub, F(ss), MUTED)
    else:
        ctext(d, (cx, cy), title, F(ts, "Bold"), col)

def code(d, x, y, lines, size=17, gap=8, col=TXT):
    for i, l in enumerate(lines):
        if isinstance(l, tuple): t, c = l
        else: t, c = l, col
        d.text((x, y + i * (size + gap)), t, font=FC(size), fill=c)

DK = {CYAN: (8, 51, 68), ORANGE: (67, 38, 15), GREEN: (20, 60, 35), RED: (70, 25, 25),
      BLUE: (25, 45, 80), PURPLE: (50, 35, 80), YELLOW: (70, 60, 10)}

# ---------------- diagrams: f(d, X0, Y0, X1, Y1, step) ----------------
def dg_big_picture(d, X0, Y0, X1, Y1, s):
    cx = (X0 + X1) // 2
    nodes = [("Device", "TP2 / TP3", BLUE, 0), ("MQTT broker", "TP4 / TP5", PURPLE, 1),
             ("MongoDB", "TP7", GREEN, 2), ("REST API", "TP8 · FastAPI", ORANGE, 3)]
    pos = {}
    pos[0] = (X0 + 20, Y0 + 40, X0 + 250, Y0 + 130)
    pos[1] = (X1 - 250, Y0 + 40, X1 - 20, Y0 + 130)
    pos[2] = (X1 - 250, Y0 + 230, X1 - 20, Y0 + 320)
    pos[3] = (X0 + 20, Y0 + 230, X0 + 250, Y0 + 320)
    for t, sub, col, k in nodes:
        if s >= k:
            x0, y0, x1, y1 = pos[k]; card(d, x0, y0, x1, y1, t, sub, col, DK[col])
    if s >= 1:
        arrow(d, (X0 + 255, Y0 + 75), (X1 - 255, Y0 + 75), BLUE); ctext(d, (cx, Y0 + 55), "telemetry", F(16), MUTED)
        arrow(d, (X1 - 255, Y0 + 105), (X0 + 255, Y0 + 105), PURPLE); ctext(d, (cx, Y0 + 125), "commands", F(16), MUTED)
    if s >= 2:
        arrow(d, (X1 - 135, Y0 + 135), (X1 - 135, Y0 + 225), GREEN); ctext(d, (X1 - 125, Y0 + 180), "ingestion", F(16), MUTED, "lm")
    if s >= 3:
        arrow(d, (X1 - 255, Y0 + 275), (X0 + 255, Y0 + 275), GREEN); ctext(d, (cx, Y0 + 258), "read", F(16), MUTED)
        dashed(d, (X0 + 135, Y0 + 225), (X0 + 135, Y0 + 140), ORANGE, 3)
        arrow(d, (X0 + 135, Y0 + 160), (X0 + 135, Y0 + 138), ORANGE)
        ctext(d, (X0 + 145, Y0 + 185), "send command", F(16), ORANGE, "lm")
        for i, a in enumerate(["Website", "Mobile app", "Other service"]):
            x = X0 + 20 + i * 190
            box(d, x, Y0 + 420, x + 170, Y0 + 470, outline=MUTED); ctext(d, (x + 85, Y0 + 445), a, F(17, "SemiBold"))
            arrow(d, (x + 85, Y0 + 415), (X0 + 135, Y0 + 325), MUTED, 2, 9)
        ctext(d, (cx, Y0 + 500), "HTTP + JSON", F(18, "Bold"), YELLOW)

def dg_states(d, X0, Y0, X1, Y1, s):
    st = [("RUNNING", GREEN, "normal"), ("WARNING", YELLOW, "temp ≥ 80 °C"), ("FAULT", RED, "temp ≥ 88 °C"), ("STOPPED", MUTED, "STOP command")]
    for i, (n, c, why) in enumerate(st):
        y = Y0 + 20 + i * 85
        hl = (s >= 1 and n in ("WARNING", "FAULT")) or s == 0
        box(d, X0 + 20, y, X0 + 280, y + 65, fill=DK.get(c, PANEL2) if hl else PANEL, outline=c, width=3 if hl else 1)
        ctext(d, (X0 + 150, y + 33), n, F(26, "Bold"), c)
        if s >= 1: ctext(d, (X0 + 300, y + 33), why, F(20), TXT, "lm")
    if s >= 2:
        box(d, X0 + 20, Y0 + 370, X1 - 20, Y0 + 500, fill=(12, 18, 32), outline=PANEL2)
        code(d, X0 + 40, Y0 + 390, ['{ "device_id": "MCH-007",', ('  "state": "WARNING",', YELLOW), '  "readings": {...} }'], 19)

def dg_mqtt_topics(d, X0, Y0, X1, Y1, s):
    card(d, X0 + 10, Y0 + 170, X0 + 160, Y0 + 260, "MCH-007", "device", BLUE, DK[BLUE])
    card(d, X0 + 225, Y0 + 170, X0 + 375, Y0 + 260, "Broker", "Mosquitto :1883", PURPLE, DK[PURPLE], ss=14)
    card(d, X1 - 160, Y0 + 170, X1 - 10, Y0 + 260, "App", "subscriber", CYAN, DK[CYAN])
    rows = [("…/MCH-007/telemetry", BLUE, Y0 + 60, 1), ("…/MCH-007/command", ORANGE, Y0 + 360, -1), ("…/MCH-007/ack", GREEN, Y0 + 450, 1)]
    for k, (t, c, y, dirn) in enumerate(rows):
        if s < k: continue
        ctext(d, ((X0 + X1) / 2, y - 25), t, FC(18, True), c)
        if dirn == 1:
            arrow(d, (X0 + 85, y), (X1 - 85, y), c); d.line([(X0 + 85, Y0 + 265 if y > Y0 + 200 else Y0 + 165), (X0 + 85, y)], fill=c, width=4)
            arrow(d, (X1 - 85, y), (X1 - 85, Y0 + 265 if y > Y0 + 200 else Y0 + 165), c)
        else:
            d.line([(X1 - 85, Y0 + 265), (X1 - 85, y)], fill=c, width=4); d.line([(X1 - 85, y), (X0 + 85, y)], fill=c, width=4)
            arrow(d, (X0 + 85, y), (X0 + 85, Y0 + 265), c)
    if s >= 1: ctext(d, ((X0 + X1) / 2, Y0 + 380), "START · STOP · STATUS", F(17, "SemiBold"), TXT)
    if s >= 2: ctext(d, ((X0 + X1) / 2, Y0 + 470), "SUCCESS · REJECTED + request_id", F(17, "SemiBold"), TXT)

def dg_mongo_doc(d, X0, Y0, X1, Y1, s):
    ctext(d, (X0 + 20, Y0 + 20), "MongoDB  :27017", F(24, "Bold"), GREEN, "lm")
    ctext(d, (X0 + 20, Y0 + 55), "aiot_platform › telemetry", FC(20, True), TXT, "lm")
    box(d, X0 + 20, Y0 + 90, X1 - 20, Y0 + 430, fill=(12, 18, 32), outline=GREEN)
    lines = [('{', TXT), (' "_id": ObjectId("665f…"),', RED if s >= 2 else MUTED), (' "device_id": "MCH-007",', TXT),
             (' "timestamp": "2025-05-15T10:15:21",', YELLOW if s >= 1 else TXT), (' "state": "RUNNING",', TXT),
             (' "readings": {', TXT), ('   "temperature": 73.4,', TXT), ('   "vibration": 2.1, ...', TXT), (' }', TXT), ('}', TXT)]
    code(d, X0 + 40, Y0 + 105, lines, 19, 12)
    if s >= 1: ctext(d, (X0 + 20, Y0 + 465), "index on timestamp → fast sort by time", F(20, "SemiBold"), YELLOW, "lm")
    if s >= 2: ctext(d, (X0 + 20, Y0 + 500), "_id is an ObjectId (not plain JSON!)", F(20, "SemiBold"), RED, "lm")

def dg_why_api(d, X0, Y0, X1, Y1, s):
    apps = ["Website", "Mobile app", "Other service"]
    for i, a in enumerate(apps):
        y = Y0 + 40 + i * 110
        box(d, X0 + 10, y, X0 + 170, y + 70, outline=MUTED); ctext(d, (X0 + 90, y + 35), a, F(19, "SemiBold"))
    if s == 0:
        for i in range(3):
            y = Y0 + 75 + i * 110
            ctext(d, (X0 + 330, y), "✗  speaks MQTT?  speaks Mongo?", F(17), RED)
    if s >= 1:
        card(d, X0 + 240, Y0 + 130, X0 + 400, Y0 + 250, "REST API", "FastAPI", ORANGE, DK[ORANGE], 24)
        for i in range(3):
            arrow(d, (X0 + 175, Y0 + 75 + i * 110), (X0 + 235, Y0 + 190), MUTED, 3, 10)
        ctext(d, (X0 + 205, Y0 + 400), "HTTP + JSON", F(18, "Bold"), YELLOW)
    if s >= 2:
        card(d, X1 - 160, Y0 + 60, X1 - 10, Y0 + 150, "MongoDB", "read data", GREEN, DK[GREEN])
        card(d, X1 - 160, Y0 + 240, X1 - 10, Y0 + 330, "MQTT", "send commands", PURPLE, DK[PURPLE])
        arrow(d, (X0 + 405, Y0 + 170), (X1 - 165, Y0 + 110), GREEN); arrow(d, (X0 + 405, Y0 + 215), (X1 - 165, Y0 + 285), PURPLE)
        ctext(d, ((X0 + X1) / 2, Y0 + 480), "single entry point (point d'entrée unique)", F(20, "Bold"), ORANGE)

def dg_files(d, X0, Y0, X1, Y1, s):
    fs = [("config.py", "settings: DEVICE · MQTT · MONGODB · API", BLUE), ("mongo_repository.py", "TelemetryRepository → reads MongoDB", GREEN),
          ("mqtt_commands.py", "MQTTCommandPublisher → MQTT", PURPLE), ("api.py", "FastAPI app + 5 routes", ORANGE)]
    for i, (n, sub, c) in enumerate(fs):
        y = Y0 + 20 + i * 120
        on = s >= i
        box(d, X0 + 20, y, X1 - 20, y + 100, fill=DK[c] if on else PANEL, outline=c if on else PANEL2)
        ctext(d, (X0 + 45, y + 35), n, FC(24, True), c if on else MUTED, "lm")
        ctext(d, (X0 + 45, y + 70), sub, F(18), TXT if on else PANEL2, "lm")

def dg_template(d, X0, Y0, X1, Y1, s):
    box(d, X0 + 10, Y0 + 20, X1 - 10, Y0 + 150, fill=(12, 18, 32), outline=PANEL2)
    code(d, X0 + 25, Y0 + 40, ['"command_topic_template":', '"factory/production-line-2/', ('  machine/{device_id}/command"', YELLOW)], 18, 10)
    if s >= 1:
        box(d, X0 + 10, Y0 + 190, X1 - 10, Y0 + 260, fill=(12, 18, 32), outline=PANEL2)
        code(d, X0 + 25, Y0 + 212, ['.format(device_id="MCH-007")'], 19, col=CYAN)
        arrow(d, ((X0 + X1) / 2, Y0 + 265), ((X0 + X1) / 2, Y0 + 300), CYAN)
        ctext(d, ((X0 + X1) / 2, Y0 + 330), "…/machine/MCH-007/command", FC(19, True), GREEN)
        ctext(d, ((X0 + X1) / 2, Y0 + 370), "…/machine/MCH-042/command", FC(19, True), GREEN)
    if s >= 2:
        box(d, X0 + 120, Y0 + 420, X1 - 120, Y0 + 490, fill=DK[PURPLE], outline=PURPLE)
        ctext(d, ((X0 + X1) / 2, Y0 + 455), '"qos": 0  →  at most once', F(22, "Bold"), PURPLE)

def dg_repository(d, X0, Y0, X1, Y1, s):
    card(d, X0 + 10, Y0 + 60, X0 + 160, Y0 + 150, "api.py", "routes", ORANGE, DK[ORANGE])
    card(d, X0 + 215, Y0 + 50, X0 + 405, Y0 + 160, "Telemetry", "Repository", CYAN, DK[CYAN])
    card(d, X1 - 140, Y0 + 60, X1 - 10, Y0 + 150, "MongoDB", None, GREEN, DK[GREEN], 20)
    arrow(d, (X0 + 165, Y0 + 105), (X0 + 210, Y0 + 105), MUTED); arrow(d, (X0 + 410, Y0 + 105), (X1 - 145, Y0 + 105), MUTED)
    if s == 0:
        d.line([(X0 + 165, Y0 + 185), (X1 - 75, Y0 + 185)], fill=RED, width=3)
        ctext(d, ((X0 + X1) / 2, Y0 + 210), "✗ no direct access", F(19, "Bold"), RED)
    if s >= 1:
        for i, m in enumerate(["ping()", "latest()", "history()", "warnings()", "close()"]):
            ctext(d, (X0 + 310, Y0 + 205 + i * 34), m, FC(20, True), CYAN)
    if s >= 2:
        for i, t in enumerate(["one job per file", "easy to test (fake repo)", "change DB without touching routes"]):
            ctext(d, (X0 + 30, Y0 + 405 + i * 38), "✓ " + t, F(21, "SemiBold"), GREEN, "lm")

def dg_repo_methods(d, X0, Y0, X1, Y1, s):
    box(d, X0 + 5, Y0 + 10, X1 - 5, Y0 + 510, fill=(12, 18, 32), outline=PANEL2)
    L = [("MongoClient(uri,", TXT), ("  serverSelectionTimeoutMS=5000)", YELLOW if s == 0 else TXT), ("", TXT),
         ("def latest(self, device_id):", TXT), ("  find_one({device_id},", GREEN if s == 1 else TXT),
         ('    sort=[("timestamp", DESCENDING)])', GREEN if s == 1 else TXT), ("", TXT),
         ("def warnings(self, device_id, limit):", TXT), ('  find({device_id, "state": "WARNING"})', ORANGE if s == 2 else TXT),
         ('  .sort("timestamp", DESCENDING)', TXT), ("  .limit(limit)", TXT)]
    code(d, X0 + 20, Y0 + 30, L, 17, 13)
    note = ["⏱ 5 s max if MongoDB is down", "DESCENDING = newest first", "only WARNING documents"][s]
    ctext(d, ((X0 + X1) / 2, Y0 + 470), note, F(22, "Bold"), [YELLOW, GREEN, ORANGE][s])

def dg_clamp(d, X0, Y0, X1, Y1, s):
    box(d, X0 + 10, Y0 + 20, X1 - 10, Y0 + 90, fill=(12, 18, 32), outline=PANEL2)
    code(d, X0 + 30, Y0 + 42, ["limit = max(1, min(limit, 100))"], 20, col=YELLOW)
    lx0, lx1, ly = X0 + 50, X1 - 50, Y0 + 220
    d.line([(lx0, ly), (lx1, ly)], fill=MUTED, width=4)
    d.rectangle([lx0, ly - 8, lx1, ly + 8], fill=DK[GREEN], outline=GREEN)
    ctext(d, (lx0, ly + 35), "1", F(22, "Bold"), GREEN); ctext(d, (lx1, ly + 35), "100", F(22, "Bold"), GREEN)
    ctext(d, ((lx0 + lx1) / 2, ly - 40), "allowed zone", F(18), GREEN)
    if s >= 1:
        rows = [("limit = 0", "→ 1"), ("limit = 10", "→ 10"), ("limit = 500", "→ 100")]
        for i, (a, b) in enumerate(rows):
            y = Y0 + 330 + i * 55
            ctext(d, (X0 + 150, y), a, FC(22), TXT, "lm"); ctext(d, (X0 + 360, y), b, FC(22, True), YELLOW, "lm")

def dg_publisher(d, X0, Y0, X1, Y1, s):
    card(d, X0 + 10, Y0 + 20, X0 + 190, Y0 + 110, "aiot-restapi", "API's MQTT client", ORANGE, DK[ORANGE], 20)
    card(d, X0 + 240, Y0 + 20, X0 + 380, Y0 + 110, "Broker", ":1883", PURPLE, DK[PURPLE])
    card(d, X1 - 160, Y0 + 20, X1 - 10, Y0 + 110, "MCH-007", "device", BLUE, DK[BLUE])
    arrow(d, (X0 + 195, Y0 + 65), (X0 + 235, Y0 + 65), MUTED); arrow(d, (X0 + 385, Y0 + 65), (X1 - 165, Y0 + 65), MUTED)
    if s == 0: ctext(d, ((X0 + X1) / 2, Y0 + 160), "different client_id from the device!", F(20, "Bold"), YELLOW)
    if s >= 1:
        box(d, X0 + 10, Y0 + 145, X0 + 280, Y0 + 255, fill=(12, 18, 32), outline=PANEL2)
        code(d, X0 + 25, Y0 + 160, ["loop_start()", ("→ background thread", GREEN), ("API never blocked", GREEN)], 17, 9)
        box(d, X0 + 300, Y0 + 145, X1 - 10, Y0 + 255, fill=(12, 18, 32), outline=PANEL2)
        code(d, X0 + 315, Y0 + 160, ["_on_connect:", ("connected = (rc == 0)", CYAN)], 17, 9)
    if s >= 2:
        box(d, X0 + 10, Y0 + 280, X1 - 10, Y0 + 510, fill=(12, 18, 32), outline=ORANGE)
        code(d, X0 + 25, Y0 + 295, ["if not connected: raise RuntimeError", ('id = "CMD-" + uuid4().hex[:10].upper()', YELLOW),
                                    'payload = {"command": "STOP",', '           "correlation_id": id}', "topic = template.format(device_id)",
                                    "publish(topic, json.dumps(payload), qos=0)", ("return {topic, correlation_id, command}", GREEN)], 16, 10)

def dg_lifespan(d, X0, Y0, X1, Y1, s):
    y = Y0 + 140
    segs = [(X0 + 10, X0 + 200, "STARTUP", GREEN), (X0 + 200, X0 + 400, "RUNNING", CYAN), (X0 + 400, X1 - 10, "SHUTDOWN", RED)]
    for k, (a, b, t, c) in enumerate(segs):
        on = s >= k
        d.rectangle([a, y, b, y + 60], fill=DK[c] if on else PANEL, outline=c if on else PANEL2, width=2)
        ctext(d, ((a + b) / 2, y + 30), t, F(20, "Bold"), c if on else MUTED)
    ctext(d, (X0 + 400, y - 20), "yield", FC(20, True), YELLOW) if s >= 1 else None
    box(d, X0 + 10, Y0 + 250, X1 - 10, Y0 + 500, fill=(12, 18, 32), outline=PANEL2)
    L = [("repository = TelemetryRepository()", GREEN if s == 0 else MUTED), ("repository.ping()", GREEN if s == 0 else MUTED),
         ("command_publisher = MQTTCommandPublisher()", GREEN if s == 0 else MUTED), ("yield", YELLOW if s == 1 else MUTED),
         ("command_publisher.close()", RED if s == 2 else MUTED), ("repository.close()", RED if s == 2 else MUTED)]
    code(d, X0 + 25, Y0 + 270, L, 17, 16)

def dg_serialize(d, X0, Y0, X1, Y1, s):
    box(d, X0 + 10, Y0 + 30, X0 + 270, Y0 + 130, fill=DK[RED], outline=RED)
    code(d, X0 + 25, Y0 + 50, ['"_id":', ('ObjectId("665f…")', RED)], 19, 10)
    if s == 0:
        ctext(d, (X0 + 430, Y0 + 80), "JSON:  ??? ✗", F(26, "Bold"), RED)
    if s >= 1:
        arrow(d, (X0 + 280, Y0 + 80), (X0 + 330, Y0 + 80), YELLOW)
        box(d, X0 + 335, Y0 + 30, X1 - 10, Y0 + 130, fill=DK[GREEN], outline=GREEN)
        code(d, X0 + 350, Y0 + 50, ['"_id":', ('"665f…"', GREEN)], 19, 10)
        box(d, X0 + 10, Y0 + 180, X1 - 10, Y0 + 400, fill=(12, 18, 32), outline=PANEL2)
        code(d, X0 + 30, Y0 + 200, ["def serialize(doc):", "    if not doc:", "        return None", "    doc = dict(doc)",
                                    ('    doc["_id"] = str(doc["_id"])', YELLOW), "    return doc"], 18, 12)

def dg_routes(d, X0, Y0, X1, Y1, s):
    R = [("GET", "/health", 0), ("GET", "/devices/{id}/telemetry/latest", 1), ("GET", "/devices/{id}/telemetry", 1),
         ("GET", "/devices/{id}/events/warnings", 1), ("POST", "/devices/{id}/commands", 2)]
    for i, (m, p, k) in enumerate(R):
        y = Y0 + 10 + i * 66; on = s >= k
        c = GREEN if m == "GET" else ORANGE
        box(d, X0 + 5, y, X1 - 5, y + 54, fill=PANEL if on else BG, outline=c if on else PANEL2)
        box(d, X0 + 15, y + 10, X0 + 95, y + 44, fill=DK[c] if on else PANEL, r=8)
        ctext(d, (X0 + 55, y + 27), m, F(18, "Bold"), c if on else MUTED)
        ctext(d, (X0 + 110, y + 27), p, FC(18), TXT if on else PANEL2, "lm")
    if s >= 3:
        box(d, X0 + 5, Y0 + 350, X1 - 5, Y0 + 510, fill=(12, 18, 32), outline=YELLOW)
        code(d, X0 + 20, Y0 + 365, [("/devices/MCH-007/telemetry?limit=10", TXT), ("         └ path param    └ query param", YELLOW),
                                    "limit: int = Query(20, ge=1, le=100)", ("bad limit → 422 (automatic)", RED)], 16, 14)

def light(d, x, y, ok, label, val):
    c = GREEN if ok else RED
    dot(d, x, y, 18, fill=c)
    ctext(d, (x + 35, y - 12), label, F(22, "Bold"), TXT, "lm"); ctext(d, (x + 35, y + 16), val, FC(17), c, "lm")

def dg_health(d, X0, Y0, X1, Y1, s):
    if s < 2:
        light(d, X0 + 40, Y0 + 70, True, "MongoDB", '"healthy"  (ping OK)')
        light(d, X0 + 40, Y0 + 170, True, "MQTT", '"healthy"  (connected)')
        if s >= 1:
            ctext(d, (X0 + 20, Y0 + 270), "mongo == mqtt == \"healthy\"", FC(20, True), YELLOW, "lm")
            ctext(d, (X0 + 20, Y0 + 320), '→ "healthy"   else → "degraded"', FC(20, True), TXT, "lm")
    else:
        light(d, X0 + 40, Y0 + 70, True, "MongoDB", '"healthy"')
        light(d, X0 + 40, Y0 + 170, False, "MQTT (broker stopped)", '"unavailable"')
        box(d, X0 + 10, Y0 + 250, X1 - 10, Y0 + 430, fill=(12, 18, 32), outline=YELLOW)
        code(d, X0 + 25, Y0 + 270, ["{", ('  "status": "degraded",', YELLOW), '  "services": {', ('    "mongodb": "healthy",', GREEN),
                                    ('    "mqtt": "unavailable"', RED), "  }", "}"], 18, 4)

def dg_post_flow(d, X0, Y0, X1, Y1, s):
    steps = [("JSON body → Pydantic CommandRequest", "missing command → 422", CYAN), ("upper().strip() → in {START, STOP, STATUS}?", "no → 400 Bad Request", YELLOW),
             ("send_command() → publish on MQTT", "error → 503 · ok → \"accepted\"", ORANGE), ("device executes → ACK on …/ack", "the REAL confirmation (TP5)", GREEN)]
    for i, (a, b, c) in enumerate(steps):
        y = Y0 + 10 + i * 128; on = s >= i
        box(d, X0 + 10, y, X1 - 10, y + 100, fill=DK[c] if on else PANEL, outline=c if on else PANEL2)
        ctext(d, (X0 + 30, y + 33), f"{i + 1}. " + a, F(19, "Bold"), TXT if on else MUTED, "lm")
        ctext(d, (X0 + 30, y + 70), b, F(18), c if on else PANEL2, "lm")
        if i < 3: arrow(d, ((X0 + X1) / 2, y + 102), ((X0 + X1) / 2, y + 126), MUTED, 3, 8)

def dg_codes(d, X0, Y0, X1, Y1, s):
    C = [("200", "OK", "normal answer", GREEN, 0), ("400", "Bad Request", "unknown command", YELLOW, 0), ("404", "Not Found", "no telemetry for device", ORANGE, 0),
         ("422", "Validation error", "bad limit / missing field (auto)", PURPLE, 1), ("503", "Service Unavailable", "MQTT broker down", RED, 1)]
    for i, (n, a, b, c, k) in enumerate(C):
        y = Y0 + 10 + i * 100; on = s >= k
        box(d, X0 + 10, y, X1 - 10, y + 82, fill=DK[c] if on else PANEL, outline=c if on else PANEL2)
        ctext(d, (X0 + 75, y + 41), n, F(36, "Black"), c if on else MUTED)
        ctext(d, (X0 + 150, y + 26), a, F(21, "Bold"), TXT if on else MUTED, "lm")
        ctext(d, (X0 + 150, y + 56), b, F(18), MUTED if on else PANEL2, "lm")

def dg_get_post(d, X0, Y0, X1, Y1, s):
    m = (X0 + X1) // 2
    box(d, X0 + 10, Y0 + 20, m - 10, Y0 + 300, fill=DK[GREEN], outline=GREEN)
    ctext(d, ((X0 + m) / 2, Y0 + 70), "GET", F(46, "Black"), GREEN)
    for i, t in enumerate(["read / look", "no side effect", "latest, history,", "warnings, health"]):
        ctext(d, ((X0 + m) / 2, Y0 + 140 + i * 36), t, F(20, "SemiBold" if i < 2 else "Regular"), TXT)
    if s >= 1:
        box(d, m + 10, Y0 + 20, X1 - 10, Y0 + 300, fill=DK[ORANGE], outline=ORANGE)
        ctext(d, ((m + X1) / 2, Y0 + 70), "POST", F(46, "Black"), ORANGE)
        for i, t in enumerate(["do / act", "changes the device", "send START / STOP", "/ STATUS"]):
            ctext(d, ((m + X1) / 2, Y0 + 140 + i * 36), t, F(20, "SemiBold" if i < 2 else "Regular"), TXT)
    if s >= 2:
        box(d, X0 + 10, Y0 + 330, X1 - 10, Y0 + 500, fill=DK[RED], outline=RED)
        ctext(d, ((X0 + X1) / 2, Y0 + 370), "GET /stop  ✗", FC(24, True), RED)
        ctext(d, ((X0 + X1) / 2, Y0 + 420), "browser prefetch, cache, link preview…", F(19), TXT)
        ctext(d, ((X0 + X1) / 2, Y0 + 455), "→ machine stops by accident", F(20, "Bold"), RED)

def dg_run(d, X0, Y0, X1, Y1, s):
    T = [("Terminal 1", "python mqtt_to_mongodb.py", "TP7 ingestion"), ("Terminal 2", "python device_two_way.py", "TP5 device"),
         ("Terminal 3", "uvicorn api:app --reload", "the API (:8000)")]
    for i, (a, b, c) in enumerate(T):
        y = Y0 + 5 + i * 92
        box(d, X0 + 10, y, X1 - 10, y + 80, fill=(12, 18, 32), outline=PANEL2)
        ctext(d, (X0 + 25, y + 20), a + " · " + c, F(16), MUTED, "lm")
        ctext(d, (X0 + 25, y + 52), "$ " + b, FC(19, True), GREEN if i < 2 else ORANGE, "lm")
    if s >= 1:
        box(d, X0 + 10, Y0 + 290, X1 - 10, Y0 + 350, fill=PANEL2, outline=CYAN)
        ctext(d, (X0 + 30, Y0 + 320), "🔒 http://127.0.0.1:8000/docs".replace("🔒 ", ""), FC(20, True), CYAN, "lm")
        ctext(d, (X1 - 30, Y0 + 320), "Swagger UI", F(18, "Bold"), YELLOW, "rm")
    if s >= 2:
        seq = ["health", "latest", "history", "warnings", "STOP", "START"]
        for i, t in enumerate(seq):
            x = X0 + 15 + i * 96
            box(d, x, Y0 + 400, x + 86, Y0 + 450, fill=DK[ORANGE] if i >= 4 else DK[GREEN], outline=ORANGE if i >= 4 else GREEN, r=10)
            ctext(d, (x + 43, Y0 + 425), t, F(16, "Bold"), TXT)
            if i < 5: ctext(d, (x + 91, Y0 + 425), "›", F(18, "Bold"), MUTED)

def dg_trap(d, X0, Y0, X1, Y1, s):
    box(d, X0 + 10, Y0 + 20, X1 - 10, Y0 + 150, fill=(12, 18, 32), outline=BLUE)
    ctext(d, (X0 + 25, Y0 + 40), "TP5 device (on_message)", F(17, "Bold"), BLUE, "lm")
    code(d, X0 + 25, Y0 + 70, [('request_id = data.get("request_id",', YELLOW), "                   str(uuid.uuid4()))"], 17, 8)
    if s >= 1:
        box(d, X0 + 10, Y0 + 175, X1 - 10, Y0 + 285, fill=(12, 18, 32), outline=ORANGE)
        ctext(d, (X0 + 25, Y0 + 195), "TP8 API (send_command)", F(17, "Bold"), ORANGE, "lm")
        code(d, X0 + 25, Y0 + 225, ['payload = {"command": "STOP",', ('           "correlation_id": "CMD-…"}', YELLOW)], 17, 8)
    if s >= 2:
        ctext(d, ((X0 + X1) / 2, Y0 + 330), "\"request_id\" not found → random new id", F(20, "Bold"), RED)
        ctext(d, ((X0 + X1) / 2, Y0 + 370), "ACK can't be matched with the API call", F(19), TXT)
        box(d, X0 + 40, Y0 + 420, X1 - 40, Y0 + 490, fill=DK[GREEN], outline=GREEN)
        ctext(d, ((X0 + X1) / 2, Y0 + 455), "fix: same field name on both sides", F(21, "Bold"), GREEN)

def dg_prod(d, X0, Y0, X1, Y1, s):
    items = [("Authentication", "who are you?"), ("Authorization", "what can you do?"), ("TLS / HTTPS", "encrypt traffic"),
             ("Rate limiting", "max requests per client"), ("Secrets management", "no passwords in code"), ("Audit logging", "who did what, when")]
    for i, (a, b) in enumerate(items):
        col = i % 2; row = i // 2
        x = X0 + 10 + col * 295; y = Y0 + 20 + row * 120
        box(d, x, y, x + 280, y + 100, fill=PANEL, outline=CYAN)
        ctext(d, (x + 140, y + 38), a, F(21, "Bold"), CYAN); ctext(d, (x + 140, y + 70), b, F(17), MUTED)
    ctext(d, ((X0 + X1) / 2, Y0 + 420), "same spirit as TP6 (TLS · auth · ACL)", F(20, "SemiBold"), YELLOW)

def dg_recap(d, X0, Y0, X1, Y1, s):
    nums = [("1883", "MQTT"), ("8883", "MQTT + TLS"), ("27017", "MongoDB"), ("8000", "uvicorn")]
    for i, (n, l) in enumerate(nums):
        x = X0 + 10 + (i % 2) * 295; y = Y0 + 10 + (i // 2) * 105
        box(d, x, y, x + 280, y + 90, fill=PANEL, outline=YELLOW)
        ctext(d, (x + 140, y + 35), n, F(34, "Black"), YELLOW); ctext(d, (x + 140, y + 70), l, F(17), MUTED)
    ctext(d, (X0 + 20, Y0 + 245), "/docs  ·  limit 1..100 (20)  ·  QoS 0", FC(18, True), CYAN, "lm")
    if s >= 1:
        for i, t in enumerate(["Repository = only DB access", "lifespan: before/after yield", "serialize: ObjectId → str",
                               "broker down → \"degraded\"", "\"accepted\" ≠ executed (wait ACK)"]):
            ctext(d, (X0 + 20, Y0 + 295 + i * 42), "✓ " + t, F(20, "SemiBold"), GREEN, "lm")

DIAG = {k[3:]: v for k, v in globals().items() if k.startswith("dg_")}

# ---------------- frames ----------------
def base(chname, title, idx, total, vibe=None):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 6], fill=CYAN)
    ctext(d, (50, 42), chname.upper(), F(18, "Bold"), CYAN, "lm")
    ctext(d, (W - 50, 42), f"{idx}/{total}", F(18), MUTED, "rm")
    ctext(d, (50, 92), title, F(40, "Bold"), TXT, "lm")
    d.rectangle([50, 125, 130, 129], fill=ORANGE)
    if vibe: ctext(d, (W - 50, 136), "// " + vibe, F(19, "Italic"), YELLOW, "rm")
    d.rectangle([0, H - 6, W * idx / total, H], fill=ORANGE)
    return im, d

def frame(ch, si, step):
    sc = ch["scenes"][si]
    im, d = base(ch["name"] + " · " + ch["title"], sc["title"], si + 1, len(ch["scenes"]), sc.get("vibe"))
    has = sc["diagram"] is not None
    bx0, bx1 = 50, (600 if has else 1230)
    y = 170
    n = len(sc["steps"]); fs0 = 25 if n >= 4 else 27
    for j, (b, _) in enumerate(sc["steps"][: step + 1]):
        if b is None: continue
        cur = j == step
        fs = fs0 if has else 32
        lines = wrap(d, b, F(fs, "SemiBold" if cur else "Regular"), bx1 - bx0 - 50)
        hh = len(lines) * (fs + 10) + 24
        box(d, bx0, y, bx1, y + hh, fill=PANEL if cur else BG, outline=CYAN if cur else PANEL2, width=2)
        d.ellipse([bx0 + 16, y + 22, bx0 + 28, y + 34], fill=ORANGE if cur else MUTED)
        for k, ln in enumerate(lines):
            d.text((bx0 + 42, y + 12 + k * (fs + 10)), ln, font=F(fs, "SemiBold" if cur else "Regular"), fill=TXT if cur else MUTED)
        y += hh + 14
    if has:
        DIAG[sc["diagram"]](d, 650, 160, 1240, 690, step)
    return im

def title_frame(ch):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 6], fill=CYAN)
    ctext(d, (W / 2, 210), ch["name"].upper() + "  ·  EXAM PREP", F(30, "Bold"), CYAN)
    lines = wrap(d, ch["title"], F(60, "Bold"), 1100)
    for k, l in enumerate(lines): ctext(d, (W / 2, 300 + k * 76), l, F(60, "Bold"), TXT)
    yy = 300 + len(lines) * 76 + 10
    d.rectangle([W / 2 - 60, yy, W / 2 + 60, yy + 5], fill=ORANGE)
    ctext(d, (W / 2, yy + 55), ch["subtitle"], F(26), MUTED)
    ctext(d, (W / 2, 640), "lock in. this is the one on the exam.", F(22, "Italic"), YELLOW)
    ctext(d, (W / 2, 680), "IoT Appli et Plates-formes · ISIMa · simplified", F(18), PANEL2)
    return im

def end_frame(ch):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 6], fill=CYAN)
    ctext(d, (W / 2, 290), "That's TP8 done ✓", F(56, "Bold"), TXT)
    ctext(d, (W / 2, 380), "Now take the quiz on your study page", F(30, "SemiBold"), ORANGE)
    ctext(d, (W / 2, 440), "if you skip it, you're cooked fr", F(24, "Italic"), YELLOW)
    return im
