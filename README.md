# 🎙️ Sarvam AI Voice Agent

A real-time, multilingual voice agent built with **Sarvam AI** and **LiveKit**.  
Understands 10 Indian languages plus Indian English, thinks with Sarvam 105B, and speaks with Bulbul v3.  
Comes with a small web dashboard to change its voice, prompt and language, and a page to talk to it.

---

## 🏗️ Architecture

```
User speaks
    │
    ▼
┌─────────────────────────────┐
│  Saaras v3  (STT)           │  Auto-detects language (hi-IN, ta-IN, en-IN…)
│  flush_signal=True          │  Emits speech start/end for turn detection
└─────────────┬───────────────┘
              │ transcript
              ▼
┌─────────────────────────────┐
│  Sarvam 105B  (LLM)         │  sarvam-105b-conversations via sarvam.LLM()
│  Native Sarvam plugin       │  No OpenAI dependency
└─────────────┬───────────────┘
              │ response text
              ▼
┌─────────────────────────────┐
│  Bulbul v3  (TTS)           │  Indian English voice (Aditya) by default
│  target: en-IN              │  30 voices available
└─────────────┬───────────────┘
              │ audio
              ▼
         User hears
```

---

## ⚡ Quick Start

You need Python 3.10 or newer.

### 1. Get the code

```bash
git clone https://github.com/swarnasis154299/sarvam-voice-agent
cd sarvam-voice-agent
pip install -r requirements.txt
```

### 2. Get your API keys

| Service | Link | What you need |
|---------|------|---------------|
| Sarvam AI | https://dashboard.sarvam.ai | An API key |
| LiveKit Cloud | https://cloud.livekit.io | A project, with its URL, API key and API secret |

### 3. Fill in your keys

Copy `.env.example` to `.env`:

```bash
cp .env.example .env      # Windows Command Prompt: copy .env.example .env
```

Then open `.env` and fill in all four values:

```env
SARVAM_API_KEY=your-sarvam-key
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your-livekit-key
LIVEKIT_API_SECRET=your-livekit-secret
```

### 4. Run it

```bash
python server.py
```

This starts the agent and the web pages together:

- **Dashboard:** http://localhost:8080
- **Talk to the agent:** http://localhost:8080/talk

### Only want the agent?

```bash
python agent.py console   # talk to it in your terminal, no web page
python agent.py dev       # connect it to your LiveKit project
```

---

## 🚢 Deploy

There is a `Dockerfile`, and `railway.json` for Railway. Set the same four values as environment variables.

> **Before you put it online:** the dashboard has no login, and `server.py` listens on every network interface. Anyone who can open the address can change the agent and talk on your keys. Put a login in front of it first.

---

## 🎛️ Customization

Change the prompt, greeting, voice, languages and model on the dashboard, or edit `config.json`. The agent reads that file again at the start of every conversation, so you don't need to restart it.

| Setting | What it does | Default |
|---------|--------------|---------|
| `instructions` | The agent's personality and rules | AVA, a friendly assistant |
| `greeting` | The first thing it says | |
| `speaker` | The voice | `aditya` |
| `tts_language` | The language it speaks | `en-IN` |
| `language` | The language it listens for | `unknown` (auto-detect) |
| `model` | `sarvam-105b-conversations` or `sarvam-105b` | `sarvam-105b-conversations` |

For example, Hindi only, with a female voice:

```json
"language": "hi-IN",
"tts_language": "hi-IN",
"speaker": "simran"
```

### Voices

**Male:** shubh, aditya, rahul, rohan, amit, dev, ratan, varun, manan, sumit, kabir, aayan, ashutosh, advait

**Female:** ritu, priya, neha, pooja, simran, kavya, ishita, shreya, roopa, tanya, shruti, suhani, kavitha, rupali, amelia, sophia

The dashboard lists most of them. For the others, edit `config.json`.

### Language codes reference

| Language | Code |
|----------|------|
| English (India) | `en-IN` |
| Hindi | `hi-IN` |
| Bengali | `bn-IN` |
| Tamil | `ta-IN` |
| Telugu | `te-IN` |
| Gujarati | `gu-IN` |
| Kannada | `kn-IN` |
| Malayalam | `ml-IN` |
| Marathi | `mr-IN` |
| Punjabi | `pa-IN` |
| Odia | `od-IN` |
| Auto-detect (`language` only) | `unknown` |

---

## 🐛 Troubleshooting

| Problem | Fix |
|---------|-----|
| `LiveKit credentials not configured in .env` | Fill in all three `LIVEKIT_` values in `.env`, then restart |
| `Sarvam API key is required` | Fill in `SARVAM_API_KEY` in `.env`, then restart |
| `Unsupported Sarvam model 'sarvam-m'` | Sarvam retired that model. Set `model` in `config.json` to `sarvam-105b-conversations` |
| `Speaker '...' is not compatible with model` | Pick a voice from the list above |
| Agent connects but there's no sound | Allow the microphone in your browser |
| Poor transcription | Set `language` to `unknown` for auto-detection |

---

## 📦 Files

```
sarvam-voice-agent/
├── agent.py          ← The voice agent
├── server.py         ← Web server: dashboard, talk page, LiveKit tokens; starts agent.py
├── static/           ← The dashboard and talk pages
├── config.json       ← Prompt, greeting, voice, languages and model
├── requirements.txt  ← Python dependencies
├── .env.example      ← Copy this to .env and add your keys (never commit .env)
├── Dockerfile        ← Container build
└── railway.json      ← Railway deploy settings
```

---

## 🔗 Resources

- [Sarvam AI Docs](https://docs.sarvam.ai/)
- [LiveKit Agents Docs](https://docs.livekit.io/agents/)
- [LiveKit Sarvam STT Plugin](https://docs.livekit.io/agents/models/stt/plugins/sarvam/)
- [LiveKit Sarvam TTS Plugin](https://docs.livekit.io/agents/models/tts/plugins/sarvam/)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to set it up, test a change and send a pull request.

## License

MIT. See [LICENSE](LICENSE).
