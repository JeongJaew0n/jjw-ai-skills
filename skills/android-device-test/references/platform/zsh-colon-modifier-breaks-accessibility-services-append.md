# zsh 에서 `"$cur:com..."` 로 접근성 서비스를 이어 붙이면 목록이 통째로 지워진다

> 실측 출처: 개인 Android 앱 개발 중 실기기에서 겪은 것. 앱 이름은 뺐다.

## 환경
macOS zsh, adb 로 `settings put secure enabled_accessibility_services`. Galaxy S23 (Android 16 / One UI).

## 증상
이미 켜진 다른 앱의 접근성 서비스 뒤에 우리 서비스를 `:` 로 이어 붙였는데, 바로 뒤에
`settings get secure enabled_accessibility_services` 가 `null`, `accessibility_enabled` 가 `0` 이 된다.
원래 켜져 있던 다른 앱의 서비스까지 꺼진다(2026-12-04, 같은 폰의 다른 앱 서비스가 약 40초 꺼졌다).

```
cur=$(adb shell settings get secure enabled_accessibility_services | tr -d '\r')
adb shell settings put secure enabled_accessibility_services "$cur:<pkg>/<service>"
```

logcat 에 실제로 들어간 값이 보인다 — 콜론 뒤 `c` 가 사라졌다:
```
HBD : s Universal SwitchOn :  <다른 앱>/.SomeServiceom.<우리 앱>/...
```

## 원인
zsh 는 `$name:x` 를 **변수 수식자**(history modifier)로 읽는다. `:c` 는 "명령 경로로 바꾸기" 수식자라
`$cur:c` 가 `$cur` 로 바뀌고 `:c` 두 글자가 먹힌다. 그래서 두 서비스 이름이 콜론 없이 붙은 깨진 값이 들어가고,
시스템(AccessibilityManagerService)은 알아볼 수 없는 목록을 비우고 `accessibility_enabled` 를 0 으로 내린다.
bash 에서는 일어나지 않는다. `:a`·`:h`·`:t`·`:r`·`:e`·`:l`·`:u`·`:q`… 로 시작하는 이름이면 모두 같은 일이 난다.

## 해결
변수를 **중괄호로 닫는다**: `"${cur}:<pkg>/..."`. 넣은 뒤 반드시 다시 읽어 확인한다.
```
cur=$(adb shell settings get secure enabled_accessibility_services | tr -d '\r')
adb shell settings put secure enabled_accessibility_services "${cur}:<pkg>/<service>"
adb shell settings get secure enabled_accessibility_services   # 두 서비스가 : 로 이어졌는지
adb shell dumpsys accessibility | grep -E "Enabled services"
```
지워졌으면 스냅샷(`android-device.py snapshot`)에 기록된 원래 값 + 우리 서비스를 그대로 다시 넣고
`accessibility_enabled 1` 을 넣는다.

## 재발 방지
- 셸 변수 뒤에 `:` 이 바로 오는 자리는 늘 `${var}` 로 쓴다(PATH 조립도 같다).
- 남의 서비스가 든 설정을 고친 직후에는 값을 다시 읽어 남의 항목이 그대로인지 본다.
