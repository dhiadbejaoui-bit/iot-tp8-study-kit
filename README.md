# 🚀 IoT TP8 Study Kit — REST API with FastAPI

Exam prep for **TP8 – Exposer le dispositif via une API REST (FastAPI)** from *IoT Appli et Plates-formes* (ISIMa, LCS3-GLSI, 2026-2027).
Explained super simply, in English, with the French terms kept. Lock in fr 🙏🥀

> **Interactive site:** `https://dhiadbejaoui-bit.github.io/iot-tp8-study-kit/`
> (turn on GitHub Pages once — see below)

## 📦 What's inside

| What | Where | Why |
|---|---|---|
| 🎬 Narrated video (voice + animated slides) | [docs/v/tp8.mp4](docs/v/tp8.mp4) | TP8 explained step by step, starting with a refresher of TP3, TP4/5 and TP7 |
| 📘 Résumé | [notes/TP8-resume.md](notes/TP8-resume.md) | Everything to know: files, code, routes, status codes, the previous TPs you need, the TP's verification questions answered |
| ✅ MCQs + 🧠 open questions | [notes/TP8-quiz.md](notes/TP8-quiz.md) | 38 MCQs + 15 exam-style questions, all strictly on TP8, with answers in clickable boxes |
| 📄 Exam-style subject (FR) + answer key | [notes/TP8-sujet-type.md](notes/TP8-sujet-type.md) | Same format as the real written exams (1 h, /20, 4 exercises) |
| 🕹️ Interactive site | [docs/index.html](docs/index.html) | Video, résumé, scored + shuffled quiz, flashcard questions, and an **API playground** that simulates every route and status code |

**Study order:** video → résumé → quiz (aim 90%+) → open questions → playground.

## 🔁 What to review from the previous TPs (TP8 depends on them)

- **TP3** – machine states `RUNNING / WARNING / FAULT / STOPPED` → `/events/warnings` filters `state == "WARNING"`
- **TP4** – MQTT publish/subscribe, topics, QoS 0/1/2, unique `client_id`
- **TP5** – topics `telemetry / command / ack`, commands `START / STOP / STATUS`, validate before acting, ACK = the real confirmation
- **TP6** – authentication vs authorization vs TLS (the "towards production" part)
- **TP7** – MongoDB `aiot_platform.telemetry`, ObjectId `_id`, index on `timestamp`, ingestion service

## 🌐 Turn on the website (once)

1. Repo **Settings → Pages**
2. **Build and deployment → Source: Deploy from a branch**
3. **Branch: `main`**, folder **`/docs`** → **Save**
4. Wait ~1 minute. The site goes live at the link above and updates by itself on every push.

## 🛠️ Rebuild (optional)

The video is made from code in [`generator/`](generator/): slides drawn with Pillow, voice by the open-source Kokoro TTS (`af_heart`), assembled with FFmpeg.

```bash
cd generator && pip install -r requirements.txt
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
python frames.py && python gen_audio.py && python build.py      # → out/*.mp4, copy to ../docs/v/tp8.mp4
cd .. && python generator/make_quiz_md.py && python generator/build_site.py
```
Edit the narration in `generator/content.py`, the questions in `data/quiz.json`, the notes in `notes/TP8-resume.md`.

---
Source: *Fascicule de TP – IoT Appli et Plates-formes*, Dr. Ahmed Bannour, ISIMa 2026-2027. Unofficial student study material.
