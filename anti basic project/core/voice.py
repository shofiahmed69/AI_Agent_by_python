import asyncio
import edge_tts
import speech_recognition as sr
import os

# Helper to play audio (cross-platform simple approach or Streamlit specific)
# For Streamlit, we usually return the audio bytes to the frontend.
# But for "agent can call", the agent might need to generate the file.

TEXT_TO_SPEECH_OUTPUT_FILE = "output.mp3"
VOICE = "en-US-ChristopherNeural" # Deep, professional male voice
# Alternatives: en-US-AriaNeural (Female), en-GB-SoniaNeural (British)

async def text_to_speech(text: str, output_file: str = TEXT_TO_SPEECH_OUTPUT_FILE) -> str:
    """Converts text to speech using Edge TTS and saves to file."""
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(output_file)
    return output_file

def speak(text: str):
    """Synchronous wrapper for text_to_speech."""
    try:
        if os.path.exists(TEXT_TO_SPEECH_OUTPUT_FILE):
            os.remove(TEXT_TO_SPEECH_OUTPUT_FILE)
        asyncio.run(text_to_speech(text))
        return TEXT_TO_SPEECH_OUTPUT_FILE
    except Exception as e:
        print(f"Error in TTS: {e}")
        return None

def listen() -> str:
    """Listens to the microphone and returns text."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        # Adjust for ambient noise
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
            text = r.recognize_google(audio)
            return text
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except sr.RequestError as e:
            return f"Error: {e}"
