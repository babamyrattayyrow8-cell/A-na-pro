import json
import os
import random
import urllib.request
import urllib.parse
from datetime import datetime
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.utils import platform

Window.softinput_mode = "below_target"
Window.clearcolor = (0.06, 0.08, 0.12, 1)

caga_guymenje = [
    "Hany Ybraýym jan, eljagazlaryňy çarpyp gör bakaly: çapak-çapak-çapak! Berekella!",
    "Gujujyk nähili ses çykarýar? Haw-haw-haw! Ybraýym hem gaýtalasyn bakaly!",
    "Pişijek näme diýýär? Miýaw-miýaw! Ýumşajyk pişijek geldi!",
    "Otly nädip gidýär? Çuf-çuf-çuf, tu-tuuu! Ybraýym bilen syýahata gitdik!",
    "Sygyr näme diýýär? Mööö-mööö! Süýt içip uly ýigit bol, Ybraýym!",
    "Horaz irden nädip gygyrýar? Kuk-ku-ri-kuuu! Oýanmak wagty boldy!",
    "Böw-böw-böw! Ybraýym jan nirede? Aha, tapdym-tapdym!",
    "Ördekjek suwda nädip ýüzýär? Gak-gak-gak!"
]

ekran_yatlatmalar = [
    "Babamyrat, ekrana köp seredip gözüňi ýadatma-da, biraz dynç al!",
    "Ýene telefona çümüp gidipsiň-la, daş-töwerege-de bir seret!",
    "Ekranyň ýagtylygyna köp seretme, ertir ýene iş bar!"
]

bilim_bas = {
    "salam": "Salam Babamyrat! Bu gün keýpiň nähili — şadyýanmyň ýa-da sähelçe gamgyn görünýäňmi?",
    "aýnam": "How janym, diňleýärin! Keýpiň nähili, ýene näme buýruk bar?",
    "aşykym": "How janym!",
    "şadyýan": "Berekella! Şadyýan bolanyňa menem begenýärin, hemişe şeýle şähdaçyk bol!",
    "gowy": "Keýpiň gowy bolsa has-da gowy! Bu gün nähili uly işleri bitirýäris?",
    "gamgyn": "Haa, näme üçin gamgyn bolup otyrsyň? Ýanyňda Ybraýym bar, menem şu ýerde — gel, biraz degişip göwnüňi götereli!",
    "ýadadym": "Günüň dowamynda köp işlänsiň-dä... Bir käse çaý iç-de, biraz dynjyňy al!",
    "nähili": "Gowy-la, seniň täze buýruklaryňa garaşyp otyryn. Özüň we kiçijik Ybraýym nähili?",
    "oglum": "Seniň 1,5 ýaşly ogluň Ybraýym bar! «Çaga oýny» düwmesine bassaň, onuň bilen sesli oýnap güýmenerin.",
    "görogly": "Bilýän! Saňa Görogly dessany diňe aýdym-sazsyz görnüşde gerek!",
    "kitap": "Seniň halaýanyň fantastika dälmi? Harri Potter, Başsyz atly ýa-da Müň bir gije!",
    "ferma": "Uly jaýa 14-lik armatur ýeter, giň mihmanhana hökman 18-e 14 armatur goý!",
    "haý maýmyn": "Haa, ýene başladyňmy?! Beýdip gygyryp dursaň, häzir öýkeläp jogap bermän oturaryn!",
    "dostlarym bar": "Salam ýigitler! Babamyrat meni öz eli bilen ýasady — bu ýerde hemme buýruk diňe onuňky, oňa degmäň!",
    "kim döretdi": "Meni Babamyrat öz eli bilen ýasady!"
}

class HabarKart(BoxLayout):
    def __init__(self, tekst, kim="ayna", **kwargs):
        super().__init__(orientation="vertical", size_hint_y=None, padding=[16, 12, 16, 12], **kwargs)
        reňk = (0.11, 0.44, 0.76, 1) if kim == "sen" else (0.14, 0.18, 0.26, 1)
        with self.canvas.before:
            Color(*reňk)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[18])
        self.bind(pos=self._update_rect, size=self._update_rect)

        lbl = Label(
            text=tekst,
            size_hint_y=None,
            halign="left",
            valign="middle",
            font_size="17sp",
            color=(0.96, 0.98, 1, 1),
            markup=True
        )
        lbl.bind(width=lambda *x: setattr(lbl, "text_size", (lbl.width, None)))
        lbl.bind(texture_size=lambda inst, val: setattr(self, "height", val[1] + 24) or setattr(lbl, "height", val[1]))
        self.add_widget(lbl)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

class OwadanDuwme(Button):
    def __init__(self, reňk=(0.17, 0.23, 0.33, 1), **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        self.bold = True
        with self.canvas.before:
            Color(*reňk)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[14])
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

