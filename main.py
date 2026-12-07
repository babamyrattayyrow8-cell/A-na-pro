import json
import os
import random
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.utils import platform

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

        layout = BoxLayout(orientation="vertical", padding=12, spacing=8)

        bas_lbl = Label(
            text=f"[b]AÝNA  •  {datetime.now().strftime('%H:%M')}[/b]",
            size_hint_y=None,
            height=48,
            font_size="19sp",
            color=(0.35, 0.85, 1, 1),
            markup=True
        )
        layout.add_widget(bas_lbl)

        self.scroll = ScrollView()
        self.tarih = Label(
            text="",
            size_hint_y=None,
            halign="left",
            valign="top",
            font_size="17sp",
            markup=True
        )
        self.tarih.bind(texture_size=self.tarih.setter("size"))
        self.tarih.bind(width=lambda *x: setattr(self.tarih, "text_size", (self.tarih.width, None)))
        self.scroll.add_widget(self.tarih)
        layout.add_widget(self.scroll)

        sagat = datetime.now().hour
        bas_tekst = "Hoş geldiň Babamyrat! Bu gün keýpiň nähili — şadyýanmyň ýa-da sähelçe gamgyn görünýäňmi?"
        if 18 <= sagat <= 21:
            bas_tekst += "\n(Ýatlatma) Sagat agşamlyk wagty bolupdyr, naharyňy iýmegi unutma! Ybraýym hem multfilm garaşýandyr!"
        elif 0 <= sagat <= 4:
            bas_tekst += "\n(Ýatlatma) Sagat gijäniň bir wagty bolupdyr, ýatyp dynjyňy al!"
        self.habar_gos(bas_tekst, "ayna")

        # 1-nji düwme setiri
        media_setir = BoxLayout(orientation="horizontal", size_hint_y=None, height=68, spacing=6)
        btn_yza = Button(text="<< Yza", font_size="12sp", background_color=(0.25, 0.35, 0.5, 1))
        btn_yza.bind(on_press=lambda x: self.media_dolandyr(89))
        btn_one = Button(text="Öňe >>", font_size="12sp", background_color=(0.25, 0.35, 0.5, 1))
        btn_one.bind(on_press=lambda x: self.media_dolandyr(90))
        btn_indiki = Button(text="Indiki >|", font_size="12sp", background_color=(0.25, 0.35, 0.5, 1))
        btn_indiki.bind(on_press=lambda x: self.media_dolandyr(87))
        btn_caga = Button(text="Çaga oýny", font_size="12sp", background_color=(0.8, 0.3, 0.7, 1))
        btn_caga.bind(on_press=self.caga_oyna)

        media_setir.add_widget(btn_yza)
        media_setir.add_widget(btn_one)
        media_setir.add_widget(btn_indiki)
        media_setir.add_widget(btn_caga)
        layout.add_widget(media_setir)

        # Ýazgy ýeri: ak fon, gara harplar
        self.giris = TextInput(
            hint_text="Şu ýere ýaz...",
            size_hint_y=None,
            height=85,
            multiline=False,
            font_size="18sp",
            background_normal="",
            background_active="",
            background_color=(1, 1, 1, 1),
            foreground_color=(0, 0, 0, 1),
            cursor_color=(0.1, 0.5, 0.9, 1),
            hint_text_color=(0.45, 0.45, 0.45, 1),
            padding=[15, 20, 15, 15]
        )
        self.giris.bind(on_text_validate=self.jogap_ber)
        layout.add_widget(self.giris)

        # 2-nji düwme setiri
        duwme_setir = BoxLayout(orientation="horizontal", size_hint_y=None, height=85, spacing=8)
        self.btn_ses = Button(text="Ses: Açyk", size_hint_x=0.32, font_size="13sp", background_color=(0.2, 0.7, 0.4, 1))
        self.btn_ses.bind(on_press=self.ses_calys)

        btn_mult = Button(text="Multfilm", size_hint_x=0.32, font_size="13sp", background_color=(0.9, 0.5, 0.1, 1))
        btn_mult.bind(on_press=self.multfilm_bas)

        btn_iber = Button(text="Iber", size_hint_x=0.36, font_size="16sp", background_color=(0.1, 0.6, 0.85, 1))
        btn_iber.bind(on_press=self.jogap_ber)

        duwme_setir.add_widget(self.btn_ses)
        duwme_setir.add_widget(btn_mult)
        duwme_setir.add_widget(btn_iber)
        layout.add_widget(duwme_setir)

        return layout

    def habar_gos(self, tekst, kim="ayna"):
        if kim == "sen":
            self.tarih.text += f"\n[color=#55bbff][b]Sen:[/b][/color] {tekst}\n"
        else:
            self.tarih.text += f"\n[color=#66eeaa][b]Aýna:[/b][/color] {tekst}\n"
        self.scroll.scroll_y = 0

    def yat_sakla(self):
        try:
            with open(self.fayl_yol, "w", encoding="utf-8") as f:
                json.dump(self.bilim, f, ensure_ascii=False)
        except Exception:
            pass

    def bellik_sakla(self):
        try:
            with open(self.bellik_yol, "w", encoding="utf-8") as f:
                json.dump(self.bellikler, f, ensure_ascii=False)
        except Exception:
            pass

    def bellikleri_gorkez(self):
        if not self.bellikler:
            jogap = "Häzirlikçe bellik depderçäň boş. Täze bellik goşmak üçin «Bellik: ertir sement almaly» diýip ýaz!"
        else:
            sanaw = "\n".join(f"{i+1}. {b}" for i, b in enumerate(self.bellikler))
            jogap = f"Seniň bellikleriň:\n{sanaw}"
        self.habar_gos(jogap, "ayna")
        if self.ses_acyk:
            self.sesli_ayt(jogap)

    def sesli_ayt(self, tekst):
        if self.tts_engine is not None:
            try:
                arassa_ses = "".join(c for c in tekst if c.isalnum() or c in " .,!?-äöüýňşžçÄÖÜÝŇŞŽÇ")
                self.tts_engine.speak(arassa_ses, 0, None, None)
            except Exception:
                pass

    def media_dolandyr(self, kod):
        if platform == "android":
            try:
                from jnius import autoclass
                Context = autoclass("android.content.Context")
                KeyEvent = autoclass("android.view.KeyEvent")
                SystemClock = autoclass("android.os.SystemClock")
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                audio_manager = PythonActivity.mActivity.getSystemService(Context.AUDIO_SERVICE)
                now = SystemClock.uptimeMillis()
                audio_manager.dispatchMediaKeyEvent(KeyEvent(now, now, 0, kod, 0))
                audio_manager.dispatchMediaKeyEvent(KeyEvent(now, now, 1, kod, 0))
            except Exception:
                pass

    def programma_ac(self, paket_atlary):
        if platform == "android":
            try:
                from jnius import autoclass
