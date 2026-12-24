#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор нативного Android-приложения «Д10 Світло» v1.2.0 (versionCode = 8)
Package: ua.dnipro.d10svitlo

Что нового в v1.2.0 (build 8):
- Автоматическая проверка обновлений приложения через Cloudflare (/api/state -> app_release):
  если вышла новая версия (remote versionCode > установленного), сверху главного экрана
  появляется мягкая аккуратная плашка «✨ Доступне оновлення v... — Оновити» (1 клик поверх
  благодаря постоянной подписи из v1.1.2, можно закрыть крестиком).
- В функции «Поділитися» добавлена ссылка на живую веб-визитку дома https://d10-svitlo.st-pt.workers.dev.
- Сохранены все функции v1.1.2: постоянная подпись APK, 2 линии (Лінія 1 / Лінія 2 — Варіант Б),
  мягкая палитра «М'яко ★», виджет 4x1 Glass, целые вольты и чистые настройки (4 тумблера).
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_DIR = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (REPO_ROOT / "android_build")

FILES: dict[str, str] = {}


# ---------------------------------------------------------------------------
# 1. Gradle конфигурация (зеркало Google Cloud Maven Central + постоянная подпись)
# ---------------------------------------------------------------------------
FILES["gradle.properties"] = """org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.enableJetifier=false
kotlin.code.style=official
android.nonTransitiveRClass=true
"""

FILES["settings.gradle.kts"] = """pluginManagement {
    repositories {
        maven {
            url = uri("https://maven-central.storage-download.googleapis.com/maven2/")
        }
        maven {
            url = uri("https://maven-central-eu.storage-download.googleapis.com/maven2/")
        }
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        maven {
            url = uri("https://maven-central.storage-download.googleapis.com/maven2/")
        }
        maven {
            url = uri("https://maven-central-eu.storage-download.googleapis.com/maven2/")
        }
        google()
        mavenCentral()
    }
}

rootProject.name = "D10Svitlo"
include(":app")
"""

FILES["build.gradle.kts"] = """plugins {
    id("com.android.application") version "8.5.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
}
"""

FILES["app/proguard-rules.pro"] = """-keep class ua.dnipro.d10svitlo.** { *; }
"""

FILES["app/build.gradle.kts"] = """plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "ua.dnipro.d10svitlo"
    compileSdk = 34

    defaultConfig {
        applicationId = "ua.dnipro.d10svitlo"
        minSdk = 26
        targetSdk = 34
        versionCode = 8
        versionName = "1.2.0"
    }

    signingConfigs {
        create("release") {
            val ksPath = System.getenv("SIGNING_KEYSTORE_PATH")
            val ksPass = System.getenv("SIGNING_STORE_PASSWORD")
            val ksAlias = System.getenv("SIGNING_KEY_ALIAS")
            if (!ksPath.isNullOrBlank() && !ksPass.isNullOrBlank() && !ksAlias.isNullOrBlank()) {
                storeFile = file(ksPath)
                storePassword = ksPass
                keyAlias = ksAlias
                keyPassword = System.getenv("SIGNING_KEY_PASSWORD")?.takeIf { it.isNotBlank() } ?: ksPass
                storeType = "PKCS12"
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            val hasReleaseKey = !System.getenv("SIGNING_KEYSTORE_PATH").isNullOrBlank()
            signingConfig = signingConfigs.getByName(if (hasReleaseKey) "release" else "debug")
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
        debug {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("com.google.android.material:material:1.11.0")
    implementation("androidx.work:work-runtime-ktx:2.9.0")
    implementation("androidx.swiperefreshlayout:swiperefreshlayout:1.1.0")
}
"""

