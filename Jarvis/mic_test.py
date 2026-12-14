import sys
try:
    import speech_recognition as sr  # type: ignore[import-not-found]
except ImportError:
    print("Missing dependency: speech_recognition. Install it with: pip install SpeechRecognition")
    print("Also install PyAudio: pip install PyAudio")
    sys.exit(1)


recognizer = sr.Recognizer()

try:
    with sr.Microphone() as source:
        print("Microphone detected.")
        print("Speak after the beep...")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        print("Listening...")
        audio = recognizer.listen(source, timeout=10, phrase_time_limit=10)

    try:
        text = recognizer.recognize_google(audio)
        print("You said:", text)

    except sr.UnknownValueError:
        print("Google could not understand your speech.")

    except sr.RequestError as e:
        print("Speech service error:", e)

except ImportError:
    # Microphone or PyAudio missing
    print("Missing microphone support. Install PyAudio or ensure your audio drivers are available.")
except OSError as e:
    print("Audio device error:", e)
except Exception as e:
    print("Error:", e)