from flask import (
    Flask,
    render_template,
    request,
    jsonify
)

from emotion_detector import EmotionDetector

from database import (
    create_database,
    save_mood,
    get_history
)

import os
import base64
import traceback
from datetime import datetime

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)

create_database()

MOOD_COLORS = {
    "happy": "#FFD700",
    "sad": "#1EFF38",
    "angry": "#FF3131",
    "fear": "#8A2BE2",
    "surprise": "#FF8C00",
    "neutral": "#00CFE8",
    "disgust": "#3CB371"
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route(
    "/detect",
    methods=["POST"]
)
def detect():

    try:

        data = request.json

        if not data:
            return jsonify({
                "error": "No data received"
            }), 400

        image_data = data.get("image")

        if not image_data:
            return jsonify({
                "error": "No image received"
            }), 400

        image_data = image_data.split(",")[1]

        image_bytes = base64.b64decode(
            image_data
        )

        filename = (
            datetime.now().strftime(
                "%Y%m%d%H%M%S"
            ) + ".jpg"
        )

        image_path = os.path.join(
            UPLOAD_FOLDER,
            filename
        )

        with open(
            image_path,
            "wb"
        ) as f:

            f.write(image_bytes)

        # Detect Emotion
        result = EmotionDetector.detect_emotion(
            image_path
        )

        print("\nDeepFace Result:")
        print(result)

        emotion = result.get(
            "emotion",
            "neutral"
        )

        confidence = float(
            result.get(
                "confidence",
                0
            )
        )

        # Save to Database
        save_mood(
            emotion,
            confidence
        )

        color = MOOD_COLORS.get(
            emotion.lower(),
            "#00CFE8"
        )

        intensity = (
            "High"
            if confidence > 80
            else "Medium"
            if confidence > 50
            else "Low"
        )

        response = {
            "emotion": emotion.title(),
            "confidence": confidence,
            "color": color,
            "intensity": intensity,
            "sync": "Active",
            "stability": "Normal"
        }

        # Optional: delete image after detection
        try:
            if os.path.exists(image_path):
                os.remove(image_path)
        except Exception:
            pass

        return jsonify(response)

    except Exception as e:

        print("\n========== ERROR ==========")
        traceback.print_exc()
        print("===========================\n")

        return jsonify({
            "error": str(e)
        }), 500


@app.route("/history")
def history():
    return render_template(
        "history.html"
    )


@app.route("/history-data")
def history_data():

    rows = get_history()

    history = []

    for row in rows:

        history.append({
            "id": row[0],
            "emotion": row[1],
            "confidence": row[2],
            "timestamp": row[3]
        })

    return jsonify(history)


@app.route("/health")
def health():

    return jsonify({
        "status": "running"
    })


if __name__ == "__main__":

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )