[app]
title = Clock
package.name = clockapp
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 0.1
requirements = python3,kivy==2.3.0,requests,certifi,urllib3,idna,charset-normalizer
orientation = portrait
fullscreen = 0
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a
android.allow_backup = True
android.accept_sdk_license = True
android.sdk_path = /usr/local/lib/android/sdk
p4a.branch = master

[buildozer]
log_level = 2
warn_on_root = 1
