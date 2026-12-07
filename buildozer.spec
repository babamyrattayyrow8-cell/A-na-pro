[app]

title = Ayna
package.name = ayna
package.domain = org.babamyrat

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf

version = 2.0
icon.filename = %(source.dir)s/icon.png

# main.py üçin gerekli ähli kitaphanalar (pyjnius we android goşuldy)
requirements = python3,kivy==2.3.0,pyjnius,android

orientation = portrait
fullscreen = 0

# Ses, mikrofon, gulply ekran, jaň we kontakt rugsatnamalary
android.permissions = INTERNET,RECORD_AUDIO,WAKE_LOCK,FOREGROUND_SERVICE,SYSTEM_ALERT_WINDOW,CALL_PHONE,READ_CONTACTS,MODIFY_AUDIO_SETTINGS

# Durnukly API we NDK sazlamalary (gyzyl hata bermeýän wersiýalar)
android.api = 34
android.minapi = 21
android.ndk = 28b
android.ndk_api = 21
android.accept_sdk_license = True

# Redmi 14C telefonyňyz üçin dogry arhitektura
android.archs = arm64-v8a
android.allow_backup = True

[buildozer]

log_level = 2
warn_on_root = 1
