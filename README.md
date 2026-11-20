# 🎙️ Sarvam AI Voice Agent

A real-time, multilingual voice agent built with **Sarvam AI** and **LiveKit**.  
Understands 11 Indian languages, thinks with Sarvam 30B, and speaks with Bulbul v3.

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
│  Sarvam 30B  (LLM)          │  sarvam-m model via sarvam.LLM()
│  Native Sarvam plugin       │  No OpenAI dependency
└─────────────┬───────────────┘
              │ response text
              ▼
┌─────────────────────────────┐
│  Bulbul v3  (TTS)           │  Natural Indian English voice (Anand)
│  target: en-IN              │  37 voices available
└─────────────┬───────────────┘
              │ audio
              ▼
         User hears
```

---

## ⚡ Quick Start

### 1. Get Your API Keys

| Service | Link | Required |
|---------|------|----------|
| Sarvam AI | https://dashboard.sarvam.ai | ✅ (already in .env) |
| LiveKit Cloud | https://cloud.livekit.io | ✅ Free account |

### 2. Fill in LiveKit credentials

Edit `.env` and replace the LiveKit placeholders:
```env
LIVEKIT_URL=wss://your-actual-project.livekit.cloud
LIVEKIT_API_KEY=APIyourActualKey
LIVEKIT_API_SECRET=yourActualSecret
```

### 3. Install dependencies

```powershell
# From getava2.0/ directory
pip install -r requirements.txt
```

> **Windows users:** If you see a silero download error, run:
> ```powershell
> pip install "livekit-agents[sarvam,silero]" --upgrade
> ```

### 4. Run the agent worker

```powershell
python agent.py dev
```

You'll see:
```
[INFO] Starting LiveKit agent worker...
[INFO] Connected to LiveKit: wss://your-project.livekit.cloud
```

### 5. Test it (console mode)

In a **new terminal window**, run:
```powershell
python agent.py console
```

This opens an interactive console where you can speak or type to your agent.

---

## 🎛️ Customization

### Change the language

```python
# In agent.py → SarvamVoiceAgent.__init__()

# Hindi only
stt=sarvam.STT(language="hi-IN", model="saaras:v3", mode="transcribe", flush_signal=True)
tts=sarvam.TTS(target_language_code="hi-IN", model="bulbul:v3", speaker="simran")

# Tamil only  
stt=sarvam.STT(language="ta-IN", model="saaras:v3", mode="transcribe", flush_signal=True)
tts=sarvam.TTS(target_language_code="ta-IN", model="bulbul:v3", speaker="shubh")

# Auto-detect (default)
stt=sarvam.STT(language="unknown", ...)
```

### Change the voice

**Male voices:** shubh, aditya, rahul, rohan, amit, dev, ratan, varun, manan, sumit,  
kabir, aayan, ashutosh, advait, anand, tarun, sunny, mani, gokul, vijay, mohit, rehan, soham

**Female voices:** ritu, priya, neha, pooja, simran, kavya, ishita, shreya, roopa,  
tanya, shruti, suhani, kavitha, rupali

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
| Auto-detect | `unknown` |

---

## 🐛 Troubleshooting

| Problem | Fix |
|---------|-----|
| `LIVEKIT_URL not set` | Fill in your LiveKit credentials in `.env` |
| `Module not found: sarvam` | Run `pip install "livekit-agents[sarvam,silero]"` |
| Agent connects but no audio | Ensure microphone permissions in your browser/console |
| Poor transcription | Try `language="unknown"` for auto-detection |
| Agent doesn't respond | Check Sarvam API key is valid at dashboard.sarvam.ai |

---

## 📦 Files

```
getava2.0/
├── agent.py          ← Main voice agent (edit personality here)
├── requirements.txt  ← Python dependencies
├── .env              ← API keys (never commit this!)
├── .env.example      ← Template for .env
└── README.md         ← This file
```

---

## 🔗 Resources

- [Sarvam AI Docs](https://docs.sarvam.ai/)
- [LiveKit Agents Docs](https://docs.livekit.io/agents/)
- [LiveKit Sarvam STT Plugin](https://docs.livekit.io/agents/models/stt/plugins/sarvam/)
- [LiveKit Sarvam TTS Plugin](https://docs.livekit.io/agents/models/tts/plugins/sarvam/)

## License

MIT. See [LICENSE](LICENSE).