# ---------------------------------------------------------------------------
# 2. AndroidManifest.xml
# ---------------------------------------------------------------------------
FILES["app/src/main/AndroidManifest.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />

    <application
        android:allowBackup="true"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="true"
        android:theme="@style/Theme.D10Svitlo">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTop">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <receiver
            android:name=".SvitloWidgetProvider"
            android:exported="true"
            android:label="@string/widget_name">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
            </intent-filter>
            <meta-data
                android:name="android.appwidget.provider"
                android:resource="@xml/widget_svitlo_info" />
        </receiver>

    </application>
</manifest>
"""

# ---------------------------------------------------------------------------
# 3. Ресурсы: strings, мягкая палитра «М'яко ★» (Light + Dark), themes, drawables
# ---------------------------------------------------------------------------
FILES["app/src/main/res/values/strings.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">Д10 Світло</string>
    <string name="widget_name">Д10 Світло • Статус і напруга</string>
    <string name="widget_desc">Статус світла ДТЕК (Лінія 1 / 2) та поточна напруга вдома</string>
</resources>
"""

FILES["app/src/main/res/values/colors.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <!-- Светлая тема — палитра «М'яко ★» -->
    <color name="bg_screen">#F1F4F8</color>
    <color name="bg_card">#FAFBFD</color>
    <color name="bg_inner">#E4EAF2</color>
    <color name="bg_nav">#FAFBFD</color>
    <color name="bg_volt_strip">#EAEFF5</color>
    <color name="stroke_card">#D9E1EC</color>
    <color name="divider_subtle">#E3E9F1</color>
    <color name="text_primary">#243042</color>
    <color name="text_secondary">#66758A</color>
    <color name="text_muted">#8B98AB</color>
    <color name="brick_current_ring">#243042</color>
    <color name="brick_text">#F8FAFC</color>

    <!-- Мягкая семантическая палитра -->
    <color name="mint">#2F8F84</color>
    <color name="mint_text">#2A8278</color>
    <color name="terracotta">#BA5C5C</color>
    <color name="terracotta_text">#B55757</color>
    <color name="ochre">#C29848</color>
    <color name="volt_green">#2E9958</color>
    <color name="volt_red">#D45B5B</color>
    <color name="volt_gray">#6E7C90</color>
    <color name="switch_on">#2E9958</color>
    <color name="switch_off">#94A3B8</color>
    <color name="update_bg">#192F8F84</color>

    <!-- Виджет Glass (светлая тема) -->
    <color name="widget_bg">#EBF6F8FB</color>
    <color name="widget_stroke">#D5DEE9</color>
    <color name="widget_text_primary">#243042</color>
    <color name="widget_text_secondary">#5B6B80</color>
    <color name="widget_pill_green_bg">#222E9958</color>
    <color name="widget_pill_red_bg">#22D45B5B</color>
    <color name="widget_pill_gray_bg">#226E7C90</color>
</resources>
"""

FILES["app/src/main/res/values-night/colors.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <!-- Тёмная тема — палитра «М'яко ★» (спокойная для глаз) -->
    <color name="bg_screen">#121829</color>
    <color name="bg_card">#1A2236</color>
    <color name="bg_inner">#222B42</color>
    <color name="bg_nav">#161D30</color>
    <color name="bg_volt_strip">#141B2D</color>
    <color name="stroke_card">#28334D</color>
    <color name="divider_subtle">#232D45</color>
    <color name="text_primary">#DCE3EE</color>
    <color name="text_secondary">#8B99B0</color>
    <color name="text_muted">#697791</color>
    <color name="brick_current_ring">#DCE3EE</color>
    <color name="brick_text">#EBF0F7</color>

    <!-- Мягкая семантическая палитра -->
    <color name="mint">#2D8A80</color>
    <color name="mint_text">#4CA89E</color>
    <color name="terracotta">#B55757</color>
    <color name="terracotta_text">#D27979</color>
    <color name="ochre">#C29A4E</color>
    <color name="volt_green">#46B975</color>
    <color name="volt_red">#E06C6C</color>
    <color name="volt_gray">#8B96A8</color>
    <color name="switch_on">#46B975</color>
    <color name="switch_off">#475569</color>
    <color name="update_bg">#242D8A80</color>

    <!-- Виджет Glass (тёмная тема) -->
    <color name="widget_bg">#E01A2236</color>
    <color name="widget_stroke">#30CBD5E1</color>
    <color name="widget_text_primary">#DCE3EE</color>
    <color name="widget_text_secondary">#8B99B0</color>
    <color name="widget_pill_green_bg">#2946B975</color>
    <color name="widget_pill_red_bg">#29E06C6C</color>
    <color name="widget_pill_gray_bg">#3364748B</color>
</resources>
"""

FILES["app/src/main/res/values/themes.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.D10Svitlo" parent="Theme.Material3.DayNight.NoActionBar">
        <item name="android:windowBackground">@color/bg_screen</item>
        <item name="android:statusBarColor">@color/bg_screen</item>
        <item name="android:navigationBarColor">@color/bg_nav</item>
        <item name="android:windowLightStatusBar">true</item>
        <item name="colorPrimary">@color/mint</item>
    </style>
</resources>
"""

FILES["app/src/main/res/values-night/themes.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.D10Svitlo" parent="Theme.Material3.DayNight.NoActionBar">
        <item name="android:windowBackground">@color/bg_screen</item>
        <item name="android:statusBarColor">@color/bg_screen</item>
        <item name="android:navigationBarColor">@color/bg_nav</item>
        <item name="android:windowLightStatusBar">false</item>
        <item name="colorPrimary">@color/mint</item>
    </style>
</resources>
"""

FILES["app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
"""

FILES["app/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
"""

FILES["app/src/main/res/drawable/ic_launcher_background.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#121829"
        android:pathData="M0,0h108v108h-108z" />
    <path
        android:fillColor="#1E2C4A"
        android:pathData="M54,12 A42,42 0 1,1 53.99,12 Z" />
</vector>
"""

FILES["app/src/main/res/drawable/ic_launcher_foreground.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#00000000"
        android:strokeColor="#2D8A80"
        android:strokeWidth="2.5"
        android:pathData="M54,22 A32,32 0 1,1 53.99,22 Z" />
    <path
        android:fillColor="#E5A23C"
        android:pathData="M58,28 L37,57 L52,57 L47,80 L71,50 L56,50 Z" />
    <path
        android:fillColor="#2D8A80"
        android:pathData="M58,28 L56,50 L71,50 Z"
        android:fillAlpha="0.35" />
</vector>
"""

FILES["app/src/main/res/drawable/bg_card.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/bg_card" />
    <stroke android:width="1dp" android:color="@color/stroke_card" />
    <corners android:radius="18dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_update_banner.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/update_bg" />
    <stroke android:width="1dp" android:color="@color/mint" />
    <corners android:radius="16dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_icon_btn.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/bg_card" />
    <stroke android:width="1dp" android:color="@color/stroke_card" />
    <corners android:radius="12dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_pill_subtle.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/bg_inner" />
    <corners android:radius="999dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_pill_small.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/bg_inner" />
    <corners android:radius="6dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_time_pill.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/bg_inner" />
    <corners android:radius="12dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_segment_container.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/bg_volt_strip" />
    <stroke android:width="1dp" android:color="@color/divider_subtle" />
    <corners android:radius="12dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_segment_active.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/mint" />
    <corners android:radius="9dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_line_active.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/bg_inner" />
    <stroke android:width="1dp" android:color="@color/stroke_card" />
    <corners android:radius="13dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_now_row_off.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#22B55757" />
    <stroke android:width="1.2dp" android:color="@color/terracotta" />
    <corners android:radius="12dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_now_row_on.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#222D8A80" />
    <stroke android:width="1.2dp" android:color="@color/mint" />
    <corners android:radius="12dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_bar_mint.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <size android:width="4dp" android:height="38dp" />
    <solid android:color="@color/mint" />
    <corners android:radius="4dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_bar_terracotta.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <size android:width="4dp" android:height="38dp" />
    <solid android:color="@color/terracotta" />
    <corners android:radius="4dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_bar_red.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <size android:width="4dp" android:height="38dp" />
    <solid android:color="@color/volt_red" />
    <corners android:radius="4dp" />
</shape>
"""

FILES["app/src/main/res/drawable/dot_mint.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="@color/mint" />
</shape>
"""

FILES["app/src/main/res/drawable/dot_terracotta.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="@color/terracotta" />
</shape>
"""

FILES["app/src/main/res/drawable/dot_red.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="@color/volt_red" />
</shape>
"""

FILES["app/src/main/res/drawable/dot_ochre.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="@color/ochre" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_widget_glass.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/widget_bg" />
    <stroke android:width="1dp" android:color="@color/widget_stroke" />
    <corners android:radius="20dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_widget_pill_green.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/widget_pill_green_bg" />
    <stroke android:width="1dp" android:color="@color/volt_green" />
    <corners android:radius="999dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_widget_pill_red.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/widget_pill_red_bg" />
    <stroke android:width="1dp" android:color="@color/volt_red" />
    <corners android:radius="999dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_widget_pill_gray.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/widget_pill_gray_bg" />
    <stroke android:width="1dp" android:color="@color/volt_gray" />
    <corners android:radius="999dp" />
</shape>
"""

FILES["app/src/main/res/drawable/ic_share.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="20dp"
    android:height="20dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="#00000000"
        android:strokeColor="@color/text_primary"
        android:strokeWidth="2"
        android:strokeLineCap="round"
        android:strokeLineJoin="round"
        android:pathData="M12,3v12M8,7l4,-4 4,4M4,13v5a2,2 0 0,0 2,2h12a2,2 0 0,0 2,-2v-5" />
</vector>
"""

FILES["app/src/main/res/drawable/ic_refresh.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="20dp"
    android:height="20dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="#00000000"
        android:strokeColor="@color/text_primary"
        android:strokeWidth="2.1"
        android:strokeLineCap="round"
        android:strokeLineJoin="round"
        android:pathData="M21,12a9,9 0 1,1 -2.64,-6.36M21,3v6h-6" />
</vector>
"""

FILES["app/src/main/res/drawable/ic_notif_bolt.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="#FFFFFF"
        android:pathData="M13,2L4,14h7l-1,8 10,-12h-7z" />
</vector>
"""

# ---------------------------------------------------------------------------
# 4. XML-конфигурация виджета и главного экрана
# ---------------------------------------------------------------------------
FILES["app/src/main/res/xml/widget_svitlo_info.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:description="@string/widget_desc"
    android:initialLayout="@layout/widget_svitlo"
    android:previewLayout="@layout/widget_svitlo"
    android:minWidth="250dp"
    android:minHeight="48dp"
    android:targetCellWidth="4"
    android:targetCellHeight="1"
    android:resizeMode="horizontal"
    android:updatePeriodMillis="1800000"
    android:widgetCategory="home_screen" />
"""

FILES["app/src/main/res/layout/widget_svitlo.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/bg_widget_glass"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:paddingStart="12dp"
    android:paddingEnd="12dp"
    android:paddingTop="8dp"
    android:paddingBottom="8dp">

    <ImageView
        android:id="@+id/w_status_bar"
        android:layout_width="4dp"
        android:layout_height="38dp"
        android:contentDescription="@null"
        android:scaleType="fitXY"
        android:src="@drawable/bg_bar_mint" />

    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:layout_marginStart="10dp"
        android:layout_marginEnd="8dp"
        android:orientation="vertical">

        <TextView
            android:id="@+id/w_title"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:ellipsize="end"
            android:maxLines="1"
            android:text="Д10 Світло"
            android:textColor="@color/widget_text_primary"
            android:textSize="13.5sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/w_subtitle"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="1dp"
            android:ellipsize="end"
            android:maxLines="1"
            android:text="пров. Добровольців, 10"
            android:textColor="@color/widget_text_secondary"
            android:textSize="11sp" />
    </LinearLayout>

    <LinearLayout
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:gravity="end"
        android:orientation="vertical">

        <TextView
            android:id="@+id/w_volt_badge"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:background="@drawable/bg_widget_pill_gray"
            android:paddingStart="9dp"
            android:paddingEnd="9dp"
            android:paddingTop="3dp"
            android:paddingBottom="3dp"
            android:text="викл / фаза"
            android:textColor="@color/volt_gray"
            android:textSize="11.5sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/w_time"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="2dp"
            android:text="↻ --:--"
            android:textColor="@color/widget_text_secondary"
            android:textSize="10sp" />
    </LinearLayout>

</LinearLayout>
"""

FILES["app/src/main/res/layout/activity_main.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@color/bg_screen"
    android:orientation="vertical">

    <!-- ВЕРХНЯЯ ШАПКА -->
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center_vertical"
        android:orientation="horizontal"
        android:paddingStart="16dp"
        android:paddingEnd="16dp"
        android:paddingTop="14dp"
        android:paddingBottom="10dp">

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:alpha="0.9"
            android:text="⚡"
            android:textSize="17sp" />

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginStart="6dp"
            android:text="Д10 Світло"
            android:textColor="@color/text_primary"
            android:textSize="19.5sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/tv_queue_badge"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginStart="8dp"
            android:background="@drawable/bg_pill_subtle"
            android:paddingStart="10dp"
            android:paddingEnd="10dp"
            android:paddingTop="3dp"
            android:paddingBottom="3dp"
            android:text="Лінія 1"
            android:textColor="@color/text_secondary"
            android:textSize="11sp"
            android:textStyle="bold" />

        <View
            android:layout_width="0dp"
            android:layout_height="1dp"
            android:layout_weight="1" />

        <ImageButton
            android:id="@+id/btn_share"
            android:layout_width="38dp"
            android:layout_height="38dp"
            android:background="@drawable/bg_icon_btn"
            android:contentDescription="Поділитися"
            android:padding="9dp"
            android:scaleType="fitCenter"
            android:src="@drawable/ic_share" />

        <ImageButton
            android:id="@+id/btn_refresh"
            android:layout_width="38dp"
            android:layout_height="38dp"
            android:layout_marginStart="8dp"
            android:background="@drawable/bg_icon_btn"
            android:contentDescription="Оновити"
            android:padding="9dp"
            android:scaleType="fitCenter"
            android:src="@drawable/ic_refresh" />
    </LinearLayout>

    <!-- ОСНОВНАЯ ОБЛАСТЬ (3 вкладки) -->
    <FrameLayout
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1">

        <!-- ==================== ВКЛАДКА 1: СВІТЛО ==================== -->
        <androidx.swiperefreshlayout.widget.SwipeRefreshLayout
            android:id="@+id/swipe_refresh"
            android:layout_width="match_parent"
            android:layout_height="match_parent">

            <ScrollView
                android:layout_width="match_parent"
                android:layout_height="match_parent"
                android:clipToPadding="false"
                android:paddingStart="14dp"
                android:paddingEnd="14dp"
                android:paddingTop="4dp"
                android:paddingBottom="18dp">

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="vertical">

                    <!-- ПЛАШКА АВТООБНОВЛЕНИЯ (появляется ТОЛЬКО при выходе новой версии APK) -->
                    <LinearLayout
                        android:id="@+id/card_update_banner"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginBottom="10dp"
                        android:background="@drawable/bg_update_banner"
                        android:gravity="center_vertical"
                        android:orientation="horizontal"
                        android:paddingStart="12dp"
                        android:paddingEnd="8dp"
                        android:paddingTop="9dp"
                        android:paddingBottom="9dp"
                        android:visibility="gone">

                        <LinearLayout
                            android:layout_width="0dp"
                            android:layout_height="wrap_content"
                            android:layout_weight="1"
                            android:layout_marginEnd="8dp"
                            android:orientation="vertical">

                            <TextView
                                android:id="@+id/tv_update_title"
                                android:layout_width="match_parent"
                                android:layout_height="wrap_content"
                                android:text="✨ Доступне оновлення"
                                android:textColor="@color/text_primary"
                                android:textSize="12.5sp"
                                android:textStyle="bold" />

                            <TextView
                                android:layout_width="match_parent"
                                android:layout_height="wrap_content"
                                android:text="Оновлюється поверх без видалення"
                                android:textColor="@color/text_secondary"
                                android:textSize="10.5sp" />
                        </LinearLayout>

                        <TextView
                            android:id="@+id/btn_update_now"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:background="@drawable/bg_segment_active"
                            android:paddingStart="12dp"
                            android:paddingEnd="12dp"
                            android:paddingTop="6dp"
                            android:paddingBottom="6dp"
                            android:text="Оновити"
                            android:textColor="@color/brick_text"
                            android:textSize="12sp"
                            android:textStyle="bold" />

                        <TextView
                            android:id="@+id/btn_update_dismiss"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:layout_marginStart="4dp"
                            android:padding="6dp"
                            android:text="✕"
                            android:textColor="@color/text_secondary"
                            android:textSize="13sp"
                            android:textStyle="bold" />
                    </LinearLayout>

                    <!-- ВАРИАНТ Б: ПЕРЕКЛЮЧАТЕЛЬ «ЛІНІЯ 1 / ЛІНІЯ 2» (автоскрытие при 1 линии) -->
                    <LinearLayout
                        android:id="@+id/card_line_switcher"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginBottom="10dp"
                        android:background="@drawable/bg_card"
                        android:orientation="horizontal"
                        android:padding="4dp"
                        android:visibility="gone">

                        <LinearLayout
                            android:id="@+id/btn_line_1"
                            android:layout_width="0dp"
                            android:layout_height="wrap_content"
                            android:layout_weight="1"
                            android:background="@drawable/bg_line_active"
                            android:gravity="center"
                            android:orientation="horizontal"
                            android:paddingTop="8dp"
                            android:paddingBottom="8dp"
                            android:paddingStart="6dp"
                            android:paddingEnd="6dp">

                            <View
                                android:id="@+id/dot_line_1"
                                android:layout_width="8dp"
                                android:layout_height="8dp"
                                android:background="@drawable/dot_mint" />

                            <TextView
                                android:id="@+id/tv_line_1"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginStart="6dp"
                                android:ellipsize="end"
                                android:maxLines="1"
                                android:text="Лінія 1"
                                android:textColor="@color/text_primary"
                                android:textSize="12sp"
                                android:textStyle="bold" />
                        </LinearLayout>

                        <LinearLayout
                            android:id="@+id/btn_line_2"
                            android:layout_width="0dp"
                            android:layout_height="wrap_content"
                            android:layout_weight="1"
                            android:layout_marginStart="4dp"
                            android:gravity="center"
                            android:orientation="horizontal"
                            android:paddingTop="8dp"
                            android:paddingBottom="8dp"
                            android:paddingStart="6dp"
                            android:paddingEnd="6dp">

                            <View
                                android:id="@+id/dot_line_2"
                                android:layout_width="8dp"
                                android:layout_height="8dp"
                                android:background="@drawable/dot_mint" />

                            <TextView
                                android:id="@+id/tv_line_2"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginStart="6dp"
                                android:ellipsize="end"
                                android:maxLines="1"
                                android:text="Лінія 2"
                                android:textColor="@color/text_secondary"
                                android:textSize="12sp"
                                android:textStyle="bold" />
                        </LinearLayout>
                    </LinearLayout>

                    <!-- 1. ВЕРХНЯЯ КАРТОЧКА СТАТУСА + ВСТРОЕННАЯ СТРОКА НАПРЯЖЕНИЯ -->
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:background="@drawable/bg_card"
                        android:orientation="vertical">

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:orientation="horizontal"
                            android:padding="14dp">

                            <View
                                android:id="@+id/view_status_bar"
                                android:layout_width="4dp"
                                android:layout_height="match_parent"
                                android:minHeight="56dp"
                                android:background="@drawable/bg_bar_mint" />

                            <LinearLayout
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:layout_marginStart="12dp"
                                android:orientation="vertical">

                                <LinearLayout
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:gravity="center_vertical"
                                    android:orientation="horizontal">

                                    <View
                                        android:id="@+id/view_status_dot"
                                        android:layout_width="8dp"
                                        android:layout_height="8dp"
                                        android:background="@drawable/dot_mint" />

                                    <TextView
                                        android:id="@+id/tv_status_top"
                                        android:layout_width="0dp"
                                        android:layout_height="wrap_content"
                                        android:layout_weight="1"
                                        android:layout_marginStart="6dp"
                                        android:ellipsize="end"
                                        android:maxLines="1"
                                        android:text="Завантаження..."
                                        android:textColor="@color/mint_text"
                                        android:textSize="14sp"
                                        android:textStyle="bold" />

                                    <TextView
                                        android:id="@+id/tv_checked_time"
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginStart="6dp"
                                        android:text="↻ --:--"
                                        android:textColor="@color/text_secondary"
                                        android:textSize="11sp" />
                                </LinearLayout>

                                <TextView
                                    android:id="@+id/tv_status_main"
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="3dp"
                                    android:text="Отримання даних ДТЕК..."
                                    android:textColor="@color/text_primary"
                                    android:textSize="13.5sp"
                                    android:textStyle="bold" />

                                <TextView
                                    android:id="@+id/tv_address"
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="2dp"
                                    android:text="м. Дніпро, пров. Добровольців, 10"
                                    android:textColor="@color/text_secondary"
                                    android:textSize="12sp" />
                            </LinearLayout>
                        </LinearLayout>

                        <View
                            android:layout_width="match_parent"
                            android:layout_height="1dp"
                            android:background="@color/divider_subtle" />

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:orientation="horizontal"
                            android:paddingStart="14dp"
                            android:paddingEnd="14dp"
                            android:paddingTop="10dp"
                            android:paddingBottom="11dp">

                            <LinearLayout
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:layout_marginEnd="10dp"
                                android:orientation="vertical">

                                <LinearLayout
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:gravity="center_vertical"
                                    android:orientation="horizontal">

                                    <TextView
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:text="⚡ Напруга в мережі"
                                        android:textColor="@color/text_primary"
                                        android:textSize="12sp"
                                        android:textStyle="bold" />

                                    <TextView
                                        android:id="@+id/tv_volt_poll_badge"
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginStart="6dp"
                                        android:background="@drawable/bg_pill_small"
                                        android:paddingStart="6dp"
                                        android:paddingEnd="6dp"
                                        android:paddingTop="2dp"
                                        android:paddingBottom="2dp"
                                        android:text="опит 10 хв"
                                        android:textColor="@color/text_secondary"
                                        android:textSize="10sp"
                                        android:textStyle="bold" />
                                </LinearLayout>

                                <TextView
                                    android:id="@+id/tv_volt_24h"
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="2dp"
                                    android:ellipsize="end"
                                    android:maxLines="1"
                                    android:text="Мін — • Макс — В (24 год)"
                                    android:textColor="@color/text_secondary"
                                    android:textSize="11sp" />
                            </LinearLayout>

                            <LinearLayout
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:gravity="end"
                                android:orientation="vertical">

                                <TextView
                                    android:id="@+id/tv_volt_value"
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:gravity="end"
                                    android:maxWidth="136dp"
                                    android:text="—"
                                    android:textColor="@color/volt_gray"
                                    android:textSize="18.5sp"
                                    android:textStyle="bold" />

                                <TextView
                                    android:id="@+id/tv_volt_hint"
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="1dp"
                                    android:text=""
                                    android:textColor="@color/volt_red"
                                    android:textSize="10sp"
                                    android:textStyle="bold"
                                    android:visibility="gone" />
                            </LinearLayout>
                        </LinearLayout>
                    </LinearLayout>

                    <!-- 2. ОТДЕЛЬНАЯ КАРТОЧКА ФАКТОВ ДТЭК -->
                    <LinearLayout
                        android:id="@+id/card_fact"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="12dp"
                        android:background="@drawable/bg_card"
                        android:orientation="vertical"
                        android:padding="14dp"
                        android:visibility="gone">

                        <TextView
                            android:id="@+id/tv_fact_heading"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:text="Планове відключення (ДТЕК)"
                            android:textColor="@color/text_secondary"
                            android:textSize="13sp"
                            android:textStyle="bold" />

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="8dp"
                            android:orientation="horizontal">

                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:text="Причина"
                                android:textColor="@color/text_secondary"
                                android:textSize="12sp" />

                            <TextView
                                android:id="@+id/tv_fact_reason"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:layout_marginStart="12dp"
                                android:gravity="end"
                                android:text="—"
                                android:textColor="@color/text_primary"
                                android:textSize="12sp"
                                android:textStyle="bold" />
                        </LinearLayout>

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="6dp"
                            android:orientation="horizontal">

                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:text="Відновлення"
                                android:textColor="@color/text_secondary"
                                android:textSize="12sp" />

                            <TextView
                                android:id="@+id/tv_fact_end"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:layout_marginStart="12dp"
                                android:gravity="end"
                                android:text="—"
                                android:textColor="@color/terracotta_text"
                                android:textSize="12sp"
                                android:textStyle="bold" />
                        </LinearLayout>
                    </LinearLayout>

                    <!-- 3. КАРТОЧКА ГРАФИКА -->
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="12dp"
                        android:background="@drawable/bg_card"
                        android:orientation="vertical"
                        android:padding="14dp">

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:background="@drawable/bg_segment_container"
                            android:orientation="horizontal"
                            android:padding="3dp">

                            <TextView
                                android:id="@+id/btn_day_today"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:background="@drawable/bg_segment_active"
                                android:ellipsize="end"
                                android:gravity="center"
                                android:maxLines="1"
                                android:paddingTop="7dp"
                                android:paddingBottom="7dp"
                                android:paddingStart="6dp"
                                android:paddingEnd="6dp"
                                android:text="Сьогодні"
                                android:textColor="@color/brick_text"
                                android:textSize="12sp"
                                android:textStyle="bold" />

                            <TextView
                                android:id="@+id/btn_day_tomorrow"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:ellipsize="end"
                                android:gravity="center"
                                android:maxLines="1"
                                android:paddingTop="7dp"
                                android:paddingBottom="7dp"
                                android:paddingStart="6dp"
                                android:paddingEnd="6dp"
                                android:text="Завтра (ще немає)"
                                android:textColor="@color/text_secondary"
                                android:textSize="12sp"
                                android:textStyle="bold" />
                        </LinearLayout>

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="12dp"
                            android:gravity="center_vertical"
                            android:orientation="horizontal">

                            <View
                                android:layout_width="10dp"
                                android:layout_height="10dp"
                                android:background="@drawable/dot_mint" />

                            <TextView
                                android:id="@+id/tv_sum_on"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginStart="5dp"
                                android:text="—"
                                android:textColor="@color/text_primary"
                                android:textSize="12sp"
                                android:textStyle="bold" />

                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginStart="6dp"
                                android:layout_marginEnd="6dp"
                                android:text="•"
                                android:textColor="@color/text_muted"
                                android:textSize="12sp" />

                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:text="🪫"
                                android:textSize="11sp" />

                            <TextView
                                android:id="@+id/tv_sum_off"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:layout_marginStart="4dp"
                                android:text="—"
                                android:textColor="@color/text_primary"
                                android:textSize="12sp"
                                android:textStyle="bold" />

                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:text="рамка = зараз"
                                android:textColor="@color/text_muted"
                                android:textSize="11sp" />
                        </LinearLayout>

                        <LinearLayout
                            android:id="@+id/bricks_row_1"
                            android:layout_width="match_parent"
                            android:layout_height="29dp"
                            android:layout_marginTop="10dp"
                            android:orientation="horizontal" />

                        <LinearLayout
                            android:id="@+id/bricks_row_2"
                            android:layout_width="match_parent"
                            android:layout_height="29dp"
                            android:layout_marginTop="4dp"
                            android:orientation="horizontal" />

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="9dp"
                            android:gravity="center"
                            android:orientation="horizontal">

                            <View
                                android:layout_width="8dp"
                                android:layout_height="8dp"
                                android:background="@drawable/dot_mint" />

                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginStart="4dp"
                                android:text="Є світло"
                                android:textColor="@color/text_secondary"
                                android:textSize="11sp" />

                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginStart="14dp"
                                android:text="🪫 Немає"
                                android:textColor="@color/text_secondary"
                                android:textSize="11sp" />

                            <View
                                android:layout_width="8dp"
                                android:layout_height="8dp"
                                android:layout_marginStart="14dp"
                                android:background="@drawable/dot_ochre" />

                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginStart="4dp"
                                android:text="Можливе"
                                android:textColor="@color/text_secondary"
                                android:textSize="11sp" />
                        </LinearLayout>

                        <LinearLayout
                            android:id="@+id/timeline_container"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="12dp"
                            android:orientation="vertical" />

                        <TextView
                            android:id="@+id/tv_dtek_updated"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="10dp"
                            android:gravity="end"
                            android:text="📢 Графік оновлено ДТЕК: —"
                            android:textColor="@color/text_muted"
                            android:textSize="11sp" />
                    </LinearLayout>

                </LinearLayout>
            </ScrollView>
        </androidx.swiperefreshlayout.widget.SwipeRefreshLayout>

        <!-- ==================== ВКЛАДКА 2: ІСТОРІЯ ==================== -->
        <ScrollView
            android:id="@+id/tab_history"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:clipToPadding="false"
            android:paddingStart="14dp"
            android:paddingEnd="14dp"
            android:paddingTop="6dp"
            android:paddingBottom="18dp"
            android:visibility="gone">

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="vertical">

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:gravity="center_vertical"
                    android:orientation="horizontal"
                    android:paddingBottom="10dp">

                    <TextView
                        android:id="@+id/tv_history_header"
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:text="Історія подій (0/20)"
                        android:textColor="@color/text_primary"
                        android:textSize="16sp"
                        android:textStyle="bold" />

                    <TextView
                        android:id="@+id/btn_clear_history"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:padding="6dp"
                        android:text="Очистити"
                        android:textColor="@color/terracotta_text"
                        android:textSize="13sp"
                        android:textStyle="bold" />
                </LinearLayout>

                <LinearLayout
                    android:id="@+id/history_list_container"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="vertical" />
            </LinearLayout>
        </ScrollView>

        <!-- ==================== ВКЛАДКА 3: НАЛАШТУВАННЯ ==================== -->
        <ScrollView
            android:id="@+id/tab_settings"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:clipToPadding="false"
            android:paddingStart="14dp"
            android:paddingEnd="14dp"
            android:paddingTop="6dp"
            android:paddingBottom="18dp"
            android:visibility="gone">

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:background="@drawable/bg_card"
                android:orientation="vertical"
                android:padding="16dp">

                <TextView
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:letterSpacing="0.06"
                    android:text="СПОВІЩЕННЯ (БЕЗ ЗАЙВОГО СПАМУ)"
                    android:textColor="@color/text_secondary"
                    android:textSize="11sp"
                    android:textStyle="bold" />

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="14dp"
                    android:gravity="center_vertical"
                    android:orientation="horizontal">

                    <LinearLayout
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:layout_marginEnd="12dp"
                        android:orientation="vertical">

                        <TextView
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:text="Сповіщення увімкнено"
                            android:textColor="@color/text_primary"
                            android:textSize="14sp"
                            android:textStyle="bold" />

                        <TextView
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="2dp"
                            android:text="Зміни графіка та статусу ДТЕК"
                            android:textColor="@color/text_secondary"
                            android:textSize="12sp" />
                    </LinearLayout>

                    <androidx.appcompat.widget.SwitchCompat
                        android:id="@+id/sw_notif_master"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content" />
                </LinearLayout>

                <View
                    android:layout_width="match_parent"
                    android:layout_height="1dp"
                    android:layout_marginTop="14dp"
                    android:layout_marginBottom="14dp"
                    android:background="@color/divider_subtle" />

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:gravity="center_vertical"
                    android:orientation="horizontal">

                    <LinearLayout
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:layout_marginEnd="12dp"
                        android:orientation="vertical">

                        <TextView
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:text="Попереджати про швидке відключення"
                            android:textColor="@color/text_primary"
                            android:textSize="14sp"
                            android:textStyle="bold" />

                        <TextView
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="2dp"
                            android:text="За ~20 хв до планового слота ГПВ обраної лінії"
                            android:textColor="@color/text_secondary"
                            android:textSize="12sp" />
                    </LinearLayout>

                    <androidx.appcompat.widget.SwitchCompat
                        android:id="@+id/sw_warn_gpv"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content" />
                </LinearLayout>

                <View
                    android:layout_width="match_parent"
                    android:layout_height="1dp"
                    android:layout_marginTop="14dp"
                    android:layout_marginBottom="14dp"
                    android:background="@color/divider_subtle" />

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:gravity="center_vertical"
                    android:orientation="horizontal">

                    <LinearLayout
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:layout_marginEnd="12dp"
                        android:orientation="vertical">

                        <TextView
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:text="Сповіщення про стрибки напруги"
                            android:textColor="@color/text_primary"
                            android:textSize="14sp"
                            android:textStyle="bold" />

                        <TextView
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="2dp"
                            android:text="Тільки при виході за 195–235 В (не частіше 1 разу на 30 хв)"
                            android:textColor="@color/text_secondary"
                            android:textSize="12sp" />
                    </LinearLayout>

                    <androidx.appcompat.widget.SwitchCompat
                        android:id="@+id/sw_warn_voltage"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content" />
                </LinearLayout>

                <View
                    android:layout_width="match_parent"
                    android:layout_height="1dp"
                    android:layout_marginTop="14dp"
                    android:layout_marginBottom="14dp"
                    android:background="@color/divider_subtle" />

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:gravity="center_vertical"
                    android:orientation="horizontal">

                    <LinearLayout
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:layout_marginEnd="12dp"
                        android:orientation="vertical">

                        <TextView
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:text="Тихі години вночі"
                            android:textColor="@color/text_primary"
                            android:textSize="14sp"
                            android:textStyle="bold" />

                        <TextView
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="2dp"
                            android:text="Сповіщення без звуку у вибраний час"
                            android:textColor="@color/text_secondary"
                            android:textSize="12sp" />
                    </LinearLayout>

                    <androidx.appcompat.widget.SwitchCompat
                        android:id="@+id/sw_quiet_hours"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content" />
                </LinearLayout>

                <LinearLayout
                    android:id="@+id/layout_quiet_times"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="12dp"
                    android:gravity="center_vertical"
                    android:orientation="horizontal">

                    <LinearLayout
                        android:id="@+id/btn_quiet_start"
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:background="@drawable/bg_time_pill"
                        android:gravity="center_vertical"
                        android:orientation="horizontal"
                        android:paddingStart="14dp"
                        android:paddingEnd="14dp"
                        android:paddingTop="10dp"
                        android:paddingBottom="10dp">

                        <TextView
                            android:layout_width="0dp"
                            android:layout_height="wrap_content"
                            android:layout_weight="1"
                            android:text="З"
                            android:textColor="@color/text_secondary"
                            android:textSize="13sp" />

                        <TextView
                            android:id="@+id/tv_quiet_start"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:text="23:00"
                            android:textColor="@color/text_primary"
                            android:textSize="13sp"
                            android:textStyle="bold" />
                    </LinearLayout>

                    <TextView
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:layout_marginStart="10dp"
                        android:layout_marginEnd="10dp"
                        android:text="—"
                        android:textColor="@color/text_secondary"
                        android:textSize="14sp" />

                    <LinearLayout
                        android:id="@+id/btn_quiet_end"
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:background="@drawable/bg_time_pill"
                        android:gravity="center_vertical"
                        android:orientation="horizontal"
                        android:paddingStart="14dp"
                        android:paddingEnd="14dp"
                        android:paddingTop="10dp"
                        android:paddingBottom="10dp">

                        <TextView
                            android:layout_width="0dp"
                            android:layout_height="wrap_content"
                            android:layout_weight="1"
                            android:text="До"
                            android:textColor="@color/text_secondary"
                            android:textSize="13sp" />

                        <TextView
                            android:id="@+id/tv_quiet_end"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:text="07:00"
                            android:textColor="@color/text_primary"
                            android:textSize="13sp"
                            android:textStyle="bold" />
                    </LinearLayout>
                </LinearLayout>
            </LinearLayout>
        </ScrollView>
    </FrameLayout>

    <View
        android:layout_width="match_parent"
        android:layout_height="1dp"
        android:background="@color/stroke_card" />

    <!-- НИЖНЯЯ НАВИГАЦИЯ -->
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:background="@color/bg_nav"
        android:orientation="horizontal"
        android:paddingTop="8dp"
        android:paddingBottom="10dp">

        <LinearLayout
            android:id="@+id/nav_home"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:gravity="center"
            android:orientation="vertical"
            android:padding="4dp">

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:alpha="0.9"
                android:text="⚡"
                android:textSize="15.5sp" />

            <TextView
                android:id="@+id/nav_home_label"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="2dp"
                android:text="Світло"
                android:textColor="@color/mint_text"
                android:textSize="11sp"
                android:textStyle="bold" />
        </LinearLayout>

        <LinearLayout
            android:id="@+id/nav_history"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:gravity="center"
            android:orientation="vertical"
            android:padding="4dp">

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:alpha="0.85"
                android:text="📜"
                android:textSize="15.5sp" />

            <TextView
                android:id="@+id/nav_history_label"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="2dp"
                android:text="Історія"
                android:textColor="@color/text_secondary"
                android:textSize="11sp"
                android:textStyle="bold" />
        </LinearLayout>

        <LinearLayout
            android:id="@+id/nav_settings"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:gravity="center"
            android:orientation="vertical"
            android:padding="4dp">

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:alpha="0.85"
                android:text="⚙️"
                android:textSize="15.5sp" />

            <TextView
                android:id="@+id/nav_settings_label"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="2dp"
                android:text="Налашт."
                android:textColor="@color/text_secondary"
                android:textSize="11sp"
                android:textStyle="bold" />
        </LinearLayout>
    </LinearLayout>

</LinearLayout>
"""

# ---------------------------------------------------------------------------
# 5. Kotlin исходники
# ---------------------------------------------------------------------------
PKG_PATH = "app/src/main/java/ua/dnipro/d10svitlo"

FILES[f"{PKG_PATH}/Models.kt"] = """package ua.dnipro.d10svitlo

import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale
import java.util.TimeZone

data class HistoryItem(
    val ts: Long,
    val timeStr: String,
    val type: String,
    val title: String,
    val details: String
)

data class PowerLineSchedule(
    val id: Int,
    val label: String,
    val queue: String,
    val queueLabel: String,
    val scheduleToday: List<String>,
    val scheduleTomorrow: List<String>
)

data class LineLiveStatus(
    val isOutage: Boolean,
    val isEmergency: Boolean,
    val untilTime: String,
    val nextOffStart: String
)

data class AppReleaseInfo(
    val versionCode: Int,
    val versionName: String,
    val downloadUrl: String
)

data class DtekState(
    val address: String,
    val queue: String,
    val queueLabel: String,
    val isOutage: Boolean,
    val outageType: String,
    val statusTitle: String,
    val reason: String,
    val timeStart: String,
    val timeEnd: String,
    val factText: String,
    val source: String,
    val checkedAt: String,
    val checkedTs: Long,
    val dtekUpdateFact: String,
    val todayKey: String,
    val tomorrowKey: String,
    val scheduleToday: List<String>,
    val scheduleTomorrow: List<String>,
    val lines: List<PowerLineSchedule>,
    val history: List<HistoryItem>
) {
    fun getSelectedLine(index: Int): PowerLineSchedule {
        if (lines.isEmpty()) {
            return PowerLineSchedule(1, "Лінія 1", queue, queueLabel, scheduleToday, scheduleTomorrow)
        }
        return lines[index.coerceIn(0, lines.lastIndex)]
    }
}

data class VoltageState(
    val online: Boolean,
    val volts: Int?,
    val display: String,
    val widgetDisplay: String,
    val isNormal: Boolean,
    val updatedAt: Long,
    val nextPollSec: Int,
    val min24h: Int?,
    val max24h: Int?
)

data class AppState(
    val serverTs: Long,
    val serverTimeKyiv: String,
    val dtek: DtekState,
    val voltage: VoltageState,
    val appRelease: AppReleaseInfo?
)

data class DayInterval(
    val startSlot: Int,
    val endSlot: Int,
    val kind: String
)

data class NextOffInfo(
    val dayKey: String,
    val slotIdx: Int,
    val startHHMM: String,
    val minutesUntil: Int
)

object StateParser {
    const val VOLT_MIN_OK = 195
    const val VOLT_MAX_OK = 235
    const val OFFLINE_TEXT = "викл, або не співпадають фази"
    const val OFFLINE_WIDGET_TEXT = "викл / фаза"

    fun parse(jsonStr: String): AppState {
        val root = JSONObject(jsonStr)
        val serverTs = root.optLong("server_ts", System.currentTimeMillis())
        val serverTimeKyiv = root.optString("server_time_kyiv", "")

        val dObj = root.optJSONObject("dtek") ?: JSONObject()
        val vObj = root.optJSONObject("voltage") ?: JSONObject()
        val relObj = root.optJSONObject("app_release")

        val appRelease = relObj?.let {
            val vc = it.optInt("version_code", 0)
            val vn = it.optString("version_name", "")
            val dl = it.optString("download_url", ApiClient.APK_DOWNLOAD_URL)
            if (vc > 0 && vn.isNotBlank()) AppReleaseInfo(vc, vn, dl) else null
        }

        val histArr = dObj.optJSONArray("history") ?: JSONArray()
        val histList = mutableListOf<HistoryItem>()
        for (i in 0 until histArr.length()) {
            val h = histArr.optJSONObject(i) ?: continue
            histList.add(
                HistoryItem(
                    ts = h.optLong("ts", 0L),
                    timeStr = h.optString("time_str", ""),
                    type = h.optString("type", "info"),
                    title = h.optString("title", ""),
                    details = h.optString("details", "")
                )
            )
        }

        val fallbackQueue = dObj.optString("queue", "GPV17.1")
        val fallbackQueueLabel = dObj.optString("queue_label", "Черга 17.1")
        val fallbackToday = parseSlots(dObj.optJSONArray("schedule_today"))
        val fallbackTomorrow = parseSlots(dObj.optJSONArray("schedule_tomorrow"))

        val linesList = mutableListOf<PowerLineSchedule>()
        val linesArr = dObj.optJSONArray("lines")
        if (linesArr != null && linesArr.length() > 0) {
            for (i in 0 until linesArr.length()) {
                val lo = linesArr.optJSONObject(i) ?: continue
                linesList.add(
                    PowerLineSchedule(
                        id = lo.optInt("id", i + 1),
                        label = lo.optString("label", "Лінія ${i + 1}"),
                        queue = lo.optString("queue", fallbackQueue),
                        queueLabel = lo.optString("queue_label", fallbackQueueLabel),
                        scheduleToday = parseSlots(lo.optJSONArray("schedule_today")),
                        scheduleTomorrow = parseSlots(lo.optJSONArray("schedule_tomorrow"))
                    )
                )
            }
        }
        if (linesList.isEmpty()) {
            linesList.add(
                PowerLineSchedule(
                    id = 1,
                    label = "Лінія 1",
                    queue = fallbackQueue,
                    queueLabel = fallbackQueueLabel,
                    scheduleToday = fallbackToday,
                    scheduleTomorrow = fallbackTomorrow
                )
            )
        }

        val dtek = DtekState(
            address = dObj.optString("address", "м. Дніпро, пров. Добровольців, 10"),
            queue = fallbackQueue,
            queueLabel = fallbackQueueLabel,
            isOutage = dObj.optBoolean("is_outage", false),
            outageType = dObj.optString("outage_type", "none"),
            statusTitle = dObj.optString("status_title", "Світло є"),
            reason = dObj.optString("reason", ""),
            timeStart = dObj.optString("time_start", ""),
            timeEnd = dObj.optString("time_end", ""),
            factText = dObj.optString("fact_text", ""),
            source = dObj.optString("source", "dtek"),
            checkedAt = dObj.optString("checked_at", ""),
            checkedTs = dObj.optLong("checked_ts", 0L),
            dtekUpdateFact = dObj.optString("dtek_update_fact", ""),
            todayKey = dObj.optString("today_key", ScheduleHelper.todayKeyKyiv()),
            tomorrowKey = dObj.optString("tomorrow_key", ""),
            scheduleToday = fallbackToday,
            scheduleTomorrow = fallbackTomorrow,
            lines = linesList,
            history = histList
        )

        val voltsVal: Int? = if (vObj.isNull("volts")) null else {
            val n = vObj.optDouble("volts", Double.NaN)
            if (n.isNaN()) null else Math.round(n).toInt()
        }
        val isOnline = vObj.optBoolean("online", false) && voltsVal != null && voltsVal >= 10
        val min24: Int? = if (vObj.isNull("min_24h")) null else {
            val n = vObj.optDouble("min_24h", Double.NaN)
            if (n.isNaN()) null else Math.round(n).toInt()
        }
        val max24: Int? = if (vObj.isNull("max_24h")) null else {
            val n = vObj.optDouble("max_24h", Double.NaN)
            if (n.isNaN()) null else Math.round(n).toInt()
        }
        val isNorm = isOnline && voltsVal != null && voltsVal in VOLT_MIN_OK..VOLT_MAX_OK

        val voltage = VoltageState(
            online = isOnline,
            volts = if (isOnline) voltsVal else null,
            display = if (isOnline && voltsVal != null) "$voltsVal В" else OFFLINE_TEXT,
            widgetDisplay = if (isOnline && voltsVal != null) "$voltsVal В" else OFFLINE_WIDGET_TEXT,
            isNormal = isNorm,
            updatedAt = vObj.optLong("updated_at", 0L),
            nextPollSec = vObj.optInt("next_poll_sec", 600).coerceIn(60, 600),
            min24h = min24,
            max24h = max24
        )

        return AppState(
            serverTs = serverTs,
            serverTimeKyiv = serverTimeKyiv,
            dtek = dtek,
            voltage = voltage,
            appRelease = appRelease
        )
    }

    private fun parseSlots(arr: JSONArray?): List<String> {
        if (arr == null || arr.length() != 48) return emptyList()
        val out = ArrayList<String>(48)
        for (i in 0 until 48) {
            out.add(arr.optString(i, "yes").lowercase(Locale.US))
        }
        return out
    }
}

object ScheduleHelper {
    private val KYIV_TZ: TimeZone = TimeZone.getTimeZone("Europe/Kyiv")

    fun kyivCalendar(tsMs: Long = System.currentTimeMillis()): Calendar {
        return Calendar.getInstance(KYIV_TZ).apply { timeInMillis = tsMs }
    }

    fun todayKeyKyiv(tsMs: Long = System.currentTimeMillis()): String {
        val sdf = SimpleDateFormat("yyyy-MM-dd", Locale.US)
        sdf.timeZone = KYIV_TZ
        return sdf.format(Date(tsMs))
    }

    fun formatHHMM(tsMs: Long): String {
        if (tsMs <= 0L) return "--:--"
        val sdf = SimpleDateFormat("HH:mm", Locale.US)
        sdf.timeZone = KYIV_TZ
        return sdf.format(Date(tsMs))
    }

    fun formatShortDay(dayKey: String): String {
        val parts = dayKey.split("-")
        return if (parts.size == 3) "${parts[2]}.${parts[1]}" else dayKey
    }

    fun slotToHHMM(idx: Int): String {
        val mins = idx * 30
        val h = mins / 60
        val m = mins % 60
        return String.format(Locale.US, "%02d:%02d", h, m)
    }

    fun formatDurationUk(minutes: Int): String {
        val h = minutes / 60
        val m = minutes % 60
        return when {
            h > 0 && m > 0 -> "$h год $m хв"
            h > 0 -> "$h год"
            else -> "$m хв"
        }
    }

    fun normalizeSlot(raw: String): String {
        return when (raw.lowercase(Locale.US)) {
            "no", "off" -> "no"
            "maybe", "mfirst", "msecond" -> "maybe"
            else -> "yes"
        }
    }

    fun buildIntervals(slots: List<String>): List<DayInterval> {
        if (slots.size != 48) return emptyList()
        val res = mutableListOf<DayInterval>()
        var start = 0
        var curKind = normalizeSlot(slots[0])
        for (i in 1..48) {
            val nextKind = if (i < 48) normalizeSlot(slots[i]) else ""
            if (i == 48 || nextKind != curKind) {
                res.add(DayInterval(start, i, curKind))
                if (i < 48) {
                    start = i
                    curKind = nextKind
                }
            }
        }
        return res
    }

    fun formatOffIntervalsShort(slots: List<String>): String {
        val intervals = buildIntervals(slots).filter { it.kind == "no" }
        if (slots.size != 48) return "немає даних"
        if (intervals.isEmpty()) return "відключень не заплановано"
        return intervals.joinToString(", ") { "${slotToHHMM(it.startSlot)}–${slotToHHMM(it.endSlot)}" }
    }

    fun currentSlotIndexKyiv(tsMs: Long = System.currentTimeMillis()): Int {
        val cal = kyivCalendar(tsMs)
        val h = cal.get(Calendar.HOUR_OF_DAY)
        val m = cal.get(Calendar.MINUTE)
        return (h * 2 + if (m >= 30) 1 else 0).coerceIn(0, 47)
    }

    fun currentHourKyiv(tsMs: Long = System.currentTimeMillis()): Int {
        return kyivCalendar(tsMs).get(Calendar.HOUR_OF_DAY)
    }

    fun computeLineStatus(dtek: DtekState, line: PowerLineSchedule, nowMs: Long = System.currentTimeMillis()): LineLiveStatus {
        if (dtek.isOutage && dtek.outageType == "emergency") {
            return LineLiveStatus(
                isOutage = true,
                isEmergency = true,
                untilTime = extractShortTime(dtek.timeEnd),
                nextOffStart = ""
            )
        }

        val todayKey = todayKeyKyiv(nowMs)
        val slots = if (dtek.todayKey == todayKey && line.scheduleToday.size == 48) {
            line.scheduleToday
        } else {
            emptyList()
        }

        if (slots.size == 48) {
            val curSlot = currentSlotIndexKyiv(nowMs)
            if (normalizeSlot(slots[curSlot]) == "no") {
                var e = curSlot + 1
                while (e < 48 && normalizeSlot(slots[e]) == "no") e++
                val slotEnd = slotToHHMM(e)
                val endVal = if (dtek.lines.size <= 1 && dtek.isOutage && dtek.timeEnd.isNotBlank()) {
                    extractShortTime(dtek.timeEnd)
                } else {
                    slotEnd
                }
                return LineLiveStatus(isOutage = true, isEmergency = false, untilTime = endVal, nextOffStart = "")
            } else {
                val nextOff = findNextOffStartForLine(dtek.todayKey, dtek.tomorrowKey, line, nowMs)
                val nextStart = if (nextOff != null && nextOff.dayKey == dtek.todayKey) nextOff.startHHMM else ""
                return LineLiveStatus(isOutage = false, isEmergency = false, untilTime = "", nextOffStart = nextStart)
            }
        }

        if (dtek.lines.size <= 1 && dtek.isOutage) {
            return LineLiveStatus(
                isOutage = true,
                isEmergency = false,
                untilTime = extractShortTime(dtek.timeEnd),
                nextOffStart = ""
            )
        }

        return LineLiveStatus(isOutage = false, isEmergency = false, untilTime = "", nextOffStart = "")
    }

    fun findNextOffStartForLine(
        dtekTodayKey: String,
        dtekTomorrowKey: String,
        line: PowerLineSchedule,
        nowMs: Long = System.currentTimeMillis()
    ): NextOffInfo? {
        val cal = kyivCalendar(nowMs)
        val nowMinOfDay = cal.get(Calendar.HOUR_OF_DAY) * 60 + cal.get(Calendar.MINUTE)
        val curSlot = nowMinOfDay / 30
        val todayKey = todayKeyKyiv(nowMs)

        val todaySlots = if (dtekTodayKey == todayKey && line.scheduleToday.size == 48) {
            line.scheduleToday
        } else {
            emptyList()
        }
        val tomorrowSlots = if (line.scheduleTomorrow.size == 48) line.scheduleTomorrow else emptyList()

        if (todaySlots.size == 48) {
            for (i in (curSlot + 1) until 48) {
                val curIsOff = normalizeSlot(todaySlots[i]) == "no"
                val prevIsOff = normalizeSlot(todaySlots[i - 1]) == "no"
                if (curIsOff && !prevIsOff) {
                    val minsUntil = i * 30 - nowMinOfDay
                    if (minsUntil > 0) {
                        return NextOffInfo(dtekTodayKey, i, slotToHHMM(i), minsUntil)
                    }
                }
            }
        }

        if (tomorrowSlots.size == 48) {
            val prevLastOff = todaySlots.size == 48 && normalizeSlot(todaySlots[47]) == "no"
            for (i in 0 until 48) {
                val curIsOff = normalizeSlot(tomorrowSlots[i]) == "no"
                val prevIsOff = if (i == 0) prevLastOff else normalizeSlot(tomorrowSlots[i - 1]) == "no"
                if (curIsOff && !prevIsOff) {
                    val minsUntil = (48 * 30 - nowMinOfDay) + i * 30
                    if (minsUntil > 0) {
                        return NextOffInfo(dtekTomorrowKey.ifBlank { "tomorrow" }, i, slotToHHMM(i), minsUntil)
                    }
                }
            }
        }
        return null
    }

    fun extractShortTime(rawEnd: String): String {
        if (rawEnd.isBlank()) return ""
        val regex = Regex("[0-9]{1,2}:[0-9]{2}")
        return regex.find(rawEnd)?.value ?: rawEnd
    }
}
"""

FILES[f"{PKG_PATH}/Prefs.kt"] = """package ua.dnipro.d10svitlo

import android.content.Context
import java.util.Calendar

class Prefs(context: Context) {
    private val sp = context.getSharedPreferences("d10_svitlo_prefs_v11", Context.MODE_PRIVATE)

    var cachedStateJson: String?
        get() = sp.getString("cached_state_json", null)
        set(value) = sp.edit().putString("cached_state_json", value).apply()

    var lastCachedTs: Long
        get() = sp.getLong("last_cached_ts", 0L)
        set(value) = sp.edit().putLong("last_cached_ts", value).apply()

    var selectedLineIndex: Int
        get() = sp.getInt("selected_line_index", 0)
        set(value) = sp.edit().putInt("selected_line_index", value.coerceAtLeast(0)).apply()

    var dismissedUpdateCode: Int
        get() = sp.getInt("dismissed_update_code", 0)
        set(value) = sp.edit().putInt("dismissed_update_code", value).apply()

    var notifMaster: Boolean
        get() = sp.getBoolean("notif_master", true)
        set(value) = sp.edit().putBoolean("notif_master", value).apply()

    var warnBeforeGpv: Boolean
        get() = sp.getBoolean("warn_before_gpv", true)
        set(value) = sp.edit().putBoolean("warn_before_gpv", value).apply()

    var warnVoltage: Boolean
        get() = sp.getBoolean("warn_voltage", true)
        set(value) = sp.edit().putBoolean("warn_voltage", value).apply()

    var quietHoursEnabled: Boolean
        get() = sp.getBoolean("quiet_hours_enabled", true)
        set(value) = sp.edit().putBoolean("quiet_hours_enabled", value).apply()

    var quietStartMinutes: Int
        get() = sp.getInt("quiet_start_min", 23 * 60)
        set(value) = sp.edit().putInt("quiet_start_min", value).apply()

    var quietEndMinutes: Int
        get() = sp.getInt("quiet_end_min", 7 * 60)
        set(value) = sp.edit().putInt("quiet_end_min", value).apply()

    var lastNotifiedOutageSig: String
        get() = sp.getString("last_notified_outage_sig", "") ?: ""
        set(value) = sp.edit().putString("last_notified_outage_sig", value).apply()

    var lastNotifiedSchedTodaySig: String
        get() = sp.getString("last_notified_sched_today_sig", "") ?: ""
        set(value) = sp.edit().putString("last_notified_sched_today_sig", value).apply()

    var lastNotifiedSchedTomorrowSig: String
        get() = sp.getString("last_notified_sched_tomorrow_sig", "") ?: ""
        set(value) = sp.edit().putString("last_notified_sched_tomorrow_sig", value).apply()

    var lastPreGpvKey: String
        get() = sp.getString("last_pre_gpv_key", "") ?: ""
        set(value) = sp.edit().putString("last_pre_gpv_key", value).apply()

    var lastVoltageAlertTs: Long
        get() = sp.getLong("last_voltage_alert_ts", 0L)
        set(value) = sp.edit().putLong("last_voltage_alert_ts", value).apply()

    var historyClearedBeforeTs: Long
        get() = sp.getLong("history_cleared_before_ts", 0L)
        set(value) = sp.edit().putLong("history_cleared_before_ts", value).apply()

    fun isQuietNow(): Boolean {
        if (!quietHoursEnabled) return false
        val cal = ScheduleHelper.kyivCalendar()
        val nowMin = cal.get(Calendar.HOUR_OF_DAY) * 60 + cal.get(Calendar.MINUTE)
        val start = quietStartMinutes
        val end = quietEndMinutes
        return if (start < end) {
            nowMin in start until end
        } else {
            nowMin >= start || nowMin < end
        }
    }

    fun formatMinutes(totalMin: Int): String {
        val h = (totalMin / 60).coerceIn(0, 23)
        val m = (totalMin % 60).coerceIn(0, 59)
        return String.format("%02d:%02d", h, m)
    }
}
"""

FILES[f"{PKG_PATH}/ApiClient.kt"] = """package ua.dnipro.d10svitlo

import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL

object ApiClient {
    const val BASE_URL = "https://d10-svitlo.st-pt.workers.dev"
    const val STATE_URL = "$BASE_URL/api/state"
    const val APK_DOWNLOAD_URL = "$BASE_URL/download/apk"

    fun fetchStateJson(): String {
        val conn = (URL(STATE_URL).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            connectTimeout = 12000
            readTimeout = 15000
            useCaches = false
            setRequestProperty("User-Agent", "D10Svitlo-Android/1.2.0")
            setRequestProperty("Accept", "application/json")
            setRequestProperty("Cache-Control", "no-cache")
        }
        return try {
            val code = conn.responseCode
            if (code !in 200..299) {
                throw IllegalStateException("HTTP $code")
            }
            BufferedReader(InputStreamReader(conn.inputStream, Charsets.UTF_8)).use { it.readText() }
        } finally {
            conn.disconnect()
        }
    }
}
"""

FILES[f"{PKG_PATH}/NotificationHelper.kt"] = """package ua.dnipro.d10svitlo

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat

object NotificationHelper {
    private const val CH_NORMAL = "d10_alerts_normal"
    private const val CH_SILENT = "d10_alerts_silent"
    private const val VOLT_COOLDOWN_MS = 30L * 60L * 1000L

    fun ensureChannels(context: Context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val nm = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager

        val normal = NotificationChannel(
            CH_NORMAL,
            "Сповіщення Д10 Світло",
            NotificationManager.IMPORTANCE_HIGH
        ).apply {
            description = "Зміни статусу ДТЕК, попередження про ГПВ та стрибки напруги"
        }

        val silent = NotificationChannel(
            CH_SILENT,
            "Тихі сповіщення (ніч)",
            NotificationManager.IMPORTANCE_LOW
        ).apply {
            description = "Беззвучні сповіщення у тихі години"
            setSound(null, null)
            enableVibration(false)
        }

        nm.createNotificationChannel(normal)
        nm.createNotificationChannel(silent)
    }

    fun processAndNotify(context: Context, prev: AppState?, cur: AppState) {
        val prefs = Prefs(context)
        ensureChannels(context)

        val d = cur.dtek
        val activeLine = d.getSelectedLine(prefs.selectedLineIndex)
        val lineTag = if (d.lines.size > 1) activeLine.label else activeLine.queueLabel

        val outageSig = "${d.isOutage}|${d.outageType}|${d.timeEnd}"
        val todaySig = "${d.todayKey}|${activeLine.queue}|${activeLine.scheduleToday.joinToString("")}"
        val tomorrowSig = "${d.tomorrowKey}|${activeLine.queue}|${activeLine.scheduleTomorrow.joinToString("")}"

        if (prev == null && prefs.lastNotifiedOutageSig.isBlank()) {
            prefs.lastNotifiedOutageSig = outageSig
            if (activeLine.scheduleToday.size == 48) prefs.lastNotifiedSchedTodaySig = todaySig
            if (activeLine.scheduleTomorrow.size == 48) prefs.lastNotifiedSchedTomorrowSig = tomorrowSig
            return
        }

        if (!prefs.notifMaster) {
            prefs.lastNotifiedOutageSig = outageSig
            if (activeLine.scheduleToday.size == 48) prefs.lastNotifiedSchedTodaySig = todaySig
            if (activeLine.scheduleTomorrow.size == 48) prefs.lastNotifiedSchedTomorrowSig = tomorrowSig
            return
        }

        val silent = prefs.isQuietNow()

        if (prefs.lastNotifiedOutageSig.isNotBlank() && prefs.lastNotifiedOutageSig != outageSig) {
            val title = when {
                d.isOutage && d.outageType == "emergency" -> "🚨 ДТЕК: Екстрене відключення"
                d.isOutage -> "🟠 ДТЕК: Планове відключення (ГПВ)"
                else -> "🟢 ДТЕК: Відключення завершено"
            }
            val bodyParts = mutableListOf<String>()
            if (d.isOutage) {
                if (d.reason.isNotBlank()) bodyParts.add(d.reason)
                if (d.timeEnd.isNotBlank()) bodyParts.add("Відновлення: ${d.timeEnd}")
            } else {
                bodyParts.add("За даними ДТЕК світло відновлено")
            }
            bodyParts.add("Напруга: ${cur.voltage.display}")
            sendNotification(context, 1001, title, bodyParts.joinToString(" • "), silent)
        }
        prefs.lastNotifiedOutageSig = outageSig

        if (activeLine.scheduleToday.size == 48) {
            val prevSig = prefs.lastNotifiedSchedTodaySig
            if (prevSig.isNotBlank() && prevSig.startsWith("${d.todayKey}|${activeLine.queue}|") && prevSig != todaySig) {
                sendNotification(
                    context,
                    1002,
                    "📅 Оновлено графік ($lineTag)",
                    "Сьогодні: ${ScheduleHelper.formatOffIntervalsShort(activeLine.scheduleToday)}",
                    silent
                )
            }
            prefs.lastNotifiedSchedTodaySig = todaySig
        }

        if (activeLine.scheduleTomorrow.size == 48) {
            val prevTom = prefs.lastNotifiedSchedTomorrowSig
            if (prevTom.isNotBlank() && prevTom != tomorrowSig) {
                val isNew = !prevTom.startsWith("${d.tomorrowKey}|${activeLine.queue}|")
                sendNotification(
                    context,
                    1003,
                    if (isNew) "📅 З'явився графік на завтра ($lineTag)" else "📅 Оновлено графік на завтра ($lineTag)",
                    "Відключення: ${ScheduleHelper.formatOffIntervalsShort(activeLine.scheduleTomorrow)}",
                    silent
                )
            }
            prefs.lastNotifiedSchedTomorrowSig = tomorrowSig
        }

        val liveSt = ScheduleHelper.computeLineStatus(d, activeLine)
        if (prefs.warnBeforeGpv && !liveSt.isOutage) {
            val nextOff = ScheduleHelper.findNextOffStartForLine(d.todayKey, d.tomorrowKey, activeLine)
            if (nextOff != null && nextOff.minutesUntil in 5..35) {
                val warnKey = "${activeLine.queue}#${nextOff.dayKey}#${nextOff.slotIdx}"
                if (prefs.lastPreGpvKey != warnKey) {
                    sendNotification(
                        context,
                        1004,
                        "⏳ Скоро відключення о ${nextOff.startHHMM} ($lineTag)",
                        "За графіком ГПВ через ~${nextOff.minutesUntil} хв",
                        silent
                    )
                    prefs.lastPreGpvKey = warnKey
                }
            }
        }

        if (prefs.warnVoltage && cur.voltage.online && cur.voltage.volts != null) {
            val v = cur.voltage.volts
            if (v < StateParser.VOLT_MIN_OK || v > StateParser.VOLT_MAX_OK) {
                val now = System.currentTimeMillis()
                if (now - prefs.lastVoltageAlertTs >= VOLT_COOLDOWN_MS) {
                    val label = if (v < StateParser.VOLT_MIN_OK) "Низька напруга" else "Висока напруга"
                    sendNotification(
                        context,
                        1005,
                        "⚠️ $label: $v В",
                        "Допустима норма 195–235 В • пров. Добровольців, 10",
                        silent
                    )
                    prefs.lastVoltageAlertTs = now
                }
            }
        }
    }

    private fun sendNotification(
        context: Context,
        id: Int,
        title: String,
        body: String,
        silent: Boolean
    ) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            val granted = ContextCompat.checkSelfPermission(
                context,
                Manifest.permission.POST_NOTIFICATIONS
            ) == PackageManager.PERMISSION_GRANTED
            if (!granted) return
        }

        val intent = Intent(context, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
        }
        val pi = PendingIntent.getActivity(
            context,
            id,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        val channelId = if (silent) CH_SILENT else CH_NORMAL
        val builder = NotificationCompat.Builder(context, channelId)
            .setSmallIcon(R.drawable.ic_notif_bolt)
            .setContentTitle(title)
            .setContentText(body)
            .setStyle(NotificationCompat.BigTextStyle().bigText(body))
            .setAutoCancel(true)
            .setContentIntent(pi)
            .setPriority(if (silent) NotificationCompat.PRIORITY_LOW else NotificationCompat.PRIORITY_HIGH)
            .setSilent(silent)

        try {
            NotificationManagerCompat.from(context).notify(id, builder.build())
        } catch (_: SecurityException) {
        }
    }
}
"""

FILES[f"{PKG_PATH}/SyncWorker.kt"] = """package ua.dnipro.d10svitlo

import android.content.Context
import androidx.work.Constraints
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import java.util.concurrent.TimeUnit

class SyncWorker(
    context: Context,
    params: WorkerParameters
) : Worker(context, params) {

    override fun doWork(): Result {
        return try {
            val prefs = Prefs(applicationContext)
            val prev = prefs.cachedStateJson?.let { runCatching { StateParser.parse(it) }.getOrNull() }
            val freshJson = ApiClient.fetchStateJson()
            val cur = StateParser.parse(freshJson)
            prefs.cachedStateJson = freshJson
            prefs.lastCachedTs = System.currentTimeMillis()

            NotificationHelper.processAndNotify(applicationContext, prev, cur)
            SvitloWidgetProvider.updateAllWidgets(applicationContext)
            Result.success()
        } catch (_: Exception) {
            Result.retry()
        }
    }

    companion object {
        private const val WORK_NAME = "d10_svitlo_periodic_sync_30m"
        private const val ONE_TIME_WORK = "d10_svitlo_widget_immediate_sync"

        fun schedulePeriodic(context: Context) {
            val constraints = Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build()
            val request = PeriodicWorkRequestBuilder<SyncWorker>(30, TimeUnit.MINUTES)
                .setConstraints(constraints)
                .build()
            WorkManager.getInstance(context).enqueueUniquePeriodicWork(
                WORK_NAME,
                ExistingPeriodicWorkPolicy.KEEP,
                request
            )
        }

        fun triggerImmediate(context: Context) {
            val constraints = Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build()
            val request = OneTimeWorkRequestBuilder<SyncWorker>()
                .setConstraints(constraints)
                .build()
            WorkManager.getInstance(context).enqueueUniqueWork(
                ONE_TIME_WORK,
                ExistingWorkPolicy.KEEP,
                request
            )
        }
    }
}
"""

FILES[f"{PKG_PATH}/HourBrickView.kt"] = """package ua.dnipro.d10svitlo

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Typeface
import android.view.View
import androidx.core.content.ContextCompat

class HourBrickView(context: Context) : View(context) {
    private var hourLabel: String = "0"
    private var firstColor: Int = ContextCompat.getColor(context, R.color.mint)
    private var secondColor: Int = ContextCompat.getColor(context, R.color.mint)
    private var isCurrent: Boolean = false

    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val borderPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val textPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = ContextCompat.getColor(context, R.color.brick_text)
        textAlign = Paint.Align.CENTER
        typeface = Typeface.DEFAULT_BOLD
    }

    private val rect = RectF()
    private val clipPath = Path()
    private val dp = resources.displayMetrics.density

    fun bind(hour: Int, slotFirst: String, slotSecond: String, current: Boolean) {
        hourLabel = hour.toString()
        firstColor = colorForSlot(slotFirst)
        secondColor = colorForSlot(slotSecond)
        isCurrent = current
        invalidate()
    }

    private fun colorForSlot(slot: String): Int {
        return when (ScheduleHelper.normalizeSlot(slot)) {
            "no" -> ContextCompat.getColor(context, R.color.terracotta)
            "maybe" -> ContextCompat.getColor(context, R.color.ochre)
            else -> ContextCompat.getColor(context, R.color.mint)
        }
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val w = width.toFloat()
        val h = height.toFloat()
        if (w <= 0f || h <= 0f) return

        val inset = if (isCurrent) 1.5f * dp else 0f
        val radius = 7f * dp
        rect.set(inset, inset, w - inset, h - inset)

        canvas.save()
        clipPath.reset()
        clipPath.addRoundRect(rect, radius, radius, Path.Direction.CW)
        canvas.clipPath(clipPath)

        val midX = w / 2f
        fillPaint.color = firstColor
        canvas.drawRect(rect.left, rect.top, midX + 0.5f, rect.bottom, fillPaint)
        fillPaint.color = secondColor
        canvas.drawRect(midX - 0.5f, rect.top, rect.right, rect.bottom, fillPaint)
        canvas.restore()

        if (isCurrent) {
            borderPaint.color = ContextCompat.getColor(context, R.color.brick_current_ring)
            borderPaint.strokeWidth = 2f * dp
            canvas.drawRoundRect(rect, radius, radius, borderPaint)
        }

        textPaint.color = ContextCompat.getColor(context, R.color.brick_text)
        textPaint.textSize = 11f * resources.displayMetrics.scaledDensity
        val fm = textPaint.fontMetrics
        val textY = h / 2f - (fm.ascent + fm.descent) / 2f
        canvas.drawText(hourLabel, w / 2f, textY, textPaint)
    }
}
"""

FILES[f"{PKG_PATH}/SvitloWidgetProvider.kt"] = """package ua.dnipro.d10svitlo

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.widget.RemoteViews
import androidx.core.content.ContextCompat

class SvitloWidgetProvider : AppWidgetProvider() {

    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray
    ) {
        for (appWidgetId in appWidgetIds) {
            updateSingleWidget(context, appWidgetManager, appWidgetId)
        }

        val prefs = Prefs(context)
        val stale = prefs.cachedStateJson == null ||
            (System.currentTimeMillis() - prefs.lastCachedTs) > 5L * 60L * 1000L
        if (stale) {
            SyncWorker.triggerImmediate(context)
        }
    }

    override fun onEnabled(context: Context) {
        super.onEnabled(context)
        SyncWorker.schedulePeriodic(context)
        SyncWorker.triggerImmediate(context)
    }

    companion object {
        fun updateAllWidgets(context: Context) {
            val manager = AppWidgetManager.getInstance(context)
            val ids = manager.getAppWidgetIds(ComponentName(context, SvitloWidgetProvider::class.java))
            for (id in ids) {
                updateSingleWidget(context, manager, id)
            }
        }

        private fun updateSingleWidget(
            context: Context,
            manager: AppWidgetManager,
            appWidgetId: Int
        ) {
            val rv = RemoteViews(context.packageName, R.layout.widget_svitlo)
            val prefs = Prefs(context)
            val state = prefs.cachedStateJson?.let { runCatching { StateParser.parse(it) }.getOrNull() }

            if (state != null) {
                val d = state.dtek
                val v = state.voltage
                val line = d.getSelectedLine(prefs.selectedLineIndex)
                val lineTag = if (d.lines.size > 1) line.label else line.queueLabel
                val live = ScheduleHelper.computeLineStatus(d, line)

                val barRes = when {
                    live.isEmergency -> R.drawable.bg_bar_red
                    live.isOutage -> R.drawable.bg_bar_terracotta
                    else -> R.drawable.bg_bar_mint
                }
                rv.setImageViewResource(R.id.w_status_bar, barRes)

                val title = when {
                    live.isEmergency ->
                        if (live.untilTime.isNotBlank()) "Аварія • до ${live.untilTime}" else "Аварія"
                    live.isOutage ->
                        if (live.untilTime.isNotBlank()) "За графіком • до ${live.untilTime}" else "За графіком ГПВ"
                    live.nextOffStart.isNotBlank() -> "Світло є • до ${live.nextOffStart}"
                    else -> "Світло є"
                }

                val subtitle = when {
                    live.isEmergency -> "Екстрене відключення • $lineTag"
                    live.isOutage -> "Планове ГПВ • $lineTag"
                    v.online && v.volts != null && v.volts < StateParser.VOLT_MIN_OK -> "Низька напруга • $lineTag"
                    v.online && v.volts != null && v.volts > StateParser.VOLT_MAX_OK -> "Висока напруга • $lineTag"
                    else -> "$lineTag • пров. Добровольців, 10"
                }

                rv.setTextViewText(R.id.w_title, title)
                rv.setTextViewText(R.id.w_subtitle, subtitle)

                rv.setTextViewText(R.id.w_volt_badge, v.widgetDisplay)
                val pillBg: Int
                val pillColor: Int
                if (v.online && v.volts != null) {
                    if (v.isNormal) {
                        pillBg = R.drawable.bg_widget_pill_green
                        pillColor = ContextCompat.getColor(context, R.color.volt_green)
                    } else {
                        pillBg = R.drawable.bg_widget_pill_red
                        pillColor = ContextCompat.getColor(context, R.color.volt_red)
                    }
                } else {
                    pillBg = R.drawable.bg_widget_pill_gray
                    pillColor = ContextCompat.getColor(context, R.color.volt_gray)
                }
                rv.setInt(R.id.w_volt_badge, "setBackgroundResource", pillBg)
                rv.setTextColor(R.id.w_volt_badge, pillColor)

                val timeTs = maxOf(v.updatedAt, d.checkedTs, state.serverTs)
                rv.setTextViewText(R.id.w_time, "↻ ${ScheduleHelper.formatHHMM(timeTs)}")
            } else {
                rv.setImageViewResource(R.id.w_status_bar, R.drawable.bg_bar_mint)
                rv.setTextViewText(R.id.w_title, "Д10 Світло")
                rv.setTextViewText(R.id.w_subtitle, "Оновлення даних...")
                rv.setTextViewText(R.id.w_volt_badge, "—")
                rv.setTextViewText(R.id.w_time, "↻ --:--")
            }

            val intent = Intent(context, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            }
            val pi = PendingIntent.getActivity(
                context,
                0,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            rv.setOnClickPendingIntent(R.id.widget_root, pi)

            manager.updateAppWidget(appWidgetId, rv)
        }
    }
}
"""

FILES[f"{PKG_PATH}/MainActivity.kt"] = """package ua.dnipro.d10svitlo

import android.Manifest
import android.app.TimePickerDialog
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.ColorStateList
import android.graphics.Color
import android.graphics.Typeface
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.View
import android.widget.ImageButton
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.appcompat.widget.SwitchCompat
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout
import java.util.concurrent.Executors

class MainActivity : AppCompatActivity() {

    private lateinit var prefs: Prefs
    private val executor = Executors.newSingleThreadExecutor()
    private val mainHandler = Handler(Looper.getMainLooper())

    private var currentState: AppState? = null
    private var selectedDay: String = "today"
    private var selectedTab: String = "home"
    private var isFetching: Boolean = false

    // Шапка и вкладки
    private lateinit var tvQueueBadge: TextView
    private lateinit var btnShare: ImageButton
    private lateinit var btnRefresh: ImageButton
    private lateinit var swipeRefresh: SwipeRefreshLayout
    private lateinit var tabHistory: ScrollView
    private lateinit var tabSettings: ScrollView
    private lateinit var navHomeLabel: TextView
    private lateinit var navHistoryLabel: TextView
    private lateinit var navSettingsLabel: TextView

    // Плашка автообновления (v1.2.0)
    private lateinit var cardUpdateBanner: LinearLayout
    private lateinit var tvUpdateTitle: TextView
    private lateinit var btnUpdateNow: TextView
    private lateinit var btnUpdateDismiss: TextView

    // Переключатель 2 линий
    private lateinit var cardLineSwitcher: LinearLayout
    private lateinit var btnLine1: LinearLayout
    private lateinit var dotLine1: View
    private lateinit var tvLine1: TextView
    private lateinit var btnLine2: LinearLayout
    private lateinit var dotLine2: View
    private lateinit var tvLine2: TextView

    // Статус и вольтаж
    private lateinit var viewStatusBar: View
    private lateinit var viewStatusDot: View
    private lateinit var tvStatusTop: TextView
    private lateinit var tvCheckedTime: TextView
    private lateinit var tvStatusMain: TextView
    private lateinit var tvAddress: TextView
    private lateinit var tvVoltPollBadge: TextView
    private lateinit var tvVolt24h: TextView
    private lateinit var tvVoltValue: TextView
    private lateinit var tvVoltHint: TextView

    // Карточка фактов ДТЭК
    private lateinit var cardFact: LinearLayout
    private lateinit var tvFactHeading: TextView
    private lateinit var tvFactReason: TextView
    private lateinit var tvFactEnd: TextView

    // График
    private lateinit var btnDayToday: TextView
    private lateinit var btnDayTomorrow: TextView
    private lateinit var tvSumOn: TextView
    private lateinit var tvSumOff: TextView
    private lateinit var bricksRow1: LinearLayout
    private lateinit var bricksRow2: LinearLayout
    private lateinit var timelineContainer: LinearLayout
    private lateinit var tvDtekUpdated: TextView

    // История
    private lateinit var tvHistoryHeader: TextView
    private lateinit var btnClearHistory: TextView
    private lateinit var historyListContainer: LinearLayout

    // Настройки
    private lateinit var swNotifMaster: SwitchCompat
    private lateinit var swWarnGpv: SwitchCompat
    private lateinit var swWarnVoltage: SwitchCompat
    private lateinit var swQuietHours: SwitchCompat
    private lateinit var layoutQuietTimes: LinearLayout
    private lateinit var tvQuietStart: TextView
    private lateinit var tvQuietEnd: TextView

    private val foregroundPollRunnable = Runnable {
        fetchFromServer(showSpinner = false)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        prefs = Prefs(this)
        NotificationHelper.ensureChannels(this)
        SyncWorker.schedulePeriodic(this)

        bindViews()
        setupListeners()
        initSettingsUi()
        requestNotificationsIfNeeded()

        prefs.cachedStateJson?.let { cached ->
            runCatching { StateParser.parse(cached) }.getOrNull()?.let { parsed ->
                currentState = parsed
                renderState(parsed)
            }
        }
    }

    override fun onResume() {
        super.onResume()
        fetchFromServer(showSpinner = currentState == null)
    }

    override fun onPause() {
        super.onPause()
        mainHandler.removeCallbacks(foregroundPollRunnable)
    }

    override fun onDestroy() {
        super.onDestroy()
        mainHandler.removeCallbacks(foregroundPollRunnable)
        executor.shutdown()
    }

    private fun bindViews() {
        tvQueueBadge = findViewById(R.id.tv_queue_badge)
        btnShare = findViewById(R.id.btn_share)
        btnRefresh = findViewById(R.id.btn_refresh)
        swipeRefresh = findViewById(R.id.swipe_refresh)
        tabHistory = findViewById(R.id.tab_history)
        tabSettings = findViewById(R.id.tab_settings)
        navHomeLabel = findViewById(R.id.nav_home_label)
        navHistoryLabel = findViewById(R.id.nav_history_label)
        navSettingsLabel = findViewById(R.id.nav_settings_label)

        cardUpdateBanner = findViewById(R.id.card_update_banner)
        tvUpdateTitle = findViewById(R.id.tv_update_title)
        btnUpdateNow = findViewById(R.id.btn_update_now)
        btnUpdateDismiss = findViewById(R.id.btn_update_dismiss)

        cardLineSwitcher = findViewById(R.id.card_line_switcher)
        btnLine1 = findViewById(R.id.btn_line_1)
        dotLine1 = findViewById(R.id.dot_line_1)
        tvLine1 = findViewById(R.id.tv_line_1)
        btnLine2 = findViewById(R.id.btn_line_2)
        dotLine2 = findViewById(R.id.dot_line_2)
        tvLine2 = findViewById(R.id.tv_line_2)

        viewStatusBar = findViewById(R.id.view_status_bar)
        viewStatusDot = findViewById(R.id.view_status_dot)
        tvStatusTop = findViewById(R.id.tv_status_top)
        tvCheckedTime = findViewById(R.id.tv_checked_time)
        tvStatusMain = findViewById(R.id.tv_status_main)
        tvAddress = findViewById(R.id.tv_address)
        tvVoltPollBadge = findViewById(R.id.tv_volt_poll_badge)
        tvVolt24h = findViewById(R.id.tv_volt_24h)
        tvVoltValue = findViewById(R.id.tv_volt_value)
        tvVoltHint = findViewById(R.id.tv_volt_hint)

        cardFact = findViewById(R.id.card_fact)
        tvFactHeading = findViewById(R.id.tv_fact_heading)
        tvFactReason = findViewById(R.id.tv_fact_reason)
        tvFactEnd = findViewById(R.id.tv_fact_end)

        btnDayToday = findViewById(R.id.btn_day_today)
        btnDayTomorrow = findViewById(R.id.btn_day_tomorrow)
        tvSumOn = findViewById(R.id.tv_sum_on)
        tvSumOff = findViewById(R.id.tv_sum_off)
        bricksRow1 = findViewById(R.id.bricks_row_1)
        bricksRow2 = findViewById(R.id.bricks_row_2)
        timelineContainer = findViewById(R.id.timeline_container)
        tvDtekUpdated = findViewById(R.id.tv_dtek_updated)

        tvHistoryHeader = findViewById(R.id.tv_history_header)
        btnClearHistory = findViewById(R.id.btn_clear_history)
        historyListContainer = findViewById(R.id.history_list_container)

        swNotifMaster = findViewById(R.id.sw_notif_master)
        swWarnGpv = findViewById(R.id.sw_warn_gpv)
        swWarnVoltage = findViewById(R.id.sw_warn_voltage)
        swQuietHours = findViewById(R.id.sw_quiet_hours)
        layoutQuietTimes = findViewById(R.id.layout_quiet_times)
        tvQuietStart = findViewById(R.id.tv_quiet_start)
        tvQuietEnd = findViewById(R.id.tv_quiet_end)
    }

    private fun setupListeners() {
        swipeRefresh.setColorSchemeColors(ContextCompat.getColor(this, R.color.mint))
        swipeRefresh.setOnRefreshListener { fetchFromServer(showSpinner = true) }

        btnRefresh.setOnClickListener {
            btnRefresh.animate().rotationBy(360f).setDuration(450).start()
            fetchFromServer(showSpinner = true)
        }

        btnShare.setOnClickListener { shareCurrentStatus() }

        btnUpdateNow.setOnClickListener {
            val rel = currentState?.appRelease
            val url = rel?.downloadUrl?.takeIf { it.isNotBlank() } ?: ApiClient.APK_DOWNLOAD_URL
            try {
                startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
            } catch (_: Exception) {
                Toast.makeText(this, "Не вдалося відкрити посилання оновлення", Toast.LENGTH_SHORT).show()
            }
        }

        btnUpdateDismiss.setOnClickListener {
            currentState?.appRelease?.let { rel ->
                prefs.dismissedUpdateCode = rel.versionCode
            }
            cardUpdateBanner.visibility = View.GONE
        }

        btnLine1.setOnClickListener { selectPowerLine(0) }
        btnLine2.setOnClickListener { selectPowerLine(1) }

        btnDayToday.setOnClickListener {
            selectedDay = "today"
            currentState?.let { st ->
                renderSchedule(st.dtek, st.dtek.getSelectedLine(prefs.selectedLineIndex))
            }
        }
        btnDayTomorrow.setOnClickListener {
            selectedDay = "tomorrow"
            currentState?.let { st ->
                renderSchedule(st.dtek, st.dtek.getSelectedLine(prefs.selectedLineIndex))
            }
        }

        btnClearHistory.setOnClickListener {
            prefs.historyClearedBeforeTs = System.currentTimeMillis()
            currentState?.let { renderHistory(it.dtek) }
            Toast.makeText(this, "Історію очищено", Toast.LENGTH_SHORT).show()
        }

        findViewById<View>(R.id.nav_home).setOnClickListener { switchTab("home") }
        findViewById<View>(R.id.nav_history).setOnClickListener { switchTab("history") }
        findViewById<View>(R.id.nav_settings).setOnClickListener { switchTab("settings") }

        findViewById<View>(R.id.btn_quiet_start).setOnClickListener {
            pickTime(prefs.quietStartMinutes) { newMins ->
                prefs.quietStartMinutes = newMins
                tvQuietStart.text = prefs.formatMinutes(newMins)
            }
        }
        findViewById<View>(R.id.btn_quiet_end).setOnClickListener {
            pickTime(prefs.quietEndMinutes) { newMins ->
                prefs.quietEndMinutes = newMins
                tvQuietEnd.text = prefs.formatMinutes(newMins)
            }
        }
    }

    private fun getInstalledVersionCode(): Int {
        return try {
            val pInfo = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                packageManager.getPackageInfo(packageName, PackageManager.PackageInfoFlags.of(0))
            } else {
                @Suppress("DEPRECATION")
                packageManager.getPackageInfo(packageName, 0)
            }
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                pInfo.longVersionCode.toInt()
            } else {
                @Suppress("DEPRECATION")
                pInfo.versionCode
            }
        } catch (_: Exception) {
            8
        }
    }

    private fun renderUpdateBanner(rel: AppReleaseInfo?) {
        val installedCode = getInstalledVersionCode()
        if (rel != null && rel.versionCode > installedCode && rel.versionCode != prefs.dismissedUpdateCode) {
            tvUpdateTitle.text = "✨ Доступне оновлення v${rel.versionName}"
            cardUpdateBanner.visibility = View.VISIBLE
        } else {
            cardUpdateBanner.visibility = View.GONE
        }
    }

    private fun selectPowerLine(index: Int) {
        val st = currentState ?: return
        if (index !in st.dtek.lines.indices) return
        if (prefs.selectedLineIndex == index) return

        prefs.selectedLineIndex = index
        renderState(st)
        SvitloWidgetProvider.updateAllWidgets(applicationContext)
    }

    private fun initSettingsUi() {
        swNotifMaster.isChecked = prefs.notifMaster
        swWarnGpv.isChecked = prefs.warnBeforeGpv
        swWarnVoltage.isChecked = prefs.warnVoltage
        swQuietHours.isChecked = prefs.quietHoursEnabled
        tvQuietStart.text = prefs.formatMinutes(prefs.quietStartMinutes)
        tvQuietEnd.text = prefs.formatMinutes(prefs.quietEndMinutes)

        styleAllSwitches()
        updateQuietTimesAlpha()

        swNotifMaster.setOnCheckedChangeListener { _, checked ->
            prefs.notifMaster = checked
            if (checked) requestNotificationsIfNeeded()
            styleSwitch(swNotifMaster)
        }
        swWarnGpv.setOnCheckedChangeListener { _, checked ->
            prefs.warnBeforeGpv = checked
            styleSwitch(swWarnGpv)
        }
        swWarnVoltage.setOnCheckedChangeListener { _, checked ->
            prefs.warnVoltage = checked
            styleSwitch(swWarnVoltage)
        }
        swQuietHours.setOnCheckedChangeListener { _, checked ->
            prefs.quietHoursEnabled = checked
            styleSwitch(swQuietHours)
            updateQuietTimesAlpha()
        }
    }

    private fun styleAllSwitches() {
        styleSwitch(swNotifMaster)
        styleSwitch(swWarnGpv)
        styleSwitch(swWarnVoltage)
        styleSwitch(swQuietHours)
    }

    private fun styleSwitch(sw: SwitchCompat) {
        val trackColor = if (sw.isChecked) {
            ContextCompat.getColor(this, R.color.switch_on)
        } else {
            ContextCompat.getColor(this, R.color.switch_off)
        }
        sw.trackTintList = ColorStateList.valueOf(trackColor)
        sw.thumbTintList = ColorStateList.valueOf(Color.parseColor("#F1F5F9"))
    }

    private fun updateQuietTimesAlpha() {
        layoutQuietTimes.alpha = if (prefs.quietHoursEnabled) 1.0f else 0.45f
    }

    private fun pickTime(currentMins: Int, onPicked: (Int) -> Unit) {
        val h = currentMins / 60
        val m = currentMins % 60
        TimePickerDialog(this, { _, pickedH, pickedM ->
            onPicked(pickedH * 60 + pickedM)
        }, h, m, true).show()
    }

    private fun switchTab(tab: String) {
        selectedTab = tab
        swipeRefresh.visibility = if (tab == "home") View.VISIBLE else View.GONE
        tabHistory.visibility = if (tab == "history") View.VISIBLE else View.GONE
        tabSettings.visibility = if (tab == "settings") View.VISIBLE else View.GONE

        val activeColor = ContextCompat.getColor(this, R.color.mint_text)
        val idleColor = ContextCompat.getColor(this, R.color.text_secondary)
        navHomeLabel.setTextColor(if (tab == "home") activeColor else idleColor)
        navHistoryLabel.setTextColor(if (tab == "history") activeColor else idleColor)
        navSettingsLabel.setTextColor(if (tab == "settings") activeColor else idleColor)
    }

    private fun requestNotificationsIfNeeded() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            val granted = ContextCompat.checkSelfPermission(
                this,
                Manifest.permission.POST_NOTIFICATIONS
            ) == PackageManager.PERMISSION_GRANTED
            if (!granted) {
                ActivityCompat.requestPermissions(
                    this,
                    arrayOf(Manifest.permission.POST_NOTIFICATIONS),
                    101
                )
            }
        }
    }

    private fun fetchFromServer(showSpinner: Boolean) {
        if (isFetching) return
        isFetching = true
        if (showSpinner) swipeRefresh.isRefreshing = true

        executor.execute {
            try {
                val prev = currentState
                val rawJson = ApiClient.fetchStateJson()
                val parsed = StateParser.parse(rawJson)
                prefs.cachedStateJson = rawJson
                prefs.lastCachedTs = System.currentTimeMillis()

                NotificationHelper.processAndNotify(applicationContext, prev, parsed)
                SvitloWidgetProvider.updateAllWidgets(applicationContext)

                mainHandler.post {
                    isFetching = false
                    swipeRefresh.isRefreshing = false
                    currentState = parsed
                    renderState(parsed)
                    scheduleNextForegroundPoll(parsed.voltage.nextPollSec)
                }
            } catch (_: Exception) {
                mainHandler.post {
                    isFetching = false
                    swipeRefresh.isRefreshing = false
                    if (showSpinner) {
                        Toast.makeText(this, "Не вдалося оновити дані", Toast.LENGTH_SHORT).show()
                    }
                    scheduleNextForegroundPoll(60)
                }
            }
        }
    }

    private fun scheduleNextForegroundPoll(nextPollSec: Int) {
        mainHandler.removeCallbacks(foregroundPollRunnable)
        val delayMs = nextPollSec.coerceIn(60, 600) * 1000L
        mainHandler.postDelayed(foregroundPollRunnable, delayMs)
    }

    private fun renderLineSwitcher(d: DtekState, selectedIdx: Int) {
        if (d.lines.size <= 1) {
            cardLineSwitcher.visibility = View.GONE
            return
        }

        cardLineSwitcher.visibility = View.VISIBLE
        val line1 = d.lines[0]
        val line2 = d.lines[1]
        val st1 = ScheduleHelper.computeLineStatus(d, line1)
        val st2 = ScheduleHelper.computeLineStatus(d, line2)

        dotLine1.setBackgroundResource(
            when {
                st1.isEmergency -> R.drawable.dot_red
                st1.isOutage -> R.drawable.dot_terracotta
                else -> R.drawable.dot_mint
            }
        )
        dotLine2.setBackgroundResource(
            when {
                st2.isEmergency -> R.drawable.dot_red
                st2.isOutage -> R.drawable.dot_terracotta
                else -> R.drawable.dot_mint
            }
        )

        tvLine1.text = "${line1.label} • ${if (st1.isOutage) "немає" else "є світло"}"
        tvLine2.text = "${line2.label} • ${if (st2.isOutage) "немає" else "є світло"}"

        val activeText = ContextCompat.getColor(this, R.color.text_primary)
        val idleText = ContextCompat.getColor(this, R.color.text_secondary)

        if (selectedIdx == 0) {
            btnLine1.setBackgroundResource(R.drawable.bg_line_active)
            tvLine1.setTextColor(activeText)
            btnLine2.background = null
            tvLine2.setTextColor(idleText)
        } else {
            btnLine2.setBackgroundResource(R.drawable.bg_line_active)
            tvLine2.setTextColor(activeText)
            btnLine1.background = null
            tvLine1.setTextColor(idleText)
        }
    }

    private fun renderState(state: AppState) {
        renderUpdateBanner(state.appRelease)

        val d = state.dtek
        val v = state.voltage
        val safeIdx = if (d.lines.isEmpty()) 0 else prefs.selectedLineIndex.coerceIn(0, d.lines.lastIndex)
        if (safeIdx != prefs.selectedLineIndex) {
            prefs.selectedLineIndex = safeIdx
        }

        val activeLine = d.getSelectedLine(safeIdx)
        val hasMultipleLines = d.lines.size > 1
        val lineTag = if (hasMultipleLines) activeLine.label else activeLine.queueLabel
        val live = ScheduleHelper.computeLineStatus(d, activeLine)

        renderLineSwitcher(d, safeIdx)

        tvQueueBadge.text = lineTag
        tvAddress.text = d.address

        val updTs = maxOf(v.updatedAt, d.checkedTs, state.serverTs)
        tvCheckedTime.text = "↻ ${ScheduleHelper.formatHHMM(updTs)}"

        when {
            live.isEmergency -> {
                viewStatusBar.setBackgroundResource(R.drawable.bg_bar_red)
                viewStatusDot.setBackgroundResource(R.drawable.dot_red)
                tvStatusTop.setTextColor(ContextCompat.getColor(this, R.color.volt_red))
                tvStatusTop.text = if (live.untilTime.isNotBlank()) "Аварія • до ${live.untilTime}" else "Аварія"
                tvStatusMain.text = "Екстрене відключення • $lineTag"
            }
            live.isOutage -> {
                viewStatusBar.setBackgroundResource(R.drawable.bg_bar_terracotta)
                viewStatusDot.setBackgroundResource(R.drawable.dot_terracotta)
                tvStatusTop.setTextColor(ContextCompat.getColor(this, R.color.terracotta_text))
                tvStatusTop.text = if (live.untilTime.isNotBlank()) "За графіком • до ${live.untilTime}" else "За графіком ГПВ"
                tvStatusMain.text = "Планове вимкнення ГПВ • $lineTag"
            }
            else -> {
                viewStatusBar.setBackgroundResource(R.drawable.bg_bar_mint)
                viewStatusDot.setBackgroundResource(R.drawable.dot_mint)
                tvStatusTop.setTextColor(ContextCompat.getColor(this, R.color.mint_text))
                tvStatusTop.text = if (live.nextOffStart.isNotBlank()) {
                    "Світло є • до ${live.nextOffStart}"
                } else {
                    "Світло є"
                }
                tvStatusMain.text = "Відключень не зафіксовано • $lineTag"
            }
        }

        val pollLabel = if (!v.online) {
            "офлайн"
        } else if (v.nextPollSec <= 90) {
            "опит 1 хв"
        } else {
            "опит ${v.nextPollSec / 60} хв"
        }
        tvVoltPollBadge.text = pollLabel

        tvVolt24h.text = if (v.min24h != null && v.max24h != null) {
            "Мін ${v.min24h} • Макс ${v.max24h} В (24 год)"
        } else {
            "Немає замірів за 24 год"
        }

        if (v.online && v.volts != null) {
            tvVoltValue.text = "${v.volts} В"
            tvVoltValue.textSize = 18.5f
            if (v.isNormal) {
                tvVoltValue.setTextColor(ContextCompat.getColor(this, R.color.volt_green))
                tvVoltHint.visibility = View.GONE
            } else {
                tvVoltValue.setTextColor(ContextCompat.getColor(this, R.color.volt_red))
                tvVoltHint.text = if (v.volts < StateParser.VOLT_MIN_OK) "низька напруга" else "висока напруга"
                tvVoltHint.visibility = View.VISIBLE
            }
        } else {
            tvVoltValue.text = StateParser.OFFLINE_TEXT
            tvVoltValue.textSize = 11.5f
            tvVoltValue.setTextColor(ContextCompat.getColor(this, R.color.volt_gray))
            tvVoltHint.visibility = View.GONE
        }

        if (live.isOutage) {
            cardFact.visibility = View.VISIBLE
            tvFactHeading.text = if (live.isEmergency) {
                "Аварійне відключення (ДТЕК)"
            } else {
                "Планове відключення (ДТЕК)"
            }
            val defaultReason = if (live.isEmergency) "Екстрене відключення" else "Стабілізаційне відключення (ГПВ)"
            tvFactReason.text = if (d.isOutage && d.reason.isNotBlank()) d.reason else "$defaultReason • $lineTag"
            val endStr = when {
                live.isEmergency && d.timeEnd.isNotBlank() -> "до ${d.timeEnd}"
                live.untilTime.isNotBlank() -> "до ${live.untilTime}"
                d.timeEnd.isNotBlank() -> "до ${d.timeEnd}"
                else -> "уточнюється"
            }
            tvFactEnd.text = endStr
            tvFactEnd.setTextColor(
                ContextCompat.getColor(
                    this,
                    if (live.isEmergency) R.color.volt_red else R.color.terracotta_text
                )
            )
        } else {
            cardFact.visibility = View.GONE
        }

        renderSchedule(d, activeLine)
        renderHistory(d)
    }

    private fun renderSchedule(d: DtekState, line: PowerLineSchedule) {
        val todayShort = ScheduleHelper.formatShortDay(d.todayKey)
        val hasTomorrow = line.scheduleTomorrow.size == 48
        val tomShort = ScheduleHelper.formatShortDay(d.tomorrowKey)

        btnDayToday.text = "Сьогодні ($todayShort)"
        btnDayTomorrow.text = if (hasTomorrow) "Завтра ($tomShort)" else "Завтра (ще немає)"

        if (selectedDay == "tomorrow" && !hasTomorrow) {
            selectedDay = "today"
        }

        val activeTextColor = ContextCompat.getColor(this, R.color.brick_text)
        val idleTextColor = ContextCompat.getColor(this, R.color.text_secondary)
        if (selectedDay == "today") {
            btnDayToday.setBackgroundResource(R.drawable.bg_segment_active)
            btnDayToday.setTextColor(activeTextColor)
            btnDayTomorrow.background = null
            btnDayTomorrow.setTextColor(idleTextColor)
        } else {
            btnDayTomorrow.setBackgroundResource(R.drawable.bg_segment_active)
            btnDayTomorrow.setTextColor(activeTextColor)
            btnDayToday.background = null
            btnDayToday.setTextColor(idleTextColor)
        }

        val slots = if (selectedDay == "today") line.scheduleToday else line.scheduleTomorrow
        tvDtekUpdated.text = if (d.dtekUpdateFact.isNotBlank()) {
            "📢 Графік оновлено ДТЕК: ${d.dtekUpdateFact}"
        } else if (d.checkedAt.isNotBlank()) {
            "📢 Перевірено ДТЕК: ${d.checkedAt}"
        } else {
            "📢 Графік ДТЕК"
        }

        bricksRow1.removeAllViews()
        bricksRow2.removeAllViews()
        timelineContainer.removeAllViews()

        if (slots.size != 48) {
            tvSumOn.text = "—"
            tvSumOff.text = "—"
            val emptyTv = TextView(this).apply {
                text = "Графік на цей день ще не опубліковано ДТЕК"
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.text_secondary))
                textSize = 13f
                gravity = Gravity.CENTER
                setPadding(0, dp(16), 0, dp(12))
            }
            timelineContainer.addView(emptyTv)
            return
        }

        var onSlots = 0
        var offSlots = 0
        for (s in slots) {
            if (ScheduleHelper.normalizeSlot(s) == "no") offSlots++ else onSlots++
        }
        tvSumOn.text = ScheduleHelper.formatDurationUk(onSlots * 30)
        tvSumOff.text = ScheduleHelper.formatDurationUk(offSlots * 30)

        val isTodayShown = selectedDay == "today" && d.todayKey == ScheduleHelper.todayKeyKyiv()
        val curHour = ScheduleHelper.currentHourKyiv()
        val curSlot = ScheduleHelper.currentSlotIndexKyiv()

        for (h in 0 until 24) {
            val brick = HourBrickView(this).apply {
                bind(
                    hour = h,
                    slotFirst = slots[h * 2],
                    slotSecond = slots[h * 2 + 1],
                    current = isTodayShown && h == curHour
                )
            }
            val lp = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.MATCH_PARENT, 1f).apply {
                val m = dp(2)
                setMargins(m, 0, m, 0)
            }
            if (h < 12) bricksRow1.addView(brick, lp) else bricksRow2.addView(brick, lp)
        }

        val intervals = ScheduleHelper.buildIntervals(slots)
        for (iv in intervals) {
            val isOff = iv.kind == "no"
            val isMaybe = iv.kind == "maybe"
            val isNow = isTodayShown && curSlot in iv.startSlot until iv.endSlot
            val isPast = isTodayShown && iv.endSlot <= curSlot
            val durStr = ScheduleHelper.formatDurationUk((iv.endSlot - iv.startSlot) * 30)
            val rangeStr = "${ScheduleHelper.slotToHHMM(iv.startSlot)} — ${ScheduleHelper.slotToHHMM(iv.endSlot)}"

            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply {
                    topMargin = dp(4)
                }
                if (isNow) {
                    setBackgroundResource(if (isOff) R.drawable.bg_now_row_off else R.drawable.bg_now_row_on)
                    setPadding(dp(10), dp(8), dp(10), dp(8))
                } else {
                    setPadding(dp(10), dp(4), dp(10), dp(4))
                }
                alpha = if (isPast) 0.52f else 1.0f
            }

            if (isOff) {
                val iconTv = TextView(this).apply {
                    text = "🪫"
                    textSize = 11.5f
                }
                row.addView(iconTv)
            } else {
                val dot = View(this).apply {
                    val sz = dp(9)
                    layoutParams = LinearLayout.LayoutParams(sz, sz).apply {
                        marginStart = dp(2)
                        marginEnd = dp(2)
                    }
                    setBackgroundResource(if (isMaybe) R.drawable.dot_ochre else R.drawable.dot_mint)
                }
                row.addView(dot)
            }

            val timeColor = when {
                isOff -> ContextCompat.getColor(this, R.color.terracotta_text)
                isNow -> ContextCompat.getColor(this, R.color.mint_text)
                else -> ContextCompat.getColor(this, R.color.text_primary)
            }
            val tvRange = TextView(this).apply {
                text = rangeStr
                textSize = 12.5f
                typeface = Typeface.DEFAULT_BOLD
                setTextColor(timeColor)
                setPadding(dp(8), 0, dp(8), 0)
            }
            row.addView(tvRange)

            val suffix = when {
                isOff -> "без світла"
                isMaybe -> "можливе"
                else -> "зі світлом"
            }
            val tvDur = TextView(this).apply {
                layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
                gravity = Gravity.END
                text = if (isNow) "ЗАРАЗ • $durStr $suffix" else "$durStr $suffix"
                textSize = 11.5f
                typeface = if (isNow) Typeface.DEFAULT_BOLD else Typeface.DEFAULT
                setTextColor(
                    if (isNow) timeColor else ContextCompat.getColor(this@MainActivity, R.color.text_secondary)
                )
            }
            row.addView(tvDur)

            timelineContainer.addView(row)
        }
    }

    private fun renderHistory(d: DtekState) {
        val clearedBefore = prefs.historyClearedBeforeTs
        val items = d.history.filter { it.ts == 0L || it.ts > clearedBefore }.take(20)
        tvHistoryHeader.text = "Історія подій (${items.size}/20)"
        historyListContainer.removeAllViews()

        if (items.isEmpty()) {
            val emptyCard = TextView(this).apply {
                setBackgroundResource(R.drawable.bg_card)
                text = "Подій поки немає"
                textSize = 13f
                gravity = Gravity.CENTER
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.text_secondary))
                setPadding(dp(16), dp(24), dp(16), dp(24))
            }
            historyListContainer.addView(emptyCard)
            return
        }

        for (item in items) {
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                setBackgroundResource(R.drawable.bg_card)
                setPadding(dp(14), dp(12), dp(14), dp(12))
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply {
                    bottomMargin = dp(10)
                }
            }

            val topRow = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
            }

            val tvTitle = TextView(this).apply {
                layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
                text = "⚡ ${item.title}"
                textSize = 13.5f
                typeface = Typeface.DEFAULT_BOLD
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.text_primary))
            }
            val tvTime = TextView(this).apply {
                text = item.timeStr
                textSize = 11.5f
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.text_secondary))
                setPadding(dp(8), 0, 0, 0)
            }
            topRow.addView(tvTitle)
            topRow.addView(tvTime)
            card.addView(topRow)

            if (item.details.isNotBlank()) {
                val tvDetails = TextView(this).apply {
                    text = item.details
                    textSize = 12f
                    setTextColor(ContextCompat.getColor(this@MainActivity, R.color.text_secondary))
                    setPadding(0, dp(4), 0, 0)
                }
                card.addView(tvDetails)
            }

            historyListContainer.addView(card)
        }
    }

    private fun shareCurrentStatus() {
        val st = currentState
        if (st == null) {
            Toast.makeText(this, "Дані ще завантажуються", Toast.LENGTH_SHORT).show()
            return
        }
        val d = st.dtek
        val v = st.voltage
        val sb = StringBuilder()

        if (d.lines.size > 1) {
            sb.append("⚡ Д10 Світло — ${d.address} (${d.lines.size} лінії)\\n")
            sb.append("🔌 Напруга вдома: ${v.display}\\n")
            sb.append("📅 Сьогодні (${ScheduleHelper.formatShortDay(d.todayKey)}):\\n")
            for (ln in d.lines) {
                sb.append("• ${ln.label}: ${ScheduleHelper.formatOffIntervalsShort(ln.scheduleToday)}\\n")
            }
            if (d.lines.any { it.scheduleTomorrow.size == 48 }) {
                sb.append("📅 Завтра (${ScheduleHelper.formatShortDay(d.tomorrowKey)}):\\n")
                for (ln in d.lines) {
                    sb.append("• ${ln.label}: ${ScheduleHelper.formatOffIntervalsShort(ln.scheduleTomorrow)}\\n")
                }
            }
        } else {
            val line = d.getSelectedLine(0)
            sb.append("⚡ Д10 Світло — ${d.address} (${line.queueLabel})\\n")
            if (d.isOutage) {
                sb.append("🔴 Статус: ${d.statusTitle}")
                if (d.timeEnd.isNotBlank()) sb.append(" (до ${d.timeEnd})")
                sb.append("\\n")
            } else {
                sb.append("🟢 Статус: Світло є\\n")
            }
            sb.append("🔌 Напруга вдома: ${v.display}\\n")
            sb.append("📅 Сьогодні (${ScheduleHelper.formatShortDay(d.todayKey)}): ${ScheduleHelper.formatOffIntervalsShort(line.scheduleToday)}\\n")
            if (line.scheduleTomorrow.size == 48) {
                sb.append("📅 Завтра (${ScheduleHelper.formatShortDay(d.tomorrowKey)}): ${ScheduleHelper.formatOffIntervalsShort(line.scheduleTomorrow)}\\n")
            }
        }
        sb.append("🌐 Сайт і додаток: ${ApiClient.BASE_URL}")

        val shareIntent = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_TEXT, sb.toString().trim())
        }
        startActivity(Intent.createChooser(shareIntent, "Поділитися графіком"))
    }

    private fun dp(value: Int): Int {
        return (value * resources.displayMetrics.density).toInt()
    }
}
"""


def main() -> None:
    for rel_path, content in FILES.items():
        target = BASE_DIR / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
    print(f"[D10 Svitlo] Успешно сгенерирован Android-проект v1.2.0 (versionCode = 8): {len(FILES)} файлов в {BASE_DIR}")


if __name__ == "__main__":
    main()
