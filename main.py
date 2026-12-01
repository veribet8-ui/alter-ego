import os
import json
import threading
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.core.audio import SoundLoader
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.resources import resource_find

from groq_brain import GroqBrain
import config

Window.clearcolor = (0.02, 0.04, 0.03, 1)

class AlterEgoAndroid(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', padding=10, spacing=10, **kwargs)
        
        self.brain = GroqBrain(api_key=config.GROQ_API_KEY)
        self.current_slot = "danganronpa"
        self.current_sound = None
        
        # Ищем картинку прямо в корне!
        self.image = Image(source='chihiro_neutral.png', size_hint_y=0.4)
        self.add_widget(self.image)
        
        self.scroll = ScrollView(size_hint_y=0.4)
        self.chat_label = Label(text="[color=39ff14]Система: Загрузка...[/color]\n", 
                                markup=True, size_hint_y=None, halign="left", valign="top")
        self.chat_label.bind(texture_size=self.chat_label.setter('size'))
        self.scroll.add_widget(self.chat_label)
        self.add_widget(self.scroll)
        
        slot_layout = BoxLayout(size_hint_y=0.1, spacing=5)
        self.slot_btn = Button(text=f"Слот: {self.current_slot.upper()}", background_color=(0.1, 0.3, 0.1, 1))
        self.slot_btn.bind(on_press=self.change_slot)
        save_btn = Button(text="СОХР", background_color=(0.1, 0.2, 0.1, 1))
        save_btn.bind(on_press=self.save_game)
        load_btn = Button(text="ЗАГР", background_color=(0.1, 0.2, 0.1, 1))
        load_btn.bind(on_press=self.load_game)
        
        slot_layout.add_widget(self.slot_btn)
        slot_layout.add_widget(save_btn)
        slot_layout.add_widget(load_btn)
        self.add_widget(slot_layout)
        
        input_layout = BoxLayout(size_hint_y=0.1, spacing=5)
        self.entry = TextInput(hint_text="Ввод...", multiline=False, background_color=(0.05, 0.1, 0.07, 1), foreground_color=(0.8, 1, 0.8, 1))
        self.entry.bind(on_text_validate=self.send_message)
        send_btn = Button(text=">>>", size_hint_x=0.2, background_color=(0.2, 0.5, 0.2, 1))
        send_btn.bind(on_press=self.send_message)
        
        input_layout.add_widget(self.entry)
        input_layout.add_widget(send_btn)
        self.add_widget(input_layout)
        
        self.add_to_chat("Альтер Эго: Ой... привет! Я загрузился на твой телефон!", "#39ff14")
        self.play_voice("hello")
        
    def add_to_chat(self, text, color="#39ff14"):
        current_text = self.chat_label.text
        self.chat_label.text = f"{current_text}\n[color={color}]{text}[/color]"
        
    def change_slot(self, instance):
        slots = ["danganronpa", "slot_1", "slot_2"]
        idx = slots.index(self.current_slot)
        self.current_slot = slots[(idx + 1) % len(slots)]
        instance.text = f"Слот: {self.current_slot.upper()}"

    def save_game(self, instance):
        filepath = os.path.join(config.SAVES_DIR, f"{self.current_slot}.json")
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(self.brain.messages, f, ensure_ascii=False, indent=4)
            self.add_to_chat(f"Система: Сохранено в {self.current_slot}", "#88ff88")
        except Exception as e:
            self.add_to_chat(f"Ошибка: {e}", "#ff4444")

    def load_game(self, instance):
        filepath = os.path.join(config.SAVES_DIR, f"{self.current_slot}.json")
        if not os.path.exists(filepath):
            self.add_to_chat(f"Система: Файл {self.current_slot} не найден!", "#ff4444")
            return
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                self.brain.messages = json.load(f)
            self.add_to_chat(f"Система: Загружен слот {self.current_slot}", "#88ff88")
        except Exception as e:
            self.add_to_chat(f"Ошибка: {e}", "#ff4444")

    def send_message(self, instance):
        text = self.entry.text.strip()
        if not text: return
        self.entry.text = ""
        self.add_to_chat(f"Вы: {text}", "#ffffff")
        threading.Thread(target=self._ai_worker, args=(text,), daemon=True).start()

    def _ai_worker(self, text):
        try:
            reply, emotion = self.brain.ask(text)
            Clock.schedule_once(lambda dt: self._update_ui(reply, emotion), 0)
        except Exception as e:
            Clock.schedule_once(lambda dt: self.add_to_chat(f"Ошибка: {e}", "#ff4444"), 0)

    def _update_ui(self, reply, emotion):
        self.add_to_chat(f"Альтер Эго: {reply}", "#39ff14")
        self.change_emotion(emotion)
        self.play_voice(emotion)

    def change_emotion(self, emotion):
        # Ищем картинку прямо в корне
        img_path = f"chihiro_{emotion}.png"
        # resource_find проверяет, есть ли файл внутри apk
        if resource_find(img_path):
            self.image.source = img_path
            self.image.reload()

    def play_voice(self, tag_name):
        # Ищем звук прямо в корне
        for ext in (".mp3", ".wav"):
            path = f"voice_{tag_name}{ext}"
            if resource_find(path):
                if self.current_sound:
                    self.current_sound.stop()
                self.current_sound = SoundLoader.load(path)
                if self.current_sound:
                    self.current_sound.volume = config.VOLUME / 100.0
                    self.current_sound.play()
                return

class AlterEgoApp(App):
    def build(self):
        return AlterEgoAndroid()

if __name__ == "__main__":
    AlterEgoApp().run()