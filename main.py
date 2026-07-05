import RPi.GPIO as GPIO
import sounddevice as sd
import queue
import json
import time
from vosk import Model, KaldiRecognizer
import os

# --------------------------
# GPIO Setup
# --------------------------
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

FAN_PIN = 17
LIGHT_PIN = 13

GPIO.setup(FAN_PIN, GPIO.OUT)
GPIO.setup(LIGHT_PIN, GPIO.OUT)

# Ensure both appliances are OFF at startup (for active LOW relays)
GPIO.output(FAN_PIN, GPIO.HIGH)
GPIO.output(LIGHT_PIN, GPIO.HIGH)
print("✅ All appliances are OFF at start.\n")

# --------------------------
# Appliance Control
# --------------------------
def turn_on(pin, name):
    GPIO.output(pin, GPIO.LOW)
    print(f"🔛 {name} turned ON.")

def turn_off(pin, name):
    GPIO.output(pin, GPIO.HIGH)
    print(f"🔴 {name} turned OFF.")

def process_command(command):
    command = command.lower().strip()
    print(f"\n🎧 Recognized Text: >>> {command} <<<\n")

    # ---- FAN ----
    if "fan on" in command or "turn on fan" in command or "switch on fan" in command:
        turn_on(FAN_PIN, "Fan")
    elif "fan off" in command or "turn off fan" in command or "switch off fan" in command:
        turn_off(FAN_PIN, "Fan")

    # ---- LIGHT ----
    elif "light on" in command or "turn on light" in command or "switch on light" in command:
        turn_on(LIGHT_PIN, "Light")
    elif "light off" in command or "turn off light" in command or "switch off light" in command:
        turn_off(LIGHT_PIN, "Light")

    else:
        print("⚠️ Command not recognized. Try 'fan on', 'turn off light', etc.")

# --------------------------
# Vosk Offline Speech Model
# --------------------------
model_path = "/home/student/vosk_models/vosk_model"

if not os.path.exists(model_path):
    print("❌ Vosk model not found! Please install it first.")
    print("Run this in terminal:")
    print("mkdir -p ~/vosk_models && cd ~/vosk_models && wget -O vosk-model-small-en-in-0.4.zip https://alphacephei.com/vosk/models/vosk-model-small-en-in-0.4.zip && unzip vosk-model-small-en-in-0.4.zip && mv vosk-model-small-en-in-0.4 vosk_model")
    exit(1)

print("✅ Vosk model found! Loading...")
model = Model(model_path)
recognizer = KaldiRecognizer(model, 16000)

# --------------------------
# Audio Stream Setup
# --------------------------
q = queue.Queue()

def callback(indata, frames, time_info, status):
    if status:
        print(status)
    q.put(bytes(indata))

# --------------------------
# Main Program Loop
# --------------------------
try:
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype="int16",
                           channels=1, callback=callback):
        print("🎙️ Ready for OFFLINE voice commands...")
        print("Say: 'fan on', 'fan off', 'light on', 'light off'\n")

        while True:
            data = q.get()
            if recognizer.AcceptWaveform(data):
                result = recognizer.Result()
                text = json.loads(result)["text"]
                if text:
                    process_command(text)

except KeyboardInterrupt:
    print("\n🛑 Exiting... Cleaning up GPIO.")
    GPIO.cleanup()