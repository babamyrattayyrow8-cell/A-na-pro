from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

class AynaApp(App):
    def build(self):
        layout = BoxLayout(orientation="vertical", padding=20, spacing=15)
        self.jogap = Label(text="Salam Babamyrat! Men taýýar.", font_size="20sp")
        self.giris = TextInput(hint_text="Salam ýaz...", size_hint_y=None, height=90, multiline=False, font_size="18sp")
        btn = Button(text="Iber", size_hint_y=None, height=90, font_size="18sp")
        btn.bind(on_press=self.bas)
        layout.add_widget(self.jogap)
        layout.add_widget(self.giris)
        layout.add_widget(btn)
        return layout

    def bas(self, instance):
        soz = self.giris.text.strip()
        if soz:
            self.jogap.text = f"Sen: {soz}\nAýna: How janym, diňleýärin!"
            self.giris.text = ""

if __name__ == "__main__":
    AynaApp().run()
    
