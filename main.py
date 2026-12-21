from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

class ClockTokenApp(App):
    def build(self):
        root = BoxLayout(orientation="vertical", padding=24, spacing=14)
        self.status = Label(text="Clock Token Ready", size_hint_y=None, height=60)
        self.inp = TextInput(hint_text="Token / Key yahan daalein", multiline=False, size_hint_y=None, height=90)
        btn = Button(text="Save", size_hint_y=None, height=100)
        btn.bind(on_press=self.on_save)
        root.add_widget(self.status); root.add_widget(self.inp); root.add_widget(btn)
        return root
    def on_save(self, _):
        self.status.text = "Saved" if self.inp.text.strip() else "Empty"

if __name__ == "__main__":
    ClockTokenApp().run()
