import json
import os
import random
from datetime import datetime
from kivy.app import App
from kivy.clock import Clock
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
    "Horaz irden nädip gygyrýar? Kuk-ku-ri-kuuu! Oýanmak wagty boldy!"
]

oyke_jogaplar = [
    "Hmph! Men senden öýkeledim, gepleşemok! Ilki göwnümi al!",
    "Ýok, indi jogap bermerin... Beýdip gödek gürlemeli däldiň!",
    "Aýnam diýip mylaýym gürleýänçäň, men senden öýkeli!"
]

bilim_bas = {
    "salam": "Salam Babamyrat! Işler şowly bolsun, diňleýärin, näme buýruk bar?",
    "aýnam": "How janym, diňleýärin! Eliň işde bolsa arkaýyn gürle!",
    "aşykym": "How janym!",
    "şadyýan": "Berekella! Şadyýan bolanyňa menem begenýärin!",
    "gamgyn": "Haa, näme üçin gamgyn bolup otyrsyň? Gel, biraz degişeli!",
    "nähili": "Gowy-la, seniň täze buýruklaryňa garaşyp otyryn. Özüň we Ybraýym nähili?",
    "oglum": "Seniň 1,5 ýaşly ogluň Ybraýym bar!",
    "görogly": "Bilýän! Saňa Görogly dessany diňe aýdym-sazsyz görnüşde gerek!",
    "kitap": "Seniň halaýanyň fantastika dälmi? Harri Potter, Başsyz atly ýa-da Müň bir gije!",
    "ferma": "Uly jaýa 14-lik armatur ýeter, giň mihmanhana hökman 18-e 14 armatur goý!",
    "dostlarym bar": "Salam ýigitler! Babamyrat meni öz eli bilen ýasady!",
    "kim döretdi": "Meni Babamyrat öz eli bilen ýasady!"
}

