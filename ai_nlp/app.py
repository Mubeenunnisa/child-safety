from flask import Flask, request, jsonify
import joblib

app = Flask(__name__)

# Load trained NLP model
model = joblib.load("chat_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")
@app.route("/")
def home():
    return "NLP API is running successfully!"

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    message = data.get("message", "")

    X = vectorizer.transform([message])
    prediction = model.predict(X)[0]

    return jsonify({
        "message": message,
        "risk": prediction
    })

if __name__ == "__main__":
    app.run(port=5001, debug=True)
