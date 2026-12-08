# 접근성 서비스에서 Choreographer 프레임 콜백이 영영 오지 않는다 (Galaxy)

> 실측 출처: 개인 Android 앱 개발 중 실기기에서 겪은 것. 앱 이름은 뺐다.

## 환경
Galaxy S23 (SM-S916N), Android 16 (SDK 36), One UI. 접근성 서비스가 `TYPE_ACCESSIBILITY_OVERLAY` 창을 띄우고,
그 프로세스에는 Activity 가 떠 있지 않은 상태(다른 앱이 맨 앞).

## 증상
오버레이 버튼을 누르면 버튼을 `View.INVISIBLE` 로 숨긴 뒤 `Choreographer.postFrameCallback` 을 두 번 기다리고
`takeScreenshot()` 을 부르게 했는데, 버튼이 숨은 채로 멈추고 아무것도 저장되지 않았다. 예외도 ANR 도 없다.
그 프로세스 logcat 에 이 줄만 남는다.

```
D Choreographer: CoreRune.SYSPERF_ACTIVE_APP_BBA_ENABLE : stop animation in background states
D VRI[]@...: Not drawing due to not visible. Reason=View.INVISIBLE
```

Robolectric 시험은 프레임을 바로 돌려줘서 통과한다. 실기기에서만 보인다.

## 원인
One UI 가 "배경 상태" 프로세스의 Choreographer 프레임 콜백을 멈춘다(`SYSPERF_ACTIVE_APP_BBA`).
Activity 없이 접근성 서비스만 도는 프로세스는 배경으로 취급된다. 게다가 우리 창은 막 INVISIBLE 이 돼서
그릴 것이 없으니, 프레임을 깨울 일도 없다. 그래서 `postFrameCallback` 이 영영 불리지 않고 코루틴이 그 자리에 걸린다.

## 해결
프레임 대신 시간으로 기다린다. 창을 숨기고 `delay(64ms)`(60Hz 프레임 서너 개) 뒤에 `takeScreenshot()` 을 부른다.
실기기에서 찍힌 그림에 버튼이 남지 않는 것을 버튼 자리 픽셀로 확인했다.

통하지 않은 것: 없음(처음 시도가 바로 통함). `withTimeout` 으로 프레임 대기에 상한을 두는 방법도 있지만, 어차피
프레임이 안 오는 기기에서는 매번 상한까지 기다리게 되니 처음부터 시간으로 기다리는 쪽이 단순하다.

## 재발 방지
- 접근성 서비스·오버레이처럼 Activity 없이 도는 코드에서 Choreographer 프레임을 "다음 단계로 가는 신호"로 쓰지 않는다.
- 숨김·표시 후 대기가 필요한 흐름은 `finally` 에서 반드시 다시 보이게 해 둔다. 대기가 걸리면 버튼이 사라진 채로 남는다.
- Compose 애니메이션(프레임 시계)도 같은 이유로 그 프로세스에서는 멈출 수 있다. 애니메이션이 끝나야 넘어가는 로직을 두지 않는다.
