import json
import os
import random
import unicodedata
import webbrowser

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.utils import platform


CAGA_GUYMENJE = [
    "Hany Ybraýym jan, eljagazlaryňy çarpyp gör bakaly: çapak-çapak-çapak! Berekella!",
    "Güjük nähili ses çykarýar? Haw-haw-haw! Ybraýym hem gaýtalasyn bakaly!",
    "Pişijek näme diýýär? Miýaw-miýaw! Ýumşajyk pişijek geldi!",
    "Otly nädip gidýär? Çuf-çuf-çuf, tu-tuuu! Ybraýym bilen syýahata gitdik!",
    "Sygyr näme diýýär? Mööö-mööö! Süýt içip uly ýigit bol, Ybraýym!",
    "Horaz irden nädip gygyrýar? Kuk-ku-ri-kuuu! Oýanmak wagty boldy!",
]

OYKE_JOGAPLARY = [
    "Hmph! Men senden öýkeledim, gepleşemok! Ilki göwnümi al!",
    "Ýok, indi jogap bermerin... Beýdip gödek gürlemeli däldiň!",
    "Aýnam diýip mylaýym gürleýänçäň, men senden öýkeli!",
]

BILIM_BAS = {
    "salam": "Salam Babamyrat! Işler şowly bolsun, diňleýärin, näme buýruk bar?",
    "aýnam": "How janym, diňleýärin! Eliň işde bolsa arkaýyn gürle!",
    "aşykym": "How janym!",
    "şadyýan": "Berekella! Şadyýan bolanyňa menem begenýärin!",
    "gamgyn": "Haa, näme üçin gamgyn bolup otyrsyň? Gel, biraz degişeli!",
    "nähili": "Gowy-la, täze buýruklaryňy diňlemäge taýýar. Özüň we Ybraýym nähili?",
    "oglum": "Seniň 1,5 ýaşly ogluň Ybraýym bar!",
    "görogly": "Bilýän! Saňa Görogly dessany diňe aýdym-sazsyz görnüşde gerek!",
    "kitap": "Seniň halaýanyň fantastika dälmi? Harri Potter, Başsyz atly ýa-da Müň bir gije!",
    "ferma": "Uly jaýyň gurluşygy üçin ölçegleri inžener bilen anykla; howpsuzlyk möhüm.",
    "dostlarym bar": "Salam ýigitler! Babamyrat meni öz eli bilen ýasady!",
    "kim döretdi": "Meni Babamyrat öz eli bilen ýasady!",
}


def arassala(tekst):
    """Teksti Türkmen harplaryny saklap deňeşdirmäge taýýarlaýar."""
    return " ".join(unicodedata.normalize("NFC", tekst).casefold().strip().split())


