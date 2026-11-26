[app]
title = Descargador de Videos
package.name = descargadorvideos
package.domain = org.ejemplo
source.dir = .
source.include_exts = py
version = 1.0
requirements = python3,kivy,yt-dlp,certifi,openssl,sqlite3,android
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 33
android.minapi = 24
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
