import speech_recognition as sr
import pyttsx3
import requests
from PIL import Image
from io import BytesIO
import datetime
import time
from dotenv import load_dotenv
import os

load_dotenv()
# ========== API KEYS CONFIGURATION ==========
HF_API_TOKEN = os.getenv("hug") # Your Hugging Face token
WEATHER_API_KEY = os.getenv("weather") # Your OpenWeatherMap API key
NEWS_API_KEY = os.getenv("news")

# ========== INITIALIZE TEXT-TO-SPEECH ENGINE ==========
engine = pyttsx3.init()
engine.setProperty('rate', 150)    # Speed of speech
engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)

# Reminder storage
reminders = []

# ========== FUNCTION: SPEAK TEXT ==========
def speak(text):
    """Convert text to speech"""
    print(f"🔊 Assistant: {text}")
    engine.say(text)
    engine.runAndWait()

# ========== FUNCTION: LISTEN TO USER ==========
def listen():
    """Listen to user's voice command"""
    recognizer = sr.Recognizer()
    
    with sr.Microphone() as source:
        print("\n🎤 Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            print("✅ Processing...")
            text = recognizer.recognize_google(audio)
            print(f"📝 You said: '{text}'")
            return text.lower()
            
        except sr.WaitTimeoutError:
            speak("I didn't hear anything. Please try again.")
            return None
        except sr.UnknownValueError:
            speak("Sorry, I couldn't understand that.")
            return None
        except sr.RequestError:
            speak("Speech recognition service is unavailable.")
            return None

# ========== FUNCTION: GET WEATHER ==========
def get_weather(city="Mumbai"):
    """Fetch current weather for a city"""
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if response.status_code == 200:
            temp = data['main']['temp']
            humidity = data['main']['humidity']
            description = data['weather'][0]['description']
            
            weather_report = f"The temperature in {city} is {temp} degrees Celsius with {description}. Humidity is {humidity} percent."
            speak(weather_report)
        else:
            speak(f"Sorry, I couldn't find weather information for {city}.")
            
    except Exception as e:
        speak("Sorry, I couldn't fetch the weather right now.")
        print(f"Error: {e}")

# ========== FUNCTION: GET NEWS ==========
def get_news():
    """Fetch top 3 news headlines"""
    try:
        url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={NEWS_API_KEY}&pageSize=3"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if response.status_code == 200 and data['articles']:
            speak("Here are the top news headlines:")
            for i, article in enumerate(data['articles'], 1):
                headline = article['title']
                speak(f"Headline {i}: {headline}")
        else:
            speak("Sorry, I couldn't fetch the news right now.")
            
    except Exception as e:
        speak("Sorry, there was an error fetching news.")
        print(f"Error: {e}")

# ========== FUNCTION: SET REMINDER ==========
def set_reminder(reminder_text):
    """Add a reminder to the list"""
    reminders.append(reminder_text)
    speak(f"Reminder set: {reminder_text}")
    print(f"✅ Reminder added: {reminder_text}")

# ========== FUNCTION: SHOW REMINDERS ==========
def show_reminders():
    """Display all reminders"""
    if reminders:
        speak(f"You have {len(reminders)} reminders.")
        for i, reminder in enumerate(reminders, 1):
            speak(f"Reminder {i}: {reminder}")
    else:
        speak("You have no reminders.")

# ========== FUNCTION: GENERATE IMAGE ==========
def generate_image(prompt):
    """Generate image using Hugging Face API"""
    try:
        speak(f"Generating image for: {prompt}")
        print("🎨 Generating image...")
        
        API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-2"
        headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
        
        response = requests.post(
            API_URL,
            headers=headers,
            json={"inputs": prompt},
            timeout=120
        )
        
        if response.status_code == 200:
            image = Image.open(BytesIO(response.content))
            filename = f"generated_{int(time.time())}.png"
            image.save(filename)
            image.show()
            speak(f"Image generated and saved as {filename}")
            return True
        else:
            speak("Sorry, I couldn't generate the image.")
            return False
            
    except Exception as e:
        speak("Sorry, there was an error generating the image.")
        print(f"Error: {e}")
        return False

# ========== FUNCTION: GET TIME ==========
def tell_time():
    """Tell current time"""
    now = datetime.datetime.now()
    current_time = now.strftime("%I:%M %p")
    speak(f"The current time is {current_time}")

# ========== FUNCTION: GET DATE ==========
def tell_date():
    """Tell current date"""
    now = datetime.datetime.now()
    current_date = now.strftime("%B %d, %Y")
    speak(f"Today is {current_date}")

# ========== MAIN ASSISTANT LOGIC ==========
def process_command(command):
    """Process user's voice command"""
    
    if command is None:
        return True
    
    # Greetings
    if any(word in command for word in ['hello', 'hi', 'hey']):
        speak("Hello! How can I help you today?")
    
    # Weather
    elif 'weather' in command:
        if 'in' in command:
            city = command.split('in')[-1].strip()
            get_weather(city)
        else:
            speak("Which city's weather would you like to know?")
            city_command = listen()
            if city_command:
                get_weather(city_command)
    
    # News
    elif 'news' in command:
        get_news()
    
    # Set reminder
    elif 'set reminder' in command or 'remind me' in command:
        speak("What should I remind you about?")
        reminder = listen()
        if reminder:
            set_reminder(reminder)
    
    # Show reminders
    elif 'show reminder' in command or 'my reminder' in command:
        show_reminders()
    
    # Generate image
    elif 'generate image' in command or 'create image' in command:
        speak("What image should I create?")
        prompt = listen()
        if prompt:
            generate_image(prompt)
    
    # Time
    elif 'time' in command:
        tell_time()
    
    # Date
    elif 'date' in command or 'today' in command:
        tell_date()
    
    # Exit
    elif any(word in command for word in ['exit', 'quit', 'bye', 'stop']):
        speak("Goodbye! Have a great day!")
        return False
    
    # Help
    elif 'help' in command:
        speak("I can help you with: checking weather, reading news, setting reminders, generating images, telling time and date. Just ask me!")
    
    # Unknown command
    else:
        speak("I'm not sure how to help with that. Say 'help' to know what I can do.")
    
    return True

# ========== MAIN PROGRAM ==========
def main():
    """Main assistant loop"""
    print("\n" + "="*60)
    print("🎙️  VOICE-ACTIVATED PERSONAL ASSISTANT")
    print("="*60)
    
    speak("Hello! I am your personal assistant. How can I help you?")
    
    running = True
    while running:
        command = listen()
        running = process_command(command)
    
    print("\n" + "="*60)
    print("✅ Assistant terminated")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
