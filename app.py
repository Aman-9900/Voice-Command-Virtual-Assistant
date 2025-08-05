import streamlit as st
import whisper
import openai
import os
import subprocess
import webbrowser
import pyttsx3
import json
import os
from dotenv import load_dotenv
import openai

# Load .env file
load_dotenv()

# Get the key from environment
api_key = os.getenv("OPENAI_API_KEY")

# Initialize the client
client = openai.OpenAI(api_key=api_key)


# --- OpenAI Client Initialization ---
client = openai.OpenAI(api_key="OPENAI_API_KEY")  # Replace with your key

# --- Whisper Model Loader with Cache ---
@st.cache_resource
def load_whisper():
    return whisper.load_model("base")

model = load_whisper()

# --- Text-to-Speech Function ---
def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()

# --- Streamlit Page Setup ---
st.set_page_config(
    page_title="🎤 Voice Command Assistant",
    page_icon="🎙️",
    layout="centered",
)

# --- Custom CSS for Cyan Background and Emoji Overlay ---
st.markdown(
    """
    <style>
    body {
        background-color: #e0ffff;
        background-image: url("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' width='100%' height='100%'><text x='10' y='20' font-size='18'>🎧🎤🧠🗣️🎶🎵🎼🎧🎤🧠🗣️🎶🎵🎼🎧🎤🧠🗣️🎶🎵🎼🎧🎤🧠🗣️🎶🎵🎼</text></svg>");
        background-repeat: repeat;
        font-family: 'Courier New', Courier, monospace;
        color: #000;
    }
    .block-container {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 15px;
        padding: 2rem;
        box-shadow: 0px 0px 30px rgba(0, 0, 0, 0.1);
    }
    .stButton>button {
        background-color: #20b2aa;
        color: white;
        font-weight: bold;
        border-radius: 10px;
        padding: 0.6em 1.5em;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- App Header ---
st.markdown("## 🎤 Voice Command Assistant 🧠")
st.markdown("Upload a voice command and let AI assist you! 🔍📡")

# --- File Upload ---
audio_file = st.file_uploader("📁 Upload Audio (WAV or MP3)", type=["wav", "mp3"])

if audio_file:
    with open("temp_audio.wav", "wb") as f:
        f.write(audio_file.read())

    st.audio("temp_audio.wav")

    st.info("🔄 Transcribing your voice...")

    try:
        result = model.transcribe("temp_audio.wav")
        user_command = result["text"].strip()
        st.success(f"🗣️ You said: **{user_command}**")
    except Exception as e:
        st.error(f"🚨 Error during transcription: {e}")
        st.stop()

    prompt = f"""
You are a voice assistant interpreter.

User said: "{user_command}"

Return ONLY a JSON with:
- action: "search_web"
- parameters: a dictionary with query

Example:
{{"action": "search_web", "parameters": {{"query": "{user_command}"}}}}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        command_json = json.loads(response.choices[0].message.content)
        st.json(command_json)
    except Exception as e:
        st.error(f"⚠️ OpenAI API error: {e}")
        st.stop()

    action = command_json.get("action")
    params = command_json.get("parameters", {})

    if action == "search_web":
        query = params.get("query", "")
        if query:
            url = f"https://www.google.com/search?q={query}"
            webbrowser.open(url)
            speak(f"Searching for {query}")
            st.success(f"🔎 Opened Google search for: {query}")
        else:
            st.warning("No search query provided.")
    else:
        speak("Sorry, I didn’t understand the command.")
        st.error("❓ Unknown or unsupported command.")