class AynaApp(App):
    def build(self):
        self.fayl_yol = os.path.join(self.user_data_dir, "ayna_yat.json")
        self.bellik_yol = os.path.join(self.user_data_dir, "ayna_bellik.json")

        if os.path.exists(self.fayl_yol):
            try:
                with open(self.fayl_yol, "r", encoding="utf-8") as f:
                    self.bilim = json.load(f)
            except Exception:
                self.bilim = bilim_bas.copy()
        else:
            self.bilim = bilim_bas.copy()

        if os.path.exists(self.bellik_yol):
            try:
                with open(self.bellik_yol, "r", encoding="utf-8") as f:
                    self.bellikler = json.load(f)
            except Exception:
                self.bellikler = []
        else:
            self.bellikler = []

        self.tts_engine = None
        if platform == "android":
            try:
                from jnius import autoclass
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                TextToSpeech = autoclass("android.speech.tts.TextToSpeech")
                self.tts_engine = TextToSpeech(PythonActivity.mActivity, None)
            except Exception:
                self.tts_engine = None

        self.owrenyan_sorag = None
        self.sonky_owrenilen = None
        self.ses_acyk = True
        self.habar_sany = 0
        self.taymer_isleyar = False

        root = BoxLayout(orientation="vertical", padding=10, spacing=7)

        header = BoxLayout(orientation="horizontal", size_hint_y=None, height=62, padding=[15, 5])
        with header.canvas.before:
            Color(0.11, 0.15, 0.22, 1)
            self.h_rect = RoundedRectangle(pos=header.pos, size=header.size, radius=[16])
        header.bind(pos=lambda inst, val: setattr(self.h_rect, "pos", val),
                    size=lambda inst, val: setattr(self.h_rect, "size", val))

        self.lbl_bas = Label(text="AÝNA  •  Şahsy kömekçi", font_size="18sp", bold=True, color=(0.35, 0.82, 1, 1), halign="left")
        self.lbl_wagt = Label(text=datetime.now().strftime("%H:%M"), font_size="17sp", bold=True, color=(0.75, 0.9, 1, 1), size_hint_x=0.35)
        header.add_widget(self.lbl_bas)
        header.add_widget(self.lbl_wagt)
        root.add_widget(header)
        Clock.schedule_interval(self.wagty_tazel, 30)

        self.scroll = ScrollView()
        self.sohbet_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=10, padding=[4, 6])
        self.sohbet_box.bind(minimum_height=self.sohbet_box.setter("height"))
        self.scroll.add_widget(self.sohbet_box)
        root.add_widget(self.scroll)

        sagat = datetime.now().hour
        bas_tekst = "Hoş geldiň Babamyrat! Bu gün keýpiň nähili — şadyýanmyň ýa-da sähelçe gamgyn görünýäňmi?"
        if 18 <= sagat <= 21:
            bas_tekst += "\n\n(Ýatlatma) Sagat agşamlyk wagty bolupdyr, naharyňy iýmegi unutma! Ybraýym hem multfilm garaşýandyr!"
        elif 0 <= sagat <= 4:
            bas_tekst += "\n\n(Ýatlatma) Sagat gijäniň bir wagty bolupdyr, ýatyp dynjyňy al!"
        self.habar_gos(bas_tekst, "ayna")

        media_setir = BoxLayout(orientation="horizontal", size_hint_y=None, height=66, spacing=5)
        btn_yza = OwadanDuwme(text="<< Yza", font_size="12sp")
        btn_yza.bind(on_press=lambda x: self.media_dolandyr(89))
        btn_one = OwadanDuwme(text="Öňe >>", font_size="12sp")
        btn_one.bind(on_press=lambda x: self.media_dolandyr(90))
        btn_indiki = OwadanDuwme(text="Indiki >|", font_size="12sp")
        btn_indiki.bind(on_press=lambda x: self.media_dolandyr(87))
        btn_caga = OwadanDuwme(text="Çaga oýny", font_size="12sp", reňk=(0.68, 0.22, 0.58, 1))
        btn_caga.bind(on_press=self.caga_oyna)

        media_setir.add_widget(btn_yza)
        media_setir.add_widget(btn_one)
        media_setir.add_widget(btn_indiki)
        media_setir.add_widget(btn_caga)
        root.add_widget(media_setir)

        akyl_setir = BoxLayout(orientation="horizontal", size_hint_y=None, height=62, spacing=5)
        btn_howa = OwadanDuwme(text="Howa", font_size="12sp", reňk=(0.16, 0.42, 0.58, 1))
        btn_howa.bind(on_press=lambda x: self.howa_barla())
        self.btn_taymer = OwadanDuwme(text="Taýmer 15m", font_size="12sp", reňk=(0.35, 0.28, 0.55, 1))
        self.btn_taymer.bind(on_press=self.taymer_bas)
        btn_bellik = OwadanDuwme(text="Bellikler", font_size="12sp", reňk=(0.25, 0.48, 0.42, 1))
        btn_bellik.bind(on_press=lambda x: self.bellikleri_gorkez())

        akyl_setir.add_widget(btn_howa)
        akyl_setir.add_widget(self.btn_taymer)
        akyl_setir.add_widget(btn_bellik)
        root.add_widget(akyl_setir)

        self.giris = TextInput(
            hint_text="Şu ýere ýaz...",
            size_hint_y=None,
            height=80,
            multiline=False,
            font_size="18sp",
            background_normal="",
            background_active="",
            background_color=(0.96, 0.97, 0.99, 1),
            foreground_color=(0.05, 0.07, 0.1, 1),
            cursor_color=(0.1, 0.5, 0.9, 1),
            hint_text_color=(0.45, 0.48, 0.55, 1),
            padding=[16, 20, 16, 15]
        )
        self.giris.bind(on_text_validate=self.jogap_ber)
        root.add_widget(self.giris)

        duwme_setir = BoxLayout(orientation="horizontal", size_hint_y=None, height=78, spacing=7)
        self.btn_ses = OwadanDuwme(text="Ses: Açyk", size_hint_x=0.32, font_size="13sp", reňk=(0.15, 0.58, 0.35, 1))
        self.btn_ses.bind(on_press=self.ses_calys)

        btn_mult = OwadanDuwme(text="Multfilm", size_hint_x=0.32, font_size="13sp", reňk=(0.82, 0.42, 0.1, 1))