class AynaApp(App):
    def build(self):
        self.tts_engine = None
        self.owrenyan_sorag = None
        self.sonky_owrenilen = None
        self.ses_acyk = True
        self.oykeledi = False
        self.nausnik_rejim = False
        self.bilim = bilim_bas.copy()
        self.bellikler = []

        layout = BoxLayout(orientation="vertical", padding=12, spacing=8)

        self.scroll = ScrollView()
        self.tarih = Label(
            text="Hoş geldiň Babamyrat! Diňleýärin, näme kömek gerek?\n",
            size_hint_y=None,
            halign="left",
            valign="top",
            font_size="18sp"
        )
        self.tarih.bind(texture_size=self.tarih.setter("size"))
        self.tarih.bind(width=lambda *x: setattr(self.tarih, "text_size", (self.tarih.width, None)))
        self.scroll.add_widget(self.tarih)
        layout.add_widget(self.scroll)

        media_setir = BoxLayout(orientation="horizontal", size_hint_y=None, height=65, spacing=5)
        btn_yza = Button(text="<< Yza", font_size="12sp")
        btn_yza.bind(on_press=lambda x: self.media_dolandyr(89))
        btn_one = Button(text="Öňe >>", font_size="12sp")
        btn_one.bind(on_press=lambda x: self.media_dolandyr(90))
        btn_indiki = Button(text="Indiki >|", font_size="12sp")
        btn_indiki.bind(on_press=lambda x: self.media_dolandyr(87))
        btn_caga = Button(text="Çaga oýny", font_size="12sp", background_color=(0.8, 0.3, 0.7, 1))
        btn_caga.bind(on_press=self.caga_oyna)

        media_setir.add_widget(btn_yza)
        media_setir.add_widget(btn_one)
        media_setir.add_widget(btn_indiki)
        media_setir.add_widget(btn_caga)
        layout.add_widget(media_setir)

        self.btn_nausnik = Button(
            text="Nauşnik režimi: Ýapyk",
            size_hint_y=None,
            height=65,
            font_size="14sp",
            background_color=(0.3, 0.35, 0.45, 1)
        )
        self.btn_nausnik.bind(on_press=self.nausnik_calys)
        layout.add_widget(self.btn_nausnik)

        self.giris = TextInput(
            hint_text="Şu ýere ýaz...",
            size_hint_y=None,
            height=85,
            multiline=False,
            font_size="18sp",
            background_normal="",
            background_active="",
            background_color=(1, 1, 1, 1),
            foreground_color=(0, 0, 0, 1)
        )
        self.giris.bind(on_text_validate=self.jogap_ber)
        layout.add_widget(self.giris)

        duwme_setir = BoxLayout(orientation="horizontal", size_hint_y=None, height=85, spacing=6)
        self.btn_ses = Button(text="Ses: Açyk", size_hint_x=0.25, font_size="12sp", background_color=(0.2, 0.7, 0.4, 1))
        self.btn_ses.bind(on_press=self.ses_calys)

        btn_mult = Button(text="Multfilm", size_hint_x=0.25, font_size="12sp", background_color=(0.9, 0.5, 0.1, 1))
        btn_mult.bind(on_press=self.multfilm_bas)

        btn_mik = Button(text="Gürle", size_hint_x=0.23, font_size="13sp", background_color=(0.6, 0.25, 0.75, 1))
        btn_mik.bind(on_press=self.sesli_dinle)

        btn_iber = Button(text="Iber", size_hint_x=0.27, font_size="15sp", background_color=(0.1, 0.6, 0.85, 1))
        btn_iber.bind(on_press=self.jogap_ber)

        duwme_setir.add_widget(self.btn_ses)
        duwme_setir.add_widget(btn_mult)
        duwme_setir.add_widget(btn_mik)
        duwme_setir.add_widget(btn_iber)
        layout.add_widget(duwme_setir)

        return layout

    def on_start(self):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            self.fayl_yol = os.path.join(self.user_data_dir, "ayna_yat.json")
            self.bellik_yol = os.path.join(self.user_data_dir, "ayna_bellik.json")
            if os.path.exists(self.fayl_yol):
                with open(self.fayl_yol, "r", encoding="utf-8") as f:
                    self.bilim = json.load(f)
            if os.path.exists(self.bellik_yol):
                with open(self.bellik_yol, "r", encoding="utf-8") as f:
                    self.bellikler = json.load(f)
        except Exception:
            pass

        if platform == "android":
            try:
                from jnius import autoclass
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                TextToSpeech = autoclass("android.speech.tts.TextToSpeech")
                self.tts_engine = TextToSpeech(PythonActivity.mActivity, None)
            except Exception:
                self.tts_engine = None

    def ekrany_oyar_sakla(self, acyk):
        if platform == "android":
            try:
                from jnius import autoclass
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                LayoutParams = autoclass("android.view.WindowManager$LayoutParams")
                win = PythonActivity.mActivity.getWindow()
                if acyk:
                    win.addFlags(LayoutParams.FLAG_KEEP_SCREEN_ON)
                else:
                    win.clearFlags(LayoutParams.FLAG_KEEP_SCREEN_ON)
            except Exception:
                pass

    def nausnik_calys(self, instance):
        self.nausnik_rejim = not self.nausnik_rejim
        if self.nausnik_rejim:
            self.btn_nausnik.text = "Nauşnik režimi: AÇYK"
            self.btn_nausnik.background_color = (0.15, 0.65, 0.45, 1)
            self.ekrany_oyar_sakla(True)
            jogap = "Nauşnik režimi ýakyldy! Telefony jübüňe sal, diňleýärin!"
            self.habar_gos(jogap)
            if self.ses_acyk:
                self.sesli_ayt(jogap)
            Clock.schedule_once(lambda dt: self.sesli_dinle(None), 4.0)
        else:
            self.btn_nausnik.text = "Nauşnik režimi: Ýapyk"
            self.btn_nausnik.background_color = (0.3, 0.35, 0.45, 1)
            self.ekrany_oyar_sakla(False)

    def sesli_dinle(self, instance):
        if platform == "android":
            try:
                from jnius import autoclass
                Intent = autoclass("android.content.Intent")
                RecognizerIntent = autoclass("android.speech.RecognizerIntent")
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                from android import activity

                def on_activity_result(request_code, result_code, intent):
                    if request_code == 1001:
                        if result_code == -1 and intent is not None:
                            results = intent.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
                            if results and results.size() > 0:
                                self.giris.text = str(results.get(0))
                                self.jogap_ber(None)
                                if self.nausnik_rejim:
                                    Clock.schedule_once(lambda dt: self.sesli_dinle(None), 4.0)
                                return
                        if self.nausnik_rejim:
                            Clock.schedule_once(lambda dt: self.sesli_dinle(None), 2.5)

                activity.bind(on_activity_result=on_activity_result)
                intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Aýna diňleýär...")
                PythonActivity.mActivity.startActivityForResult(intent, 1001)
            except Exception:
                self.habar_gos("Sesli tanama açylmady, ýazyp iber!")

    def habar_gos(self, tekst):
        self.tarih.text += f"\n{tekst}\n"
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
        
