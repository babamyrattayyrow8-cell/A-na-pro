[app]

title = Ayna
package.name = ayna
package.domain = org.babamyrat

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf

version = 2.0

# Gerekli kitaphanalar
requirements = python3,kivy==2.3.0

orientation = portrait
fullscreen = 0

android.permissions = INTERNET

# Durnukly API we täze NDK 26b sazlamasy
android.api = 33
android.minapi = 21
android.ndk = 26b
android.ndk_api = 21
android.accept_sdk_license = True

android.archs = arm64-v8a
android.allow_backup = True

[buildozer]

# Ýalňyşlygy doly görkezmek üçin 2 bolmaly
log_level = 2
warn_on_root = 1
