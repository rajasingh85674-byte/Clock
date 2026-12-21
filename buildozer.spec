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
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a
android.allow_backup = True
p4a.branch = master

android.api = 33
android.build_tools_version = 34.0.0

[buildozer]
log_level = 2
warn_on_root = 1