from deepface import DeepFace


class EmotionDetector:

    @staticmethod
    def detect_emotion(image_path):

        try:

            result = DeepFace.analyze(
                img_path=image_path,
                actions=['emotion'],
                enforce_detection=False
            )

            # DeepFace may return a list
            if isinstance(result, list):
                result = result[0]

            emotion = result["dominant_emotion"]

            confidence = float(
                result["emotion"][emotion]
            )

            return {
                "emotion": emotion,
                "confidence": confidence
            }

        except Exception as e:

            print("DeepFace Error:", str(e))

            return {
                "emotion": "neutral",
                "confidence": 0.0,
                "error": str(e)
            }