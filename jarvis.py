import psutil
import datetime
import platform
import webbrowser
import random
import re
import requests
import subprocess
import json

# ===============================
# MEMORY SYSTEM
# ===============================
conversation_history = []

# ===============================
# EMOTION DETECTION
# ===============================
def detect_emotion(text):
    if any(word in text for word in ["sad", "depressed", "upset"]):
        return "comfort"
    elif any(word in text for word in ["happy", "excited", "great"]):
        return "positive"
    elif any(word in text for word in ["angry", "mad", "frustrated"]):
        return "calm"
    return "neutral"


# ===============================
# LOCAL AI USING OLLAMA
# ===============================
def ask_local_ai(message):
    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "llama3",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are JARVIS, a professional AI assistant. Answer clearly and confidently."
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                "stream": False,

                # 🔥 ADD THIS PART HERE
                "options": {
                    "num_predict": 300
                }

            },
            timeout=120
        )

        if response.status_code == 200:
            result = response.json()
            return result["message"]["content"]
        else:
            print("OLLAMA ERROR:", response.text)
            return "AI processing error."

    except Exception as e:
        print("OLLAMA ERROR:", e)
        return "AI system not responding."

# ===============================
# MAIN COMMAND PROCESSOR
# ===============================
def process_command(command):
    command = command.lower().strip()

    # DATE
    if "date" in command:
        return f"JARVIS: Today is {datetime.datetime.now().strftime('%d %B %Y')}."

    # TIME
    elif "time" in command:
        return f"JARVIS: Current time is {datetime.datetime.now().strftime('%I:%M %p')}."

    # SYSTEM STATUS
    elif "status" in command:
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        return f"CPU Usage: {cpu}% | RAM Usage: {ram}%"

    # LOCATION
    elif "where am i" in command or "location" in command:
        return get_location()

    # CALCULATOR
    elif any(op in command for op in ["+", "-", "*", "/", "plus", "minus", "divide", "into"]):
        try:
            expression = command
            expression = expression.replace("plus", "+") \
                                   .replace("minus", "-") \
                                   .replace("into", "*") \
                                   .replace("divide by", "/")

            expression = re.findall(r"[0-9+\-*/().]+", expression)
            expression = "".join(expression)

            result = eval(expression)
            return f"The answer is {result}"
        except:
            return "I couldn't calculate that."

    # GOOGLE SEARCH
    elif command.startswith("who is"):
        query = command.replace("who is", "").strip()
        webbrowser.open("https://google.com/search?q=" + query.replace(" ", "+"))
        return f"Searching Google for {query}"

    # YOUTUBE PLAY
    elif "play" in command and "youtube" in command:
        song = command.replace("play", "").replace("youtube", "").strip()
        webbrowser.open("https://youtube.com/results?search_query=" + song.replace(" ", "+"))
        return f"Playing {song} on YouTube"

    # GREETING
    elif "hello" in command or "hi" in command:
        return random.choice([
            "Good day sir.",
            "I am fully operational.",
            "At your service."
        ])

    # ===============================
    # AI MODE (REAL INTELLIGENCE)
    # ===============================
    else:
        emotion = detect_emotion(command)

        if emotion == "comfort":
            return "I'm here for you. Tell me what’s troubling you."

        elif emotion == "calm":
            return "Take a breath. Let's solve this together."

        elif emotion == "positive":
            return "That’s wonderful to hear!"

        # Real AI conversation
        reply = ask_local_ai(command)
        return reply
