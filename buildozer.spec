[app]
title = DILIGENT SIGNAL GOLD
package.name = diligentsignalgold
package.domain = com.johnsonbolaji
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0
requirements = python3==3.11.6,hostpython3==3.11.6,kivy==2.3.0,kivymd==1.1.1,pillow,requests,urllib3,chardet,idna,certifi
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a
p4a.branch = master

[buildozer]
log_level = 2
warn_on_root = 1
