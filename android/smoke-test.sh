#!/usr/bin/env bash
# Installs the test app on an emulator, then checks that the app opens and the test banner loads.
set -euo pipefail
export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/emulator:$ANDROID_HOME/platform-tools:$PATH"
export ANDROID_AVD_HOME="$HOME/.android/avd"; mkdir -p "$ANDROID_AVD_HOME" shots
sudo chmod 666 /dev/kvm
IMG="system-images;android-36;google_apis;x86_64"
(yes || true) | sdkmanager --install emulator platform-tools "$IMG" >/dev/null
echo no | avdmanager create avd -n t -k "$IMG" -d pixel_6 --force
emulator -avd t -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect -memory 3072 >/tmp/emu.log 2>&1 &
timeout 420 adb wait-for-device shell 'while [ "$(getprop sys.boot_completed)" != 1 ]; do sleep 2; done'
sleep 20
PKG=com.gamedayradar.app
python3 -c "import PIL" 2>/dev/null || pip install -q --break-system-packages pillow
adb install -r android/app/build/outputs/apk/debug/app-debug.apk
adb shell pm grant $PKG android.permission.ACCESS_COARSE_LOCATION
adb logcat -c
adb shell am start -W -n $PKG/.MainActivity --ez ci true
for i in $(seq 40); do
  adb logcat -d -s GameDayRadar:V > shots/log.txt
  grep -q "page finished" shots/log.txt && grep -q "banner loaded" shots/log.txt && break; sleep 3
done
sleep 12
adb exec-out screencap -p > shots/1-home.png
# Open Settings (gear, top right), then press Back: it should return to the games, still in the app.
W=$(adb shell wm size | grep -oE '[0-9]+x' | tr -d x)
adb shell uiautomator dump /sdcard/u.xml >/dev/null || true; adb pull /sdcard/u.xml shots/ui.xml || true
adb shell input tap $((W-85)) 235; sleep 3
adb exec-out screencap -p > shots/2-settings.png
adb shell input keyevent BACK; sleep 3
adb exec-out screencap -p > shots/3-back.png
adb shell dumpsys activity activities | grep -E "topResumedActivity" | tee shots/top.txt || true
# No internet: the Try again screen.
adb shell am force-stop $PKG; adb shell cmd connectivity airplane-mode enable; sleep 4
adb shell am start -W -n $PKG/.MainActivity --ez ci true; sleep 10
adb exec-out screencap -p > shots/4-offline.png
adb logcat -d | grep -E "FATAL EXCEPTION|AndroidRuntime" -A12 > shots/crash.txt || true
# Small copies in the log, so the screens can be checked without downloading anything.
for f in shots/*.png; do
  echo "IMG $(basename "$f") $(python3 - "$f" <<'PY'
import sys,io,base64
from PIL import Image
im=Image.open(sys.argv[1]).convert("RGB"); im.thumbnail((420,950)); b=io.BytesIO(); im.save(b,"JPEG",quality=70); print(base64.b64encode(b.getvalue()).decode())
PY
)"
done
cat shots/log.txt
echo "--- crashes:"; cat shots/crash.txt
grep -q "page finished, failed=false" shots/log.txt
grep -q "banner loaded" shots/log.txt
! grep -q "Process: $PKG" shots/crash.txt
