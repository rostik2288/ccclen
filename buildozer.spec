[app]
title = Чистильщик
package.name = cleaner
package.domain = org.example
source.dir = .
source.include_exts = py
version = 1.0
requirements = python3,kivy,pyjnius
orientation = portrait
android.minapi = 24
android.permissions = QUERY_ALL_PACKAGES
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a

[buildozer]
log_level = 2
