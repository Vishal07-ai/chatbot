import speech_recognition as sr
import sounddevice as sd
import numpy as np
import webbrowser
import pyttsx3
import pywhatkit as kit
import sys
import requests
import threading
import time
import re
import queue
# import pygame
# import os
# from gtts import gTTS


r = sr.Recognizer()
engine = pyttsx3.init()
engine.setProperty('rate',135)
engine.setProperty('volume',1.0)
newsapi = "2bb9863d58ef4807b364a4eb5593126d"

speech_queue = queue.Queue()

def speaker():
    while True:
        text = speech_queue.get()
        if text is None:  # shutdown signal
            break
        with speak_lock:
            engine.say(text)
            engine.runAndWait()
            time.sleep(0.6)

threading.Thread(target=speaker, daemon=True).start()

speak_lock =threading.Lock()
def speak(text): #free 
    sentences = re.split(r'[.?!]', text)
    for s in sentences:
        # if s.strip():
        #     with speak_lock:
            speech_queue.put(s.strip())
                # engine.say(sentence.strip())
                # engine.runAndWait()
                # time.sleep(0.5)

# def speak(text): #paid 
#     tts = gTTS(text)
#     tts.save('temp.mp3') 

#     # Initialize Pygame mixer
#     pygame.mixer.init()

#     # Load the MP3 file
#     pygame.mixer.music.load('temp.mp3')

#     # Play the MP3 file
#     pygame.mixer.music.play()

#     # Keep the program running until the music stops playing
#     while pygame.mixer.music.get_busy():
#         pygame.time.Clock().tick(10)
    
#     pygame.mixer.music.unload()
#     os.remove("temp.mp3") 

def record_audio(duration=5, fs=16000):
    """Record audio using sounddevice"""
    print("🎙️ Say something...")
    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype="int16")
    sd.wait()
    return sr.AudioData(recording.tobytes(), fs, 2)

def listen():
    audio = record_audio(duration=4)
    try:
        command = r.recognize_google(audio)
        print("You said:", command)
        return command
    except sr.UnknownValueError:
        speak("Sorry, I could not understand.")
        return ""
    except sr.RequestError as e:
        speak("Speech service is unavailable.")
        print("Error:", e)
        return ""
    
def get_news():
    r = requests.get(f"https://newsapi.org/v2/top-headlines?country=us&category=business&apiKey={newsapi}")
    
    if r.status_code == 200:
        data = r.json()
        articles = data.get("articles",[])
        if not articles:
            speak("Sorry, no news available right now.")
            return

        speak("Here are the top business headlines.")
        print("\nTop Business Headlines:\n")

        for i, article in enumerate(articles[:5], start=1):
            headline = article['title']
            print(f"{i}. {headline}")
            speak(headline)
            time.sleep(1.0)
    else:
        speak("Sorry, I couldn't fetch the news right now.")
        print("Failed to fetch news:", r.text)

# from google import genai
# import os

# def LinkOpenAi(command):
#     client = genai.Client(
#         api_key=os.getenv("GEMINI_API_KEY")  # use environment variable
#     )

#     response = client.models.generate_content(
#         model="gemini-3-pro-preview",
#         contents=command
#     )

#     return response.text



def processCommand(c):
    c = c.lower()
    if "open" in c:
        match c:
            case "open google":
                speak("Opening Google")
                webbrowser.open("https://www.google.com")
            case "open youtube":
                speak("Opening YouTube")
                webbrowser.open("https://www.youtube.com")
            case "open pinterest":
                speak("Opening Pinterest")
                webbrowser.open("https://www.pinterest.com")
            case "open chat gpt":
                speak("Opening ChatGPT")
                webbrowser.open("https://chat.openai.com")
            case _:
                speak("Sorry, I didn’t understand that.")
    elif "stop jarvis" in c.lower():
        speak("Goodbye Kartik!")
        sys.exit(0)
    elif c.startswith("play"):
        song = " ".join(c.split(" ")[1:])  # supports multi-word songs
        speak(f"Playing {song} on YouTube")
        kit.playonyt(song)
    elif("news" in c.lower()):
        get_news()
    
    # else:
    #     Output = LinkOpenAi(c)
    #     print(Output)
    #     speak(Output)

if __name__ == "__main__":
    speak("Initializing Jaris. . .")
    print("Say 'Hey Jarvis' to activate...")

    try:
        word = listen().lower()
        if "hey jarvis" in word:
            speak("Yes, Master Kartik, Listening for your command, Sir!")
            
            while True:
                command = listen()
                if command:
                    processCommand(command)
    except sr.UnknownValueError:
        print("Sphinx could not understand audio")
    except sr.RequestError as e:
        print("Sphinx error; {0}".format(e))
    except Exception as e:
        print("Error;{0}".format(e))

