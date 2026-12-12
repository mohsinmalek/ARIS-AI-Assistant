import speech_recognition as sr

def listen_once(language="en-IN", timeout=5, phrase_time_limit=8):
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
    try:
        return recognizer.recognize_google(audio, language=language)
    except sr.UnknownValueError:
        return "I could not understand the audio."
    except sr.RequestError as exc:
        return f"Speech recognition service error: {exc}"
