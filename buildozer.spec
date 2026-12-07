[app]

title = Ayna
package.name = ayna
package.domain = org.babamyrat

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf

version = 2.0

# Wersiýa belgisi goýman diňe kivy ýazyň, p4a özi gabat gelýänini saýlar
requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.permissions = INTERNET

# Default we durnukly SDK/NDK sazlamalary
android.api = 33
android.minapi = 21
android.accept_sdk_license = True

android.archs = arm64-v8a
android.allow_backup = True

[buildozer]

log_level = 2
warn_on_root = 1
