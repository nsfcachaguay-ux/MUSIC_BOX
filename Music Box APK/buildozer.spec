[app]
title = Music Box
package.name = musicbox
package.domain = com.musicbox.app
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,json,txt,md,mp3,m4a,ogg,wav,lrc
services = music:background/music_service.py:foreground:sticky:foregroundServiceType=mediaPlayback
version = 2.5.1
requirements = python3==3.13.9,hostpython3==3.13.9,kivy==2.3.2,plyer>=2.1.0,ffpyplayer>=4.5.0,requests>=2.32.0,certifi>=2024.8.30
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,READ_MEDIA_AUDIO,READ_MEDIA_IMAGES,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,CAMERA,FOREGROUND_SERVICE,FOREGROUND_SERVICE_MEDIA_PLAYBACK,WAKE_LOCK
android.api = 35
android.minapi = 23
android.ndk = 27c
android.build_tools_version = 35.0.0
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
