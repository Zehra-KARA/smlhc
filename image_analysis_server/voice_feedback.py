import pyttsx3
import threading

# Tek bir engine oluştur (global)
engine = pyttsx3.init()

# Ses ayarları
engine.setProperty('rate', 170)     # konuşma hızı
engine.setProperty('volume', 0.9)   # %90 ses

# Kilit: aynı anda iki kez konuşulmasını engeller
lock = threading.Lock()

def speak(text):
    """Sunucunun güvenli şekilde sesli komut vermesini sağlar."""
    try:
        with lock:  # aynı anda sadece 1 konuşmaya izin
            engine.stop()       # varsa önceki konuşmayı durdur
            engine.say(text)
            engine.runAndWait()
    except Exception as e:
        print("Sesli komut hatası:", e)
