import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os

class VoiceReaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Голосовая читалка PDF/FB2")
        self.root.geometry("700x500")
        
        # Инициализация модулей
        from reader import DocumentReader
        from voice_manager import VoiceManager
        
        self.reader = DocumentReader()
        self.voice_manager = VoiceManager()
        
        self.setup_ui()
        self.load_voices()
        
    def setup_ui(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Фрейм для загрузки файла
        file_frame = ttk.LabelFrame(main_frame, text="Выбор файла", padding="10")
        file_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(file_frame, text="Файл:").grid(row=0, column=0, sticky=tk.W)
        self.file_path = tk.StringVar()
        ttk.Entry(file_frame, textvariable=self.file_path, width=50).grid(row=0, column=1, padx=(5, 5))
        ttk.Button(file_frame, text="Обзор...", command=self.browse_file).grid(row=0, column=2)
        
        # Фрейм для голосов
        voice_frame = ttk.LabelFrame(main_frame, text="Настройки голосов", padding="10")
        voice_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Основной голос
        ttk.Label(voice_frame, text="Основной голос:").grid(row=0, column=0, sticky=tk.W)
        self.main_voice_var = tk.StringVar()
        self.main_voice_combo = ttk.Combobox(voice_frame, textvariable=self.main_voice_var, state="readonly", width=40)
        self.main_voice_combo.grid(row=0, column=1, padx=(5, 5), pady=(0, 10))
        
        # Голос для мужских персонажей
        ttk.Label(voice_frame, text="Мужской голос:").grid(row=1, column=0, sticky=tk.W)
        self.male_voice_var = tk.StringVar()
        self.male_voice_combo = ttk.Combobox(voice_frame, textvariable=self.male_voice_var, state="readonly", width=40)
        self.male_voice_combo.grid(row=1, column=1, padx=(5, 5), pady=(0, 10))
        
        # Голос для женских персонажей
        ttk.Label(voice_frame, text="Женский голос:").grid(row=2, column=0, sticky=tk.W)
        self.female_voice_var = tk.StringVar()
        self.female_voice_combo = ttk.Combobox(voice_frame, textvariable=self.female_voice_var, state="readonly", width=40)
        self.female_voice_combo.grid(row=2, column=1, padx=(5, 5))
        
        # Настройки чтения
        settings_frame = ttk.LabelFrame(main_frame, text="Настройки чтения", padding="10")
        settings_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(settings_frame, text="Скорость чтения:").grid(row=0, column=0, sticky=tk.W)
        self.speed_var = tk.DoubleVar(value=1.0)
        ttk.Scale(settings_frame, from_=0.5, to=2.0, variable=self.speed_var, 
                  orient=tk.HORIZONTAL, length=200).grid(row=0, column=1, padx=(10, 0))
        ttk.Label(settings_frame, textvariable=lambda: f"{self.speed_var.get():.1f}x").grid(row=0, column=2, padx=(5, 0))
        
        ttk.Checkbutton(settings_frame, text="Автоматически менять голоса для персонажей", 
                       variable=tk.BooleanVar(value=True)).grid(row=1, column=0, columnspan=3, pady=(10, 0), sticky=tk.W)
        
        # Кнопки управления
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=(10, 0))
        
        ttk.Button(button_frame, text="Начать чтение", command=self.start_reading).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Пауза", command=self.pause_reading).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Продолжить", command=self.resume_reading).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Остановить", command=self.stop_reading).pack(side=tk.LEFT)
        
        # Статус
        self.status_var = tk.StringVar(value="Готов к работе")
        ttk.Label(main_frame, textvariable=self.status_var).grid(row=4, column=0, columnspan=3, pady=(10, 0))
        
    def load_voices(self):
        """Загрузка доступных голосов"""
        voices = self.voice_manager.get_available_voices()
        if voices:
            self.main_voice_combo['values'] = voices
            self.male_voice_combo['values'] = voices
            self.female_voice_combo['values'] = voices
            
            # Установка значений по умолчанию
            if len(voices) > 0:
                self.main_voice_var.set(voices[0])
                self.male_voice_var.set(voices[0])
                
            if len(voices) > 1:
                self.female_voice_var.set(voices[1])
    
    def browse_file(self):
        """Выбор файла для чтения"""
        filetypes = [
            ("Документы", "*.pdf *.fb2"),
            ("PDF файлы", "*.pdf"),
            ("FB2 файлы", "*.fb2"),
            ("Все файлы", "*.*")
        ]
        
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            self.file_path.set(filename)
    
    def start_reading(self):
        """Начало чтения"""
        if not self.file_path.get():
            messagebox.showwarning("Внимание", "Выберите файл для чтения")
            return
        
        if not os.path.exists(self.file_path.get()):
            messagebox.showerror("Ошибка", "Файл не найден")
            return
        
        # Загрузка и подготовка файла
        self.status_var.set("Загрузка файла...")
        try:
            text = self.reader.read_file(self.file_path.get())
            if not text:
                messagebox.showwarning("Внимание", "Не удалось извлечь текст из файла")
                self.status_var.set("Ошибка загрузки файла")
                return
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при чтении файла: {str(e)}")
            self.status_var.set("Ошибка")
            return
        
        # Настройка голосов
        self.voice_manager.set_voice(self.main_voice_var.get())
        self.voice_manager.set_rate(self.speed_var.get())
        
        # Запуск чтения в отдельном потоке
        self.status_var.set("Чтение...")
        thread = threading.Thread(target=self.read_text, args=(text,), daemon=True)
        thread.start()
    
    def read_text(self, text):
        """Чтение текста с автоматической сменой голосов"""
        self.reader.read_text_with_character_voices(
            text,
            self.voice_manager,
            self.male_voice_var.get(),
            self.female_voice_var.get()
        )
        self.status_var.set("Чтение завершено")
    
    def pause_reading(self):
        """Пауза чтения"""
        self.voice_manager.pause()
        self.status_var.set("Пауза")
    
    def resume_reading(self):
        """Продолжение чтения"""
        self.voice_manager.resume()
        self.status_var.set("Чтение...")
    
    def stop_reading(self):
        """Остановка чтения"""
        self.voice_manager.stop()
        self.status_var.set("Остановлено")

if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceReaderApp(root)
    root.mainloop()