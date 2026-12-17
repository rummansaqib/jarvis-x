"""
JARVIS-X — AI voice assistant
Author: Rumman Saqib

Hands-free assistant for website navigation, web search and file/folder management.

Say things like:
  "open youtube"                 "search for machine learning courses"
  "what time is it"              "what's the date today"
  "create folder projects"       "create file notes.txt"
  "list files"                   "delete file notes.txt"
  "open folder projects"         "go back"
  "calculate 12 times 8"         "tell me a joke"
  "stop" / "exit"

Setup:
  pip install -r requirements.txt     (SpeechRecognition, pyttsx3, PyAudio)
  python jarvis/jarvis.py             (voice mode; use --text to type commands instead)
"""
import argparse
import datetime
import os
import random
import re
import shutil
import webbrowser
from pathlib import Path

SITES = {
    "youtube": "https://www.youtube.com", "google": "https://www.google.com", "github": "https://github.com",
    "linkedin": "https://www.linkedin.com", "gmail": "https://mail.google.com", "stackoverflow": "https://stackoverflow.com",
    "chatgpt": "https://chat.openai.com", "whatsapp": "https://web.whatsapp.com", "maps": "https://maps.google.com",
}
JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "I told my computer I needed a break, and it said: no problem, I'll go to sleep.",
    "There are 10 kinds of people: those who understand binary and those who don't.",
]
OPS = {"plus": "+", "minus": "-", "times": "*", "into": "*", "multiplied by": "*", "divided by": "/", "over": "/"}

WORKSPACE = Path.home() / "jarvis_workspace"


class Jarvis:
    def __init__(self, text_mode=False):
        self.text_mode = text_mode
        self.cwd = WORKSPACE
        self.cwd.mkdir(exist_ok=True)
        self.engine = None
        if not text_mode:
            import pyttsx3
            import speech_recognition as sr
            self.sr = sr
            self.recognizer = sr.Recognizer()
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", 175)

    # ---------- input / output ----------
    def say(self, text):
        print(f"JARVIS: {text}")
        if self.engine:
            self.engine.say(text)
            self.engine.runAndWait()

    def listen(self):
        if self.text_mode:
            return input("You: ").strip().lower()
        with self.sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.4)
            print("Listening…")
            audio = self.recognizer.listen(source, phrase_time_limit=6)
        try:
            heard = self.recognizer.recognize_google(audio, language="en-IN").lower()
            print(f"You: {heard}")
            return heard
        except self.sr.UnknownValueError:
            return ""
        except self.sr.RequestError:
            self.say("Speech service is unreachable. Check your internet connection.")
            return ""

    # ---------- skills ----------
    def safe_path(self, name):
        p = (self.cwd / name).resolve()
        if WORKSPACE.resolve() not in p.parents and p != WORKSPACE.resolve():
            raise ValueError("outside workspace")
        return p

    def handle(self, cmd):
        if not cmd:
            return True
        if cmd in ("stop", "exit", "quit", "goodbye"):
            self.say("Goodbye, Rumman.")
            return False

        if m := re.match(r"(?:open|launch) (?:the )?(\w+)$", cmd):
            site = m.group(1)
            if site in SITES:
                self.say(f"Opening {site}.")
                webbrowser.open(SITES[site])
                return True
        if m := re.match(r"(?:search(?: for)?|google) (.+)", cmd):
            self.say(f"Searching for {m.group(1)}.")
            webbrowser.open("https://www.google.com/search?q=" + m.group(1).replace(" ", "+"))
        elif m := re.match(r"(?:play|youtube) (.+)", cmd):
            self.say(f"Searching YouTube for {m.group(1)}.")
            webbrowser.open("https://www.youtube.com/results?search_query=" + m.group(1).replace(" ", "+"))
        elif m := re.match(r"(?:calculate|what is|what's) ([\d\s.]+(?:plus|minus|times|into|multiplied by|divided by|over)[\d\s.]+)", cmd):
            expr = m.group(1)
            for word, op in OPS.items():
                expr = expr.replace(word, op)
            if re.fullmatch(r"[\d\s.+\-*/]+", expr):
                try:
                    self.say(f"That's {round(eval(expr), 4):g}")  # expression is digits and operators only
                except ZeroDivisionError:
                    self.say("I can't divide by zero.")
        elif re.search(r"\btime\b", cmd):
            self.say("It's " + datetime.datetime.now().strftime("%I:%M %p").lstrip("0"))
        elif re.search(r"\b(date|day|today)\b", cmd):
            self.say("Today is " + datetime.datetime.now().strftime("%A, %d %B %Y"))
        elif m := re.match(r"create (?:a )?folder (?:named |called )?(.+)", cmd):
            self.safe_path(m.group(1)).mkdir(exist_ok=True)
            self.say(f"Folder {m.group(1)} created.")
        elif m := re.match(r"create (?:a )?file (?:named |called )?(.+)", cmd):
            self.safe_path(m.group(1)).touch()
            self.say(f"File {m.group(1)} created.")
        elif m := re.match(r"(?:write|add) (.+) (?:to|in) (?:file )?(.+)", cmd):
            with open(self.safe_path(m.group(2)), "a") as f:
                f.write(m.group(1) + "\n")
            self.say(f"Added to {m.group(2)}.")
        elif m := re.match(r"(?:read|show) (?:file )?(.+)", cmd):
            p = self.safe_path(m.group(1))
            self.say(p.read_text()[:300] if p.is_file() else "I can't find that file.")
        elif m := re.match(r"delete (?:the )?(?:file|folder) (.+)", cmd):
            p = self.safe_path(m.group(1))
            if p.is_dir():
                shutil.rmtree(p)
            elif p.exists():
                p.unlink()
            else:
                self.say("That doesn't exist.")
                return True
            self.say(f"Deleted {m.group(1)}.")
        elif cmd in ("list files", "show files", "list folder", "what's here"):
            items = sorted(os.listdir(self.cwd))
            self.say("This folder is empty." if not items else "I found: " + ", ".join(items))
        elif m := re.match(r"(?:open|go to) folder (.+)", cmd):
            p = self.safe_path(m.group(1))
            if p.is_dir():
                self.cwd = p
                self.say(f"Now in {m.group(1)}.")
            else:
                self.say("I can't find that folder.")
        elif cmd in ("go back", "back", "up"):
            if self.cwd != WORKSPACE:
                self.cwd = self.cwd.parent
            self.say("Okay.")
        elif "joke" in cmd:
            self.say(random.choice(JOKES))
        elif "your name" in cmd or "who are you" in cmd:
            self.say("I'm JARVIS-X, Rumman's voice assistant.")
        else:
            self.say("Sorry, I didn't catch a command I know. Try 'open youtube' or 'list files'.")
        return True

    def run(self):
        hour = datetime.datetime.now().hour
        self.say(("Good morning" if hour < 12 else "Good afternoon" if hour < 18 else "Good evening") + ". How can I help?")
        while True:
            try:
                if not self.handle(self.listen()):
                    break
            except ValueError:
                self.say("I can only work inside the JARVIS workspace folder.")
            except KeyboardInterrupt:
                break


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", action="store_true", help="type commands instead of speaking")
    Jarvis(text_mode=ap.parse_args().text).run()
