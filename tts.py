import sys
import edge_tts

def speak(text, path):
    edge_tts.Communicate(text, "en-IN-NeerjaNeural").save_sync(path)

if __name__ == "__main__":
    speak(sys.argv[1], sys.argv[2])