# JARVIS-X — AI Voice Assistant

**Live demo:** https://rummansaqib.github.io/jarvis-x/  
**Tech:** Python · SpeechRecognition · pyttsx3 · NLP

A voice-controlled assistant for hands-free website navigation, web and YouTube search, and file/folder management. It listens, parses the command, acts, and speaks the answer back.

## Features

- Open sites by voice (YouTube, GitHub, LinkedIn, Gmail…)
- Google and YouTube search
- Create, read, append to and delete files and folders, sandboxed in a workspace folder
- Time, date, quick calculations and jokes
- Text mode (`--text`) for typing commands

## Run it

```bash
pip install -r requirements.txt
python jarvis/jarvis.py          # voice mode
python jarvis/jarvis.py --text   # type commands
```

## Files

- `jarvis/jarvis.py` — the assistant
- `index.html` — browser version (Web Speech API, works in Chrome and Edge)

---

Built by **Rumman Saqib** — AI / ML & automation engineer · [rummansaqib.com](https://rummansaqib.com) · [LinkedIn](https://www.linkedin.com/in/rumman-saqib)
