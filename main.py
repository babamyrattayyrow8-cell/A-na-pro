import json
import os
import random
import unicodedata
import webbrowser

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import platform


CAGA_GUYMENJE = [
    "Hany Ybraýym jan, eljagazlaryňy çarpyp gör!",
    "Güjük nähili ses edýär: haw-haw-haw!",
    "Pişik nähili ses edýär: miýaw-miýaw!",
    "Otly nädip gidýär: çuf-çuf-çuf!",
    "Sygyr nähili ses edýär: mööö-mööö!",
]

OYKE_JOGAPLARY = [
    "Men öýkeli! Ilki göwnümi al!",
    "Beýdip gödek gürlemeli däldiň!",
    "Aýnam diýip mylaýym gürle!",
]

BILIM_BAS = {
    "salam": "Salam Babamyrat! Işler şowly bolsun.",
    "aýnam": "How janym, diňleýärin!",
    "şadyýan": "Berekella! Şadyýan bolanyňa begenýärin!",
    "nähili": "Gowy-la, näme buýruk bar?",
    "oglum": "Seniň ogluň Ybraýým bar.",
    "kim döretdi": "Meni Babamyrat döretdi.",
}


def arassala(tekst):
    return " ".join(
        unicodedata.normalize("NFC", tekst).casefold().strip().split()
    )


