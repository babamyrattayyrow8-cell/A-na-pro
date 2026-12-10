[app]
title = Ayna
package.name = ayna
package.domain = org.babamyrat
source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,json,atlas
version = 1.1.0
requirements = python3,kivy,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,RECORD_AUDIO,READ_CONTACTS,CALL_PHONE,READ_PHONE_STATE,ANSWER_PHONE_CALLS
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
