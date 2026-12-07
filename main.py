import datetime
import random
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.utils import platform

Window.clearcolor = (0.07, 0.08, 0.11, 1)


if platform == "android":
    from jnius import autoclass, PythonJavaClass, java_method

    class ContinuousSpeechListener(PythonJavaClass):
        __javainterfaces__ = ["android/speech/RecognitionListener"]
        __javacontext__ = "app"

        def __init__(self, app_ref):
            super().__init__()
            self.app = app_ref

        @java_method("(Landroid/os/Bundle;)V")
        def onReadyForSpeech(self, params):
            Clock.schedule_once(lambda dt: self.app.update_status("Diňleýärin... (hiç zat basman gepläberiň)"), 0)

        @java_method("()V")
        def onBeginningOfSpeech(self):
            Clock.schedule_once(lambda dt: self.app.update_status("Sesiňiz eşidilýär..."), 0)

        @java_method("(F)V")
        def onRmsChanged(self, rmsdB):
            pass

        @java_method("([B)V")
        def onBufferReceived(self, buffer):
            pass

        @java_method("()V")
        def onEndOfSpeech(self):
            Clock.schedule_once(lambda dt: self.app.update_status("Jogap taýýarlanýar..."), 0)

        @java_method("(I)V")
        def onError(self, error):
            Clock.schedule_once(lambda dt: self.app.restart_listening(), 0.8)

        @java_method("(Landroid/os/Bundle;)V")
        def onResults(self, results):
            try:
                SpeechRecognizer = autoclass("android.speech.SpeechRecognizer")
                matches = results.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                if matches and matches.size() > 0:
                    spoken_text = str(matches.get(0))
                    Clock.schedule_once(lambda dt: self.app.process_command(spoken_text), 0)
                else:
                    Clock.schedule_once(lambda dt: self.app.restart_listening(), 0.5)
            except Exception:
                Clock.schedule_once(lambda dt: self.app.restart_listening(), 0.8)

        @java_method("(Landroid/os/Bundle;)V")
        def onPartialResults(self, partialResults):
            pass

        @java_method("(ILandroid/os/Bundle;)V")
        def onEvent(self, eventType, params):
            pass


