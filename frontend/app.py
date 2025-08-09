import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode
import av
import speech_recognition as sr
from pydub import AudioSegment
import numpy as np
import tempfile
import requests
import os

# --- Streamlit Config ---
st.set_page_config(page_title="AI-Powered Mental Health Assistant")
st.title("💬 AI-Powered Mental Health Assistant")
st.write("Hello! Tell me how you're feeling today...")

# --- Initialize Chat State ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Display Chat History ---
for msg in st.session_state.messages:
    st.write(f"**You:** {msg['user']}")
    st.write(f"**Bot (Emotion Detected):** {msg['emotion']}")
    st.write(f"**Bot (Reply):** {msg['reply']}")
    st.markdown("---")

# --- TEXT INPUT ---
with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input("You:", key="input", placeholder="Type your message...")
    submitted = st.form_submit_button("Send")

if submitted and user_input:
    try:
        response = requests.post("http://127.0.0.1:5000/analyze", json={"text": user_input})
        if response.status_code == 200:
            result = response.json()
            st.session_state.messages.append({
                "user": user_input,
                "emotion": result.get("emotion", "Unknown"),
                "reply": result.get("reply", "Sorry, I didn't get that.")
            })
            st.rerun()
        else:
            st.error("Server error. Try again later.")
    except requests.exceptions.ConnectionError:
        st.error("Backend server is not running. Please start it first.")

# --- VOICE INPUT ---
st.markdown("---")
st.subheader("🎤 Or speak your message:")

class AudioProcessor:
    def __init__(self):
        self.frames = []

    def recv(self, frame: av.AudioFrame) -> av.AudioFrame:
        audio = frame.to_ndarray().flatten()
        self.frames.append(audio)
        self.sample_rate = frame.sample_rate
        return frame

ctx = webrtc_streamer(
    key="mic",
    mode=WebRtcMode.SENDONLY,
    media_stream_constraints={"audio": True, "video": False},
    audio_receiver_size=1024,
    audio_processor_factory=AudioProcessor,
    async_processing=True,
)

if ctx.audio_processor:
    if st.button("🔝 Transcribe Voice"):
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_wav:
                audio_array = np.concatenate(ctx.audio_processor.frames).astype(np.int16)
                audio_segment = AudioSegment(
                    audio_array.tobytes(),
                    frame_rate=ctx.audio_processor.sample_rate,
                    sample_width=2,
                    channels=1,
                )
                audio_segment.export(tmp_wav.name, format="wav")

                recognizer = sr.Recognizer()
                with sr.AudioFile(tmp_wav.name) as source:
                    audio_data = recognizer.record(source)
                    transcribed = recognizer.recognize_google(audio_data)

                st.success(f"You said: {transcribed}")

                response = requests.post("http://127.0.0.1:5000/analyze", json={"text": transcribed})
                if response.status_code == 200:
                    result = response.json()
                    st.session_state.messages.append({
                        "user": transcribed,
                        "emotion": result.get("emotion", "Unknown"),
                        "reply": result.get("reply", "Sorry, I didn't get that.")
                    })
                    st.rerun()
                else:
                    st.error("Server error. Try again later.")

        except sr.UnknownValueError:
            st.error("Could not understand the audio.")
        except sr.RequestError:
            st.error("Speech Recognition API is unavailable.")
        except Exception as e:
            st.error(f"Error: {e}")

# --- AUDIO FILE UPLOAD ---
st.markdown("---")
st.subheader("📁 Upload a voice recording")

uploaded_audio = st.file_uploader("Upload a short voice recording (WAV preferred)", type=["wav", "mp3", "m4a"])
if uploaded_audio:
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_audio.name)[-1]) as tmp:
        tmp.write(uploaded_audio.read())
        tmp_path = tmp.name

    try:
        audio = AudioSegment.from_file(tmp_path)
        wav_path = tmp_path + ".wav"
        audio.export(wav_path, format="wav")

        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)
            transcribed = recognizer.recognize_google(audio_data)

        st.success(f"You said: {transcribed}")

        response = requests.post("http://127.0.0.1:5000/analyze", json={"text": transcribed})
        if response.status_code == 200:
            result = response.json()
            st.session_state.messages.append({
                "user": transcribed,
                "emotion": result.get("emotion", "Unknown"),
                "reply": result.get("reply", "Sorry, I didn't get that.")
            })
            st.rerun()
        else:
            st.error("Server error. Try again later.")
    except Exception as e:
        st.error(f"Error processing file: {e}")