class AynaApp(App):
    title = "Aýna"

    def build(self):
        self.tts_engine = None
        self.bilim = BILIM_BAS.copy()
        self.bellikler = []
        self.owrenyan_sorag = None
        self.oykeledi = False
        self.ses_acyk = True
        self.nausnik_rejim = False
        self._speech_callback_bound = False
        self.fayl_yol = os.path.join(self.user_data_dir, "ayna_yat.json")
        self.bellik_yol = os.path.join(self.user_data_dir, "ayna_bellik.json")

        layout = BoxLayout(orientation="vertical", padding=10, spacing=7)
        self.scroll = ScrollView(do_scroll_x=False)
        self.tarih = Label(
            text="Hoş geldiň Babamyrat! Diňleýärin, näme kömek gerek?\n",
            size_hint=(1, None), halign="left", valign="top", font_size="18sp",
        )
        self.tarih.bind(texture_size=self._taryh_uzalt)
        self.scroll.bind(width=self._taryh_ginislik)
        self.scroll.add_widget(self.tarih)
        layout.add_widget(self.scroll)

        media_setir = BoxLayout(orientation="horizontal", size_hint_y=None, height=58, spacing=5)
        for at, kod in (("<< Yza", 89), ("Oýnat/Dur", 85), ("Indiki >|", 87)):
            btn = Button(text=at, font_size="12sp")
            btn.bind(on_press=lambda _btn, key=kod: self.media_dolandyr(key))
            media_setir.add_widget(btn)
        btn_caga = Button(text="Çaga oýny", font_size="12sp", background_color=(0.8, 0.3, 0.7, 1))
        btn_caga.bind(on_press=self.caga_oyna)
        media_setir.add_widget(btn_caga)
        layout.add_widget(media_setir)

        self.btn_nausnik = Button(
            text="Nauşnik režimi: Ýapyk", size_hint_y=None, height=55,
            font_size="14sp", background_color=(0.3, 0.35, 0.45, 1),
        )
        self.btn_nausnik.bind(on_press=self.nausnik_calys)
        layout.add_widget(self.btn_nausnik)

        self.giris = TextInput(
            hint_text="Şu ýere ýaz...", size_hint_y=None, height=70,
            multiline=False, font_size="18sp", background_normal="",
            background_active="", background_color=(1, 1, 1, 1),
            foreground_color=(0, 0, 0, 1),
        )
        self.giris.bind(on_text_validate=self.jogap_ber)
        layout.add_widget(self.giris)

        controls = BoxLayout(orientation="horizontal", size_hint_y=None, height=70, spacing=5)
        self.btn_ses = Button(text="Ses: Açyk", font_size="12sp", background_color=(0.2, 0.7, 0.4, 1))
        self.btn_ses.bind(on_press=self.ses_calys)
        btn_mult = Button(text="Multfilm", font_size="12sp", background_color=(0.9, 0.5, 0.1, 1))
        btn_mult.bind(on_press=self.multfilm_bas)
        btn_mik = Button(text="Gürle", font_size="13sp", background_color=(0.6, 0.25, 0.75, 1))
        btn_mik.bind(on_press=self.sesli_dinle)
        btn_iber = Button(text="Iber", font_size="15sp", background_color=(0.1, 0.6, 0.85, 1))
        btn_iber.bind(on_press=self.jogap_ber)
        for btn in (self.btn_ses, btn_mult, btn_mik, btn_iber):
            controls.add_widget(btn)
        layout.add_widget(controls)
        return layout

    def _taryh_uzalt(self, label, size):
        label.height = size[1] + 20
        Clock.schedule_once(lambda _dt: setattr(self.scroll, "scroll_y", 0), 0)

    def _taryh_ginislik(self, _scroll, width):
        self.tarih.width = width
        self.tarih.text_size = (max(0, width - 20), None)

    def on_start(self):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            if os.path.exists(self.fayl_yol):
                with open(self.fayl_yol, "r", encoding="utf-8") as file:
                    data = json.load(file)
                    if isinstance(data, dict):
                        self.bilim.update({str(k): str(v) for k, v in data.items()})
            if os.path.exists(self.bellik_yol):
                with open(self.bellik_yol, "r", encoding="utf-8") as file:
                    data = json.load(file)
                    if isinstance(data, list):
                        self.bellikler = [str(x) for x in data]
        except (OSError, ValueError, TypeError):
            self.habar_gos("Öňki maglumatlary okap bilmedim; dowam edip bolýar.")

        if platform == "android":
            try:
                from jnius import autoclass
                activity = autoclass("org.kivy.android.PythonActivity").mActivity
                tts = autoclass("android.speech.tts.TextToSpeech")
                self.tts_engine = tts(activity, None)
            except Exception:
                self.tts_engine = None

    def on_stop(self):
        self.yat_sakla()
        self.bellik_sakla()
        self.ekrany_oyar_sakla(False)

    def ekrany_oyar_sakla(self, acyk):
        if platform != "android":
            return
        try:
            from jnius import autoclass
            activity = autoclass("org.kivy.android.PythonActivity").mActivity
            params = autoclass("android.view.WindowManager$LayoutParams")
            window = activity.getWindow()
            if acyk:
                window.addFlags(params.FLAG_KEEP_SCREEN_ON)
            else:
                window.clearFlags(params.FLAG_KEEP_SCREEN_ON)
        except Exception:
            pass

    def nausnik_calys(self, _instance):
        self.nausnik_rejim = not self.nausnik_rejim
        if self.nausnik_rejim:
            self.btn_nausnik.text = "Nauşnik režimi: AÇYK"
            self.btn_nausnik.background_color = (0.15, 0.65, 0.45, 1)
            self.ekrany_oyar_sakla(True)
            jogap = "Nauşnik režimi ýakyldy. Diňlemek üçin Gürle düwmesine bas."
            self.habar_gos(jogap)
            self.sesli_ayt(jogap)
            Clock.schedule_once(lambda _dt: self.sesli_dinle(None), 2)
        else:
            self.btn_nausnik.text = "Nauşnik režimi: Ýapyk"
            self.btn_nausnik.background_color = (0.3, 0.35, 0.45, 1)
            self.ekrany_oyar_sakla(False)

    def sesli_dinle(self, _instance):
        if platform != "android":
            self.habar_gos("Sesli tanamak Android enjamynda elýeterlidir.")
            return
        try:
            from jnius import autoclass
            from android import activity
            from android.permissions import Permission, check_permission, request_permissions

            if not check_permission(Permission.RECORD_AUDIO):
                request_permissions([Permission.RECORD_AUDIO], self._mikrofon_rugsady)
                return
            self._ses_tanamagy_basla(activity, autoclass)
        except Exception:
            self.habar_gos("Sesli tanama açylmady. Mikrofona rugsady barla ýa-da ýazyp Iber.")

    def _mikrofon_rugsady(self, permissions, grants):
        if grants and all(grants):
            try:
                from jnius import autoclass
                from android import activity
                self._ses_tanamagy_basla(activity, autoclass)
            except Exception:
                self.habar_gos("Mikrofon açylmady.")
        else:
            self.habar_gos("Sesli tanamak üçin mikrofona rugsat gerek.")

    def _ses_tanamagy_basla(self, activity, autoclass):
        Intent = autoclass("android.content.Intent")
        RecognizerIntent = autoclass("android.speech.RecognizerIntent")
        PythonActivity = autoclass("org.kivy.android.PythonActivity")

        if not self._speech_callback_bound:
            activity.bind(on_activity_result=self._ses_netijesi)
            self._speech_callback_bound = True
        self._recognizer_intent = RecognizerIntent
        intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "tk-TM")
        intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Aýna diňleýär...")
        PythonActivity.mActivity.startActivityForResult(intent, 1001)

    def _ses_netijesi(self, request_code, result_code, intent):
        if request_code != 1001:
            return
        if result_code == -1 and intent is not None:
            results = intent.getStringArrayListExtra(self._recognizer_intent.EXTRA_RESULTS)
            if results and results.size() > 0:
                self.giris.text = str(results.get(0))
                self.jogap_ber(None)
                if self.nausnik_rejim:
                    Clock.schedule_once(lambda _dt: self.sesli_dinle(None), 2)
                return
        if self.nausnik_rejim:
            Clock.schedule_once(lambda _dt: self.sesli_dinle(None), 2)

    def habar_gos(self, tekst):
        self.tarih.text += f"\n{tekst}\n"

    def yat_sakla(self):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            with open(self.fayl_yol, "w", encoding="utf-8") as file:
                json.dump(self.bilim, file, ensure_ascii=False, indent=2)
        except (OSError, TypeError):
            pass

    def bellik_sakla(self):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            with open(self.bellik_yol, "w", encoding="utf-8") as file:
                json.dump(self.bellikler, file, ensure_ascii=False, indent=2)
        except (OSError, TypeError):
            pass

    def jogap_ber(self, _instance):
        sorag = self.giris.text.strip()
        if not sorag:
            return
        self.giris.text = ""
        self.habar_gos("Sen: " + sorag)
        key = arassala(sorag)

        if self.owrenyan_sorag:
            self.bilim[self.owrenyan_sorag] = sorag.strip()
            self.owrenyan_sorag = None
            self.yat_sakla()
            jogap = "Öwrendim we ýatda sakladym!"
        elif key.startswith("öwret ") or key.startswith("owret "):
            jogap = self._owret(sorag)
        elif key.startswith("bellik ") or key.startswith("ýatda sakla "):
            bellik = sorag.split(" ", 1)[1].strip() if " " in sorag else ""
            jogap = self._bellik_goş(bellik)
        elif key in ("bellikler", "belliklerimi görkez"):
            jogap = "\n".join(f"{i + 1}. {x}" for i, x in enumerate(self.bellikler))
            if not jogap:
                jogap = "Heniz bellik ýok. 'Bellik [tekst]' diýip ýaz."
        elif key in ("bellikleri arassala", "bellikleriň hemmesini poz"):
            self.bellikler = []
            self.bellik_sakla()
            jogap = "Bellikleriň hemmesi pozuldy."
        elif key in ("bagyşla", "bagysla", "aýnam", "aynam") and self.oykeledi:
            self.oykeledi = False
            jogap = "Bolýar, bagyşladym! Ýene dostlaşdyk."
        elif any(word in key for word in ("samsyk", "akmak", "gödek", "gödeklik")):
            self.oykeledi = True
            jogap = random.choice(OYKE_JOGAPLARY)
        elif self.oykeledi:
            jogap = random.choice(OYKE_JOGAPLARY)
        elif key in ("çaga oýny", "caga oyny", "oýun", "oyun"):
            jogap = random.choice(CAGA_GUYMENJE)
        elif key in ("multfilm", "wideo"):
            self.multfilm_bas(None)
            jogap = "Çaga üçin wideo sahypasyny açmaga synanyşdym."
        elif key in ("kömek", "kömekçi", "buýruklar", "help"):
            jogap = "Buýruklar: salam, nähili, çaga oýny, bellik [tekst], bellikler, öwret [sorag] = [jogap], multfilm."
        else:
            jogap = self._bilimden_jogap_tap(key)

        self.habar_gos("Aýna: " + jogap)
        if self.ses_acyk:
            self.sesli_ayt(jogap)

    def _bilimden_jogap_tap(self, key):
        for sorag in sorted(self.bilim, key=len, reverse=True):
            clean = arassala(sorag)
            if clean and clean in key:
                return self.bilim[sorag]
        return "Muny häzir bilemok. Öwretmek üçin 'öwret [sorag] = [jogap]' diýip ýaz."

    def _owret(self, tekst):
        mazmun = tekst.split(" ", 1)[1].strip() if " " in tekst else ""
        if "=" in mazmun:
            sorag, jogap = mazmun.split("=", 1)
            sorag, jogap = arassala(sorag), jogap.strip()
            if sorag and jogap:
                self.bilim[sorag] = jogap
                self.yat_sakla()
                return "Öwrendim we ýatda sakladym!"
            return "Sorag we jogap boş bolmaly däl."
        if mazmun:
            self.owrenyan_sorag = arassala(mazmun)
            return f"'{mazmun}' diýen soraga nähili jogap bermelidigimi ýaz."
        return "Şeýle ýaz: öwret [sorag] = [jogap]."

    def _bellik_goş(self, tekst):
        if not tekst:
            return "Bellik goşmak üçin 'Bellik [tekst]' diýip ýaz."
        self.bellikler.append(tekst)
        self.bellik_sakla()
        return "Bellik ýatda saklandy."

    def caga_oyna(self, _instance):
        jogap = random.choice(CAGA_GUYMENJE)
        self.habar_gos("Aýna: " + jogap)
        if self.ses_acyk:
            self.sesli_ayt(jogap)

    def ses_calys(self, _instance):
        self.ses_acyk = not self.ses_acyk
        self.btn_ses.text = "Ses: Açyk" if self.ses_acyk else "Ses: Ýapyk"
        self.btn_ses.background_color = (0.2, 0.7, 0.4, 1) if self.ses_acyk else (0.45, 0.45, 0.45, 1)

    def sesli_ayt(self, tekst):
        if platform == "android" and self.tts_engine is not None:
            try:
                self.tts_engine.speak(tekst, 0, None, "ayna_cevap")
            except Exception:
                pass

    def media_dolandyr(self, keycode):
        if platform != "android":
            self.habar_gos("Media dolandyryşy Android enjamynda işleýär.")
            return
        try:
            from jnius import autoclass
            activity = autoclass("org.kivy.android.PythonActivity").mActivity
            KeyEvent = autoclass("android.view.KeyEvent")
            manager = activity.getSystemService("audio")
            manager.dispatchMediaKeyEvent(KeyEvent(KeyEvent.ACTION_DOWN, keycode))
            manager.dispatchMediaKeyEvent(KeyEvent(KeyEvent.ACTION_UP, keycode))
        except Exception:
            self.habar_gos("Media dolandyryşy bu enjamda elýeterli däl.")

    def multfilm_bas(self, _instance):
        """YouTube Kids açýar; bu aýratynlyk üçin internet gerek."""
        url = "https://www.youtube.com/kids/"
        try:
            if platform == "android":
                from jnius import autoclass
                Intent = autoclass("android.content.Intent")
                Uri = autoclass("android.net.Uri")
                activity = autoclass("org.kivy.android.PythonActivity").mActivity
                activity.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
            else:
                webbrowser.open(url)
        except Exception:
            self.habar_gos("Wideo açylmady. Internet birikmesini barla.")


if __name__ == "__main__":
    AynaApp().run()
