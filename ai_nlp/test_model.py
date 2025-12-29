import joblib

# Load model and vectorizer
model = joblib.load("chat_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

# Test messages
tests = [
    "hello my friend",
    "you are stupid",
    "send me your photo"
]

for msg in tests:
    X = vectorizer.transform([msg])
    prediction = model.predict(X)[0]
    print(f"Message: {msg} → Prediction: {prediction}")