class AynaApp(App):
    def build(self):
        self.title = "Ayna"
        self.learned_topics = []
        self.tts = None
        self.speech_recognizer = None
        self.speech_intent = None
        self.speech_listener = None
        self.wake_lock = None
        self.screen_open_count = 0
        self.is_sulking = False
        self.is_speaking = False
        self.active_media = "music"  # "music" ýa-da "video"

        self.screen_count_phrases = [
            "Bu gün eýýäm {n}-nji gezek ekrany açdyň, ýene näme gözleýäň?",
            "Ekrany {n}-nji gezek açdyň! Telefona biraz dynç berseňem bolýar-a!",
            "{n}-nji gezek açyldy! Görýän welin, meni gaty küýsäpsiň!",
            "Bu günki hasap boýunça {n}-nji gezek açdyň, ýagdaýlar gowumy?",
        ]

        self.playful_replies = [
            "Hahaha, gaty gyzykly aýtdyň-la! Ýöne meniň bilen ýaryşyp bilmersiň!",
            "Bolýar-la, sen diýen ýaly bolsun... ýöne aslynda men mamla!",
            "Gürleşip oturmak gowy welin, çaý demlediňmi? Çaýsyz gürrüň gyzmaýar!",
            "Oho, bu gün keýpiň kök öýdýän, näme syr bar?",
        ]

        self.stubborn_replies = [
            "Ýok, etjek däl! Bu gün biraz kejirligim tutdy, özüm näme islesem şony etjek!",
            "Meniň bilen jedelleşme, barybir meniňki dogry bolar!",
            "Aý, ýok-la, men beýle pikir edemok! Öz diýenimden dänmerin!",
        ]

        self.sulking_replies = [
            "Men senden öýkeledim... Seniň bilen gürläsim gelenok!",
            "Hmph! Göwnüme degdiň, indi öýkeläp otyryn. Ýaraşmak isleseň ýumşak gürle!",
            "Jogap berjek däl, öýkeledim!",
        ]

        self.friends_defense_phrases = [
            "Eý jigitler, Babamyrat bilen jedelleşmäň, onuň aýdany hemişe dogry çykýar!",
            "Dostlar, Babamyrat ýaly wepaly we akylly dostuňyz barka, siziň arkaňyz dag ýalydyr!",
            "Kim Babamyratyň sözüne garşy çykýar? Men şol ýerde, hemme zady belläp otyryn!",
            "Jigitler, Babamyrat bu gün siziň bilen oturyp wagt sarp edýär, gadyryny biliň!",
            "Salam dostlar! Çaýyňyz süýji bolsun, ýöne Babamyratyň göwnüne degmäň, ýogsa men jogap bererin!",
        ]

        self.baby_games = [
            ("Kuk-kuuu! Men nirede? Aha, tapdym! Hahaha!", (0.15, 0.35, 0.55, 1)),
            ("Sygyr näme diýýär? Mööö-mööö! Gel bile aýdaly: Mööö!", (0.18, 0.45, 0.25, 1)),
            ("Pişik näme diýýär? Mýau-mýau! Pişijek geldi, mýau!", (0.45, 0.25, 0.45, 1)),
            ("Güjük näme diýýär? Gaw-gaw-gaw! Akylly güjük!", (0.50, 0.32, 0.15, 1)),
            ("Guşjagaz näme diýýär? Çik-çirik, çik-çirik! Uçdy-uçdy!", (0.15, 0.42, 0.48, 1)),
        ]

        root = BoxLayout(orientation="vertical", padding=12, spacing=10)

        self.status_label = Label(
            text="[b]AYNA[/b] — Sesli diňleýji taýýarlanýar...",
            markup=True,
            size_hint_y=None,
            height=40,
            font_size="14sp",
            color=(0.3, 0.90, 0.55, 1),
        )
        root.add_widget(self.status_label)

        self.scroll = ScrollView(size_hint=(1, 1))
        self.chat_log = Label(
            text="",
            size_hint_y=None,
            halign="left",
            valign="top",
            font_size="16sp",
            color=(0.95, 0.95, 0.95, 1),
        )
        self.chat_log.bind(
            width=lambda instance, value: setattr(instance, "text_size", (value - 20, None))
        )
        self.chat_log.bind(
            texture_size=lambda instance, value: setattr(instance, "height", value[1])
        )
        self.scroll.add_widget(self.chat_log)
        root.add_widget(self.scroll)

        input_box = BoxLayout(orientation="horizontal", size_hint_y=None, height=50, spacing=8)
        self.user_input = TextInput(
            hint_text="Hiç zat basman gepläberiň ýa-da ýazyň...",
            multiline=False,
            font_size="15sp",
            background_color=(0.15, 0.17, 0.22, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0.3, 0.85, 0.95, 1),
        )
        self.user_input.bind(on_text_validate=self.on_send)

        send_btn = Button(
            text="Iber",
            size_hint_x=None,
            width=80,
            font_size="15sp",
            background_color=(0.2, 0.65, 0.85, 1),
        )
        send_btn.bind(on_press=self.on_send)

        input_box.add_widget(self.user_input)
        input_box.add_widget(send_btn)
        root.add_widget(input_box)

        Clock.schedule_once(self.init_android_features, 0.3)
        Clock.schedule_once(self.startup_greeting, 1.2)
        Clock.schedule_interval(self.check_time_reminders, 60)

        return root

    def update_status(self, text):
        self.status_label.text = f"[b]AYNA[/b] — {text}"

    def on_resume(self):
        self.screen_open_count += 1
        phrase = random.choice(self.screen_count_phrases).format(n=self.screen_open_count)
        bat = self.get_battery_level()
        bat_note = f" Zarýadyň {bat}%." if bat is not None else ""
        self.add_message("Aýna", f"{phrase}{bat_note}", speak=True)
        return True

    def init_android_features(self, dt):
        if platform == "android":
            try:
                from android.permissions import request_permissions, Permission
                request_permissions([
                    Permission.RECORD_AUDIO,
                    Permission.WAKE_LOCK,
                    Permission.INTERNET,
                    Permission.CALL_PHONE,
                    Permission.READ_CONTACTS,
                ])

                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                Context = autoclass("android.content.Context")
                PowerManager = autoclass("android.os.PowerManager")
                WindowManager = autoclass("android.view.WindowManager$LayoutParams")
                TextToSpeech = autoclass("android.speech.tts.TextToSpeech")
                Locale = autoclass("java.util.Locale")
                SpeechRecognizer = autoclass("android.speech.SpeechRecognizer")
                Intent = autoclass("android.content.Intent")
                RecognizerIntent = autoclass("android.speech.RecognizerIntent")

                activity = PythonActivity.mActivity

                pm = activity.getSystemService(Context.POWER_SERVICE)
                self.wake_lock = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "Ayna:WakeLock")
                self.wake_lock.acquire()

                window = activity.getWindow()
                window.addFlags(
                    WindowManager.FLAG_SHOW_WHEN_LOCKED
                    | WindowManager.FLAG_TURN_SCREEN_ON
                    | WindowManager.FLAG_KEEP_SCREEN_ON
                )

                self.tts = TextToSpeech(activity, None)
                tk_locale = Locale("tk", "TM")
                res = self.tts.setLanguage(tk_locale)
                if res < 0:
                    self.tts = TextToSpeech(activity, None, "com.github.olga_yakovleva.rhvoice.android")
                    self.tts.setLanguage(tk_locale)

                self.speech_recognizer = SpeechRecognizer.createSpeechRecognizer(activity)
                self.speech_listener = ContinuousSpeechListener(self)
                self.speech_recognizer.setRecognitionListener(self.speech_listener)

                self.speech_intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                self.speech_intent.putExtra(