class AynaApp(App):
    title = "Aýna"

    def build(self):
        self.bilim = BILIM_BAS.copy()
        self.bellikler = []
        self.oykeledi = False
        self.ses_acyk = True
        self.tts_engine = None
        self._speech_callback_bound = False
        self._recognizer_intent = None

        self.fayl_yol = os.path.join(
            self.user_data_dir, "ayna_yat.json"
        )
        self.bellik_yol = os.path.join(
            self.user_data_dir, "ayna_bellik.json"
        )

        layout = BoxLayout(
            orientation="vertical",
            padding=10,
            spacing=7,
        )

        self.scroll = ScrollView(do_scroll_x=False)
        self.tarih = Label(
            text="Hoş geldiň Babamyrat!\n",
            size_hint=(1, None),
            halign="left",
            valign="top",
            font_size="18sp",
        )
        self.tarih.bind(texture_size=self._taryh_uzalt)
        self.scroll.bind(width=self._taryh_ginislik)
        self.scroll.add_widget(self.tarih)
        layout.add_widget(self.scroll)

        main_buttons = BoxLayout(
            size_hint_y=None,
            height=58,
            spacing=5,
        )

        contact_btn = Button(
            text="Kontaktlar",
            background_color=(0.2, 0.5, 0.9, 1),
        )
        contact_btn.bind(on_press=lambda _instance: self.kontakty_gorkez())

        video_btn = Button(
            text="Wideo",
            background_color=(0.9, 0.5, 0.1, 1),
        )
        video_btn.bind(on_press=self.wideo_ac)

        child_btn = Button(
            text="Çaga oýny",
            background_color=(0.8, 0.3, 0.7, 1),
        )
        child_btn.bind(on_press=self.caga_oyna)

        main_buttons.add_widget(contact_btn)
        main_buttons.add_widget(video_btn)
        main_buttons.add_widget(child_btn)
        layout.add_widget(main_buttons)

        self.giris = TextInput(
            hint_text="Bu ýere ýaz...",
            size_hint_y=None,
            height=70,
            multiline=False,
            font_size="18sp",
        )
        self.giris.bind(on_text_validate=self.jogap_ber)
        layout.add_widget(self.giris)

        controls = BoxLayout(
            size_hint_y=None,
            height=58,
            spacing=5,
        )

        self.btn_ses = Button(text="Ses: Açyk")
        self.btn_ses.bind(on_press=self.ses_calys)

        microphone = Button(
            text="Gürle",
            background_color=(0.6, 0.25, 0.75, 1),
        )
        microphone.bind(on_press=self.sesli_dinle)

        send = Button(
            text="Iber",
            background_color=(0.1, 0.6, 0.85, 1),
        )
        send.bind(on_press=self.jogap_ber)

        controls.add_widget(self.btn_ses)
        controls.add_widget(microphone)
        controls.add_widget(send)
        layout.add_widget(controls)

        return layout

    def on_start(self):
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.maglumat_yukle()
        if platform == "android":
            self.android_tayynla()

    def on_stop(self):
        self.yat_sakla()
        self.bellik_sakla()

    def _taryh_uzalt(self, label, size):
        label.height = size[1] + 20
        Clock.schedule_once(
            lambda _dt: setattr(self.scroll, "scroll_y", 0),
            0,
        )

    def _taryh_ginislik(self, _scroll, width):
        self.tarih.width = width
        self.tarih.text_size = (max(0, width - 20), None)

    def habar_gos(self, tekst):
        self.tarih.text += "\n" + tekst + "\n"

    def yat_sakla(self):
        try:
            with open(
                self.fayl_yol,
                "w",
                encoding="utf-8",
            ) as file:
                json.dump(
                    self.bilim,
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
        except (OSError, TypeError):
            pass

    def bellik_sakla(self):
        try:
            with open(
                self.bellik_yol,
                "w",
                encoding="utf-8",
            ) as file:
                json.dump(
                    self.bellikler,
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
        except (OSError, TypeError):
            pass

    def maglumat_yukle(self):
        try:
            if os.path.exists(self.fayl_yol):
                with open(
                    self.fayl_yol,
                    "r",
                    encoding="utf-8",
                ) as file:
                    data = json.load(file)
                    if isinstance(data, dict):
                        self.bilim.update(data)

            if os.path.exists(self.bellik_yol):
                with open(
                    self.bellik_yol,
                    "r",
                    encoding="utf-8",
                ) as file:
                    data = json.load(file)
                    if isinstance(data, list):
                        self.bellikler = data
        except (OSError, ValueError, TypeError):
            pass

    def android_tayynla(self):
        try:
            from jnius import autoclass
            from android.permissions import (
                Permission,
                check_permission,
                request_permissions,
            )

            activity = (
                autoclass("org.kivy.android.PythonActivity").mActivity
            )
            TextToSpeech = autoclass(
                "android.speech.tts.TextToSpeech"
            )
            self.tts_engine = TextToSpeech(activity, None)

            rugsatlar = [
                Permission.RECORD_AUDIO,
                Permission.READ_CONTACTS,
            ]

            kem = [
                rugsat
                for rugsat in rugsatlar
                if not check_permission(rugsat)
            ]

            if kem:
                request_permissions(
                    kem,
                    self.rugsat_netijesi,
                )
        except Exception as exc:
            self.habar_gos(
                "Android sazlamasy açylmady: " + str(exc)
            )

    def rugsat_netijesi(self, _permissions, grants):
        if not grants:
            self.habar_gos("Käbir rugsatlar berilmedi.")

    def ses_calys(self, _instance):
        self.ses_acyk = not self.ses_acyk
        self.btn_ses.text = (
            "Ses: Açyk" if self.ses_acyk else "Ses: Ýapyk"
        )

    def sesli_ayt(self, tekst):
        if platform != "android" or not self.tts_engine:
            return
        try:
            self.tts_engine.speak(
                tekst,
                0,
                None,
                "ayna_cevap",
            )
        except Exception:
            pass

    def sesli_dinle(self, _instance):
        if platform != "android":
            self.habar_gos(
                "Sesli tanamak diňe Android enjamynda işleýär."
            )
            return

        try:
            from jnius import autoclass
            from android import activity
            from android.permissions import (
                Permission,
                check_permission,
                request_permissions,
            )

            if not check_permission(Permission.RECORD_AUDIO):
                request_permissions(
                    [Permission.RECORD_AUDIO],
                    self.ses_rugsat_netijesi,
                )
                return

            self._ses_basyarla(activity, autoclass)
        except Exception:
            self.habar_gos("Sesli tanama açylmady.")

    def ses_rugsat_netijesi(self, _permissions, grants):
        if grants and all(grants):
            try:
                from jnius import autoclass
                from android import activity
                self._ses_basyarla(activity, autoclass)
            except Exception:
                pass

    def _ses_basyarla(self, activity, autoclass):
        Intent = autoclass("android.content.Intent")
        RecognizerIntent = autoclass(
            "android.speech.RecognizerIntent"
        )
        PythonActivity = autoclass(
            "org.kivy.android.PythonActivity"
        )

        if not self._speech_callback_bound:
            activity.bind(on_activity_result=self.ses_netijesi)
            self._speech_callback_bound = True

        self._recognizer_intent = RecognizerIntent

        intent = Intent(
            RecognizerIntent.ACTION_RECOGNIZE_SPEECH
        )
        intent.putExtra(
            RecognizerIntent.EXTRA_LANGUAGE_MODEL,
            RecognizerIntent.LANGUAGE_MODEL_FREE_FORM,
        )
        intent.putExtra(
            RecognizerIntent.EXTRA_LANGUAGE,
            "tk-TM",
        )
        PythonActivity.mActivity.startActivityForResult(
            intent,
            1001,
        )

    def ses_netijesi(self, request_code, result_code, intent):
        if request_code != 1001:
            return

        if result_code == -1 and intent:
            results = intent.getStringArrayListExtra(
                self._recognizer_intent.EXTRA_RESULTS
            )
            if results and results.size() > 0:
                self.giris.text = str(results.get(0))
                self.jogap_ber(None)

    def wideo_ac(self, _instance=None):
        if platform == "android":
            webbrowser.open("https://www.youtube.com/")
        else:
            webbrowser.open("https://www.youtube.com/")
        self.habar_gos("Wideo sahypasyny açdym.")

    def caga_oyna(self, _instance=None):
        jogap = random.choice(CAGA_GUYMENJE)
        self.habar_gos("Aýna: " + jogap)
        if self.ses_acyk:
            self.sesli_ayt(jogap)

    def jogap_ber(self, _instance):
        sorag = self.giris.text.strip()
        if not sorag:
            return

        self.giris.text = ""
        self.habar_gos("Sen: " + sorag)
        key = arassala(sorag)

        if key in ("wideo", "multfilm"):
            self.wideo_ac()
            jogap = "Wideo sahypasyny açdym."

        elif key in ("kontaktlar", "kontakt"):
            jogap = self.kontakty_gorkez()

        elif key in ("çaga oýny", "caga oyny"):
            jogap = random.choice(CAGA_GUYMENJE)

        elif key.startswith("öwret ") or key.startswith("owret "):
            jogap = self._owret(sorag)

        elif key.startswith("bellik "):
            bellik = sorag.split(" ", 1)[1].strip()
            if bellik:
                self.bellikler.append(bellik)
                self.bellik_sakla()
            jogap = "Bellik saklandy."

        elif key in ("bellikler", "belliklerimi görkez"):
            jogap = "\n".join(
                f"{i + 1}. {x}"
                for i, x in enumerate(self.bellikler)
            ) or "Bellik ýok."

        elif any(word in key for word in ("samsyk", "akmak", "gödek")):
            self.oykeledi = True
            jogap = random.choice(OYKE_JOGAPLARY)

        elif self.oykeledi:
            jogap = random.choice(OYKE_JOGAPLARY)

        else:
            jogap = self._bilimden_jogap_tap(key)

        self.habar_gos("Aýna: " + jogap)
        if self.ses_acyk:
            self.sesli_ayt(jogap)

    def _bilimden_jogap_tap(self, key):
        for sorag in sorted(self.bilim, key=len, reverse=True):
            if arassala(sorag) in key:
                return self.bilim[sorag]
        return "Muny häzir bilemok."

    def _owret(self, tekst):
        if " " not in tekst:
            return "Şeýle ýaz: öwret sorag = jogap"

        mazmun = tekst.split(" ", 1)[1].strip()
        if "=" not in mazmun:
            return "Şeýle ýaz: öwret sorag = jogap"

        sorag, jogap = mazmun.split("=", 1)
        sorag = arassala(sorag)
        jogap = jogap.strip()

        if sorag and jogap:
            self.bilim[sorag] = jogap
            self.yat_sakla()
            return "Öwrendim!"

        return "Sorag we jogap boş bolmaly däl."

    def kontakty_gorkez(self):
        if platform != "android":
            return "Kontaktlar diňe Android enjamynda işleýär."

        try:
            from jnius import autoclass

            activity = (
                autoclass("org.kivy.android.PythonActivity").mActivity
            )
            resolver = activity.getContentResolver()
            Contracts = autoclass(
                "android.provider.ContactsContract$CommonDataKinds$Phone"
            )

            cursor = resolver.query(
                Contracts.CONTENT_URI,
                None,
                None,
                None,
                "display_name COLLATE NOCASE ASC",
            )

            names = {}
            while cursor.moveToNext():
                name_index = cursor.getColumnIndex(
                    Contracts.DISPLAY_NAME
                )
                number_index = cursor.getColumnIndex(
                    Contracts.NUMBER
                )
                name = cursor.getString(name_index)
                number = cursor.getString(number_index)

                if name and number:
                    names[str(name)] = str(number)

            cursor.close()

            if not names:
                return "Kontakt tapylmady."

            box = BoxLayout(
                orientation="vertical",
                padding=8,
                spacing=5,
            )
            scroll = ScrollView(do_scroll_x=False)
            buttons = BoxLayout(
                orientation="vertical",
                size_hint_y=None,
                spacing=5,
            )
            buttons.bind(minimum_height=buttons.setter("height"))

            popup = Popup(
                title="Kontakty saýla",
                content=scroll,
                size_hint=(0.9, 0.8),
            )

            for name, number in names.items():
                btn = Button(
                    text=name + "\n" + number,
                    size_hint_y=None,
                    height=70,
                )
                btn.bind(
                    on_press=lambda _btn, n=number, p=popup:
                    self.kontakty_jany_et(n, p)
                )
                buttons.add_widget(btn)

            scroll.add_widget(buttons)
            popup.open()
            return "Kontakt sanawyny açdym."

        except Exception as exc:
            return "Kontaktlary okap bolmady: " + str(exc)

    def kontakty_jany_et(self, number, popup):
        popup.dismiss()

        if platform != "android":
            return

        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            activity = (
                autoclass("org.kivy.android.PythonActivity").mActivity
            )
            intent = Intent(Intent.ACTION_DIAL)
            intent.setData(Uri.parse("tel:" + number))
            activity.startActivity(intent)
        except Exception as exc:
            self.habar_gos("Jaň açylmady: " + str(exc))


if __name__ == "__main__":
    AynaApp().run()
