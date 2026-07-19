import tkinter as tk
from kernel.kernel import Kernel
from program.ind import ConsoleInterface
from program.splash import SplashScreen
import os
import threading

# Пытаемся импортировать pygame для звука
try:
    import pygame
    pygame.mixer.init()
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    print("pygame не установлен, звук не будет воспроизведён.")

def play_startup_sound():
    """Воспроизводит звук запуска из папки kernel/media/"""
    if not PYGAME_AVAILABLE:
        return
    # Проверяем .wav
    sound_path = "kernel/media/startup.wav"
    if os.path.exists(sound_path):
        try:
            pygame.mixer.music.load(sound_path)
            pygame.mixer.music.play()
            return
        except Exception as e:
            print(f"Ошибка воспроизведения WAV: {e}")
    # Если нет WAV, пробуем MP3
    sound_path_mp3 = "kernel/media/startup.mp3"
    if os.path.exists(sound_path_mp3):
        try:
            pygame.mixer.music.load(sound_path_mp3)
            pygame.mixer.music.play()
        except Exception as e:
            print(f"Ошибка воспроизведения MP3: {e}")

def show_main(root, kernel):
    # Воспроизводим звук в отдельном потоке, чтобы не тормозить GUI
    threading.Thread(target=play_startup_sound, daemon=True).start()
    # Удаляем splash
    for widget in root.winfo_children():
        widget.destroy()
    # Создаём основной интерфейс
    app = ConsoleInterface(root, kernel)
    app.pack(fill=tk.BOTH, expand=True)

def main():
    root = tk.Tk()
    root.title("VERTEX OS")
    root.attributes("-fullscreen", True)  # сразу полноэкранный
    root.configure(bg='black')
    root.resizable(False, False)

    # Выход из полноэкранного режима по Esc
    def exit_fullscreen(event=None):
        root.attributes("-fullscreen", False)
        root.geometry("900x650")
        root.resizable(True, True)
    root.bind("<Escape>", exit_fullscreen)
    root.bind("<F11>", exit_fullscreen)

    kernel = Kernel()
    splash = SplashScreen(root, logo_path="kernel/logo/logo.png", callback=show_main, kernel=kernel)

    def load(percent=0):
        if percent <= 100:
            splash.update_progress(percent)
            root.after(20, lambda: load(percent + 1))
        else:
            splash.finish()

    root.after(200, load)
    root.mainloop()

if __name__ == "__main__":
    main()