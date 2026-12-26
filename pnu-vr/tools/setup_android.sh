#!/bin/bash
# Godot 4.7.2 안드로이드(그래들) 템플릿을 공식 소스 + Maven 공식 AAR 로 조립하고 Quest 용으로 손본다.
set -e
GODOT_SRC=${GODOT_SRC:-/home/user/godotengine/godot}; MVN=${MVN:-/home/user/work/maven}
TD=${GODOT_TEMPLATES:-$HOME/.local/share/godot/export_templates/4.7.2.stable}; J=$GODOT_SRC/platform/android/java
A=$(mktemp -d); mkdir -p "$TD" "$MVN"
[ -s "$MVN/godot-4.7.2.stable.aar" ] || curl -fsS --retry 5 --retry-delay 20 -o "$MVN/godot-4.7.2.stable.aar" https://repo1.maven.org/maven2/org/godotengine/godot/4.7.2.stable/godot-4.7.2.stable.aar
cp -r $J/app/. $A/; cp -r $J/gradle $J/gradlew $J/gradlew.bat $A/
mkdir -p $A/libs/release $A/libs/debug
cp "$MVN/godot-4.7.2.stable.aar" $A/libs/release/godot-lib.template_release.aar
cp "$MVN/godot-4.7.2.stable.aar" $A/libs/debug/godot-lib.template_debug.aar
# 직접 빌드한 Quest 전용 엔진이 있으면 바꿔 넣는다(tools/build_engine.sh android)
SO=$J/lib/libs/release/arm64-v8a/libgodot_android.so
if [ -s "$SO" ]; then (B=$(mktemp -d); cd "$B"; for v in release debug; do F=$A/libs/$v/godot-lib.template_$v.aar; rm -rf ./*; unzip -qo "$F"; rm -rf jni/armeabi-v7a jni/x86 jni/x86_64; cp "$SO" jni/arm64-v8a/; rm -f "$F"; zip -qr -1 "$F" .; done; rm -rf "$B"); fi
# 로컬 그래들 사용 (배포 zip 을 다시 받지 않음)
printf '#!/bin/sh\nexec %s "$@"\n' "$(command -v gradle || echo /opt/gradle/bin/gradle)" > $A/gradlew; chmod +x $A/gradlew
# Khronos OpenXR 로더 (Quest 정식 지원)
python3 - "$A" <<'PY'
import sys,re
p=sys.argv[1]+'/build.gradle'; s=open(p).read()
s=s.replace('''    // Godot user plugins remote dependencies''','''    implementation "org.khronos.openxr:openxr_loader_for_android:$versions.openxrLoaderVersion"

    // Godot user plugins remote dependencies''',1); open(p,'w').write(s)
p=sys.argv[1]+'/src/main/AndroidManifest.xml'; s=open(p).read()
s=s.replace('    <application','''    <uses-feature android:name="android.hardware.vr.headtracking" android:required="true" android:version="1" />
    <uses-feature android:name="oculus.software.handtracking" android:required="false" />
    <uses-permission android:name="com.oculus.permission.HAND_TRACKING" />
    <uses-permission android:name="org.khronos.openxr.permission.OPENXR" />
    <uses-permission android:name="org.khronos.openxr.permission.OPENXR_SYSTEM" />
    <application''',1)
s=s.replace('''        <profileable''','''        <meta-data android:name="com.oculus.supportedDevices" android:value="quest2|questpro|quest3|quest3s" />
        <meta-data android:name="com.oculus.vr.focusaware" android:value="true" />
        <meta-data android:name="com.oculus.handtracking.frequency" android:value="HIGH" />
        <profileable''',1)
s=s.replace('''                <category android:name="android.intent.category.LAUNCHER" />''','''                <category android:name="android.intent.category.LAUNCHER" />
                <category android:name="com.oculus.intent.category.VR" />
                <category android:name="org.khronos.openxr.intent.category.IMMERSIVE_HMD" />''',1); open(p,'w').write(s)
PY
# 자바 코드도 눌러 담는다(APK 3 MB 절약)
sed -i "0,/packagingOptions {/s//packagingOptions {\n        dex { useLegacyPackaging true }/" "$A/build.gradle"
rm -f "$TD/android_source.zip"; (cd $A && zip -qr -1 "$TD/android_source.zip" .); echo 4.7.2.stable > "$TD/version.txt"; rm -rf "$A"
ls -la "$TD"
