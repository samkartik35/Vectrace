from fastapi.testclient import TestClient
from main import app, startup_event
import os
import asyncio

# Run the startup event to load the db
asyncio.run(startup_event())
client = TestClient(app)

def test_voice_endpoint():
    print("Testing Voice Mode Endpoint...")
    # Create a dummy audio file
    with open("dummy_audio.mp3", "wb") as f:
        f.write(b"dummy audio content")

    try:
        with open("dummy_audio.mp3", "rb") as audio_file:
            response = client.post(
                "/submit_voice_answer",
                files={"audio": ("dummy_audio.mp3", audio_file, "audio/mpeg")},
                data={
                    "student_id": "student_voice_001",
                    "question_id": "Q-101",
                    "selected_option": "A", 
                    "confidence_level": 5
                }
            )

        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Successfully received audio response from the agent!")
            with open("received_feedback.mp3", "wb") as f:
                f.write(response.content)
            print(f"Saved audio feedback to received_feedback.mp3 (Size: {len(response.content)} bytes)")
        else:
            print(f"Error: {response.json()}")
    finally:
        if os.path.exists("dummy_audio.mp3"):
            os.remove("dummy_audio.mp3")

if __name__ == "__main__":
    test_voice_endpoint()
