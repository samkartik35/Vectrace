import sounddevice as sd
import scipy.io.wavfile as wav
import requests
import pygame
import tempfile
import os
import time

API_URL = "http://127.0.0.1:8000/submit_voice_answer"

def record_audio(duration=5, fs=44100):
    print(f"\n🎤 Recording for {duration} seconds... Speak now!")
    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
    sd.wait()
    print("✅ Recording finished.")
    
    # Save to temp file
    temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    temp_wav.close()
    wav.write(temp_wav.name, fs, recording)
    return temp_wav.name

def play_audio(file_path):
    print("🔊 Agent is speaking...")
    pygame.mixer.init()
    pygame.mixer.music.load(file_path)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    pygame.mixer.quit()

def chat_with_agent():
    print("=== Physics Cognitive Agent Voice Client ===")
    print("Question: A ball is thrown horizontally off a 20m high cliff at exactly 15 m/s. "
          "At the exact same moment, an identical ball is simply dropped straight down from the same height. "
          "Ignoring air resistance, which ball hits the ground first? Explain your reasoning.")
    
    while True:
        input("\nPress Enter to start recording your answer (or type 'q' to quit)...")
        
        # Record audio
        audio_path = record_audio(duration=8)
        
        # We need to send selected option manually for the prototype since STT is only getting the reasoning
        print("\nSending audio to agent...")
        
        try:
            with open(audio_path, 'rb') as f:
                response = requests.post(
                    API_URL,
                    files={"audio": ("student_voice.wav", f, "audio/wav")},
                    data={
                        "student_id": "live_user",
                        "question_id": "Q-101",
                        "selected_option": "A"  # Hardcoded for the prototype demo
                    }
                )
                
            if response.status_code == 200:
                print("✅ Received response from agent.")
                # Save response audio
                resp_audio_path = "agent_response.mp3"
                with open(resp_audio_path, 'wb') as f:
                    f.write(response.content)
                    
                # Play response
                play_audio(resp_audio_path)
                
                # Clean up response audio
                if os.path.exists(resp_audio_path):
                    try:
                        os.remove(resp_audio_path)
                    except:
                        pass
            else:
                print(f"❌ Server Error: {response.text}")
                
        except Exception as e:
            print(f"❌ Failed to connect to agent: {e}")
            print("Make sure the FastAPI server is running (uvicorn main:app --reload)")
            
        finally:
            # Clean up recorded audio
            if os.path.exists(audio_path):
                os.remove(audio_path)
                
        time.sleep(1)

if __name__ == "__main__":
    chat_with_agent()
