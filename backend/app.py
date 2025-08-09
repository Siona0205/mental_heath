# app.py (Backend)
from flask import Flask, request, jsonify
from transformers import pipeline
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Load sentiment analysis pipeline
emotion_classifier = pipeline("text-classification", model="bhadresh-savani/distilbert-base-uncased-emotion", top_k=1)

# Sample replies based on emotion
emotion_responses = {
    "joy": "That's wonderful! I'm really happy to hear that. 😊",
    "sadness": "I'm here for you. It's okay to feel sad sometimes. 💙",
    "anger": "I can understand that you're upset. Want to talk about it?",
    "fear": "That sounds scary. I'm here to listen and support you.",
    "surprise": "Whoa! That’s unexpected. Want to share more?",
    "disgust": "That doesn’t sound pleasant. Let it out, I’m listening.",
    "neutral": "I'm here to chat whenever you're ready."
}

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    text = data.get("text", "")
    if not text.strip():
        return jsonify({"emotion": "neutral", "reply": emotion_responses["neutral"]})
    
    try:
        result = emotion_classifier(text)[0][0]  # top 1 result
        emotion = result["label"].lower()
        reply = emotion_responses.get(emotion, emotion_responses["neutral"])
        return jsonify({"emotion": emotion, "reply": reply})
    except Exception as e:
        print("Error:", e)
        return jsonify({"emotion": "neutral", "reply": "Sorry, something went wrong."})

if __name__ == "__main__":
    app.run(debug=True)
