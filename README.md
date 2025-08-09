# mental_heath
An AI-powered mental health assistant with a Streamlit frontend and Flask backend. Users can chat via text, voice, or audio uploads. The backend analyzes messages for emotional tone and returns empathetic AI responses, helping users express feelings and receive supportive, context-aware replies.


### **Frontend**

* **Python** — programming language for the app.
* **Streamlit** — main UI framework for building the web interface.
* **streamlit-webrtc** — to capture audio from the microphone in real time via WebRTC.
* **SpeechRecognition** (`speech_recognition` package) — to transcribe speech to text using Google Speech Recognition API.
* **pydub** — to process and convert audio formats (e.g., mp3 → wav).
* **NumPy** — to handle raw audio arrays before saving.

---

### **Backend**

* **Python** — backend programming language.
* **Flask** — lightweight web framework to expose REST API endpoints.
* **Flask-CORS** — to allow the frontend (Streamlit) to make requests to the backend without CORS errors.
* Likely some **NLP/ML library** (maybe Hugging Face Transformers, scikit-learn, or similar) for:

  * Emotion detection from text.
  * Generating AI replies.

---

### **Communication**

* **HTTP/REST API** — Frontend sends requests to backend via `requests.post()` with JSON data.

---

### **Other Tools**

* **Google Speech-to-Text API** (via `speech_recognition` library’s default recognizer).
* **WebRTC** — browser mic streaming handled in Streamlit via `streamlit-webrtc`.


