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
    """Erzeugt ein vollflächiges 1024x1024 App-Icon: NUR der metallische Gold-Chip ohne Hintergrund"""
    from PIL import Image, ImageDraw
    size = 1024
    img = Image.new("RGB", (size, size))
    draw = ImageDraw.Draw(img)

    # Vollflächiger metallischer Gold-Verlauf (Champagner-Gold -> 24k Gold -> Tiefes Bronze-Gold)
    for y in range(size):
        t = y / size
        if t < 0.5:
            k = t * 2
            r = int(250 * (1 - k) + 218 * k)
            g = int(226 * (1 - k) + 174 * k)
            b = int(146 * (1 - k) + 58 * k)
        else:
            k = (t - 0.5) * 2
            r = int(218 * (1 - k) + 168 * k)
            g = int(174 * (1 - k) + 124 * k)
            b = int(58 * (1 - k) + 28 * k)
        draw.line([(0, y), (size, y)], fill=(r, g, b))

    # Feine EMV-Kontaktlinien mit hellem Metall-Glanz & dunkler Gravur
    line_col = (88, 62, 12)
    glow_col = (255, 242, 195)
    lw = 18

    lx1 = int(size * 0.32)
    lx2 = int(size * 0.68)

    # Vertikale Hauptbahnen (mit feiner Glanzkante daneben für 3D-Tiefe)
    draw.line([(lx1 + 6, 0), (lx1 + 6, size)], fill=glow_col, width=6)
    draw.line([(lx2 + 6, 0), (lx2 + 6, size)], fill=glow_col, width=6)
    draw.line([(lx1, 0), (lx1, size)], fill=line_col, width=lw)
    draw.line([(lx2, 0), (lx2, size)], fill=line_col, width=lw)

    # Horizontale Segmente links & rechts
    for frac in (0.33, 0.67):
        hy = int(size * frac)
        draw.line([(0, hy + 6), (lx1, hy + 6)], fill=glow_col, width=6)
        draw.line([(lx2, hy + 6), (size, hy + 6)], fill=glow_col, width=6)
        draw.line([(0, hy), (lx1, hy)], fill=line_col, width=lw)
        draw.line([(lx2, hy), (size, hy)], fill=line_col, width=lw)

    # Zentrales Kontaktfeld
    cy = size // 2
    draw.line([(lx1, cy + 6), (lx2, cy + 6)], fill=glow_col, width=6)
    draw.line([(lx1, cy), (lx2, cy)], fill=line_col, width=lw)

    img.save(filename)
    img.save("icon.png")
    except Exception:
        pass

if __name__ == "__main__":
    # Sanfter tiefer Impuls beim Auswählen einer Karte
    create_studio_sound("assets/sounds/tap.wav", [220.0, 329.63], duration=0.85, volume=0.55)
    # Edler, warmer Terz-Akkord mit langem Hall nach Touch ID
    create_studio_sound("assets/sounds/confirm.wav", [523.25, 659.25, 783.99], duration=1.6, volume=0.75)
    create_app_icon("assets/icon.png")
