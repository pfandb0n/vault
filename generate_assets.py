import os
import wave
import struct
import math
import random

os.makedirs("assets/sounds", exist_ok=True)

def create_studio_sound(filename, freqs, duration=1.4, volume=0.65):
    """Erzeugt einen warmen, räumlichen Klang mit weicher Hüllkurve & Raumhall"""
    sample_rate = 44100
    num_samples = int(sample_rate * duration)
    dry = [0.0] * num_samples

    for idx, f in enumerate(freqs):
        delay_samples = int(idx * 0.085 * sample_rate)
        for i in range(delay_samples, num_samples):
            t = (i - delay_samples) / sample_rate
            # Weicher Attack (25ms) + organischer, langer Ausklang
            env = (1.0 - math.exp(-t / 0.025)) * math.exp(-t / 0.42)
            # Grundton + warme Oktave + dezenter 3. Oberton
            tone = (
                0.72 * math.sin(2 * math.pi * f * t)
                + 0.20 * math.sin(2 * math.pi * (f * 2.0) * t) * math.exp(-t / 0.25)
                + 0.08 * math.sin(2 * math.pi * (f * 0.5) * t)
            )
            dry[i] += tone * env

    # Stereo/Raumhall-Simulation (Multi-Tap Early Reflections + Diffuser Hall)
    wet = list(dry)
    taps = [(1323, 0.38), (2117, 0.29), (3491, 0.22), (5107, 0.16), (7331, 0.11)]
    for delay, gain in taps:
        for i in range(delay, num_samples):
            wet[i] += wet[i - delay] * gain

    max_val = max(abs(x) for x in wet) or 1.0
    with wave.open(filename, "w") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        for s in wet:
            val = int((s / max_val) * volume * 32767)
            wav.writeframes(struct.pack("<h", max(-32767, min(32767, val))))

def create_app_icon(filename):
    """Erzeugt ein minimalistisches 1024x1024 App-Icon (Dunkle Karte + Gold-Chip)"""
    try:
        from PIL import Image, ImageDraw
        size = 1024
        img = Image.new("RGBA", (size, size), (14, 14, 16, 255))
        draw = ImageDraw.Draw(img)
        # Karte
        draw.rounded_rectangle([140, 270, 884, 754], radius=64, fill=(28, 30, 36, 255), outline=(65, 70, 82, 255), width=6)
        # Goldener Chip
        draw.rounded_rectangle([220, 440, 360, 545], radius=22, fill=(218, 175, 68, 255), outline=(165, 125, 35, 255), width=4)
        draw.line([266, 440, 266, 545], fill=(150, 110, 25, 255), width=4)
        draw.line([314, 440, 314, 545], fill=(150, 110, 25, 255), width=4)
        draw.line([220, 492, 360, 492], fill=(150, 110, 25, 255), width=4)
        # Dezenter Akzentbalken
        draw.rounded_rectangle([220, 625, 520, 650], radius=12, fill=(255, 255, 255, 90))
        img.save(filename)
    except Exception:
        pass

if __name__ == "__main__":
    # Sanfter tiefer Impuls beim Auswählen einer Karte
    create_studio_sound("assets/sounds/tap.wav", [220.0, 329.63], duration=0.85, volume=0.55)
    # Edler, warmer Terz-Akkord mit langem Hall nach Touch ID
    create_studio_sound("assets/sounds/confirm.wav", [523.25, 659.25, 783.99], duration=1.6, volume=0.75)
    create_app_icon("assets/icon.png")
