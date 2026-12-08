# 오버레이 창의 ComposeView 가 붙는 순간 `ViewTreeLifecycleOwner not found` 로 죽는다

> 실측 출처: 개인 Android 앱 개발 중 실기기에서 겪은 것. 앱 이름은 뺐다.

## 환경
Jetpack Compose (Compose BOM 2026.08.00), 서비스(접근성 서비스)에서 `WindowManager.addView` 로 띄운 창. 창의 맨 위 View 는
직접 만든 `FrameLayout`, 그 안에 `ComposeView`.

## 증상
접근성 서비스를 켜는 순간 프로세스가 죽고, 시스템 접근성 설정에 그 서비스가 "Crashed services" 로 남는다.

```
java.lang.IllegalStateException: ViewTreeLifecycleOwner not found from com.example.Overlay$TouchFrame{...}
    at androidx.compose.ui.platform.WindowRecomposer_androidKt.createLifecycleAwareWindowRecomposer
    at androidx.compose.ui.platform.AbstractComposeView.onAttachedToWindow
```

`ComposeView` 에 `setViewTreeLifecycleOwner` 등을 분명히 달았는데도 난다. Robolectric 화면 시험은 ComposeView 를
따로 그려서 이 경로를 타지 않아 통과한다.

## 원인
Compose 는 창의 recomposer 를 만들 때 **창의 맨 위 View(rootView)** 에서 owner 를 찾는다(`findViewTreeLifecycleOwner`
는 그 View 에서 위로만 올라간다). owner 를 자식인 ComposeView 에만 달면 맨 위 FrameLayout 에서 시작한 검색이 못 찾는다.
메시지의 `from ...TouchFrame` 이 그 맨 위 View 다.

## 해결
owner 세 개(`setViewTreeLifecycleOwner`·`setViewTreeSavedStateRegistryOwner`·`setViewTreeViewModelStoreOwner`)를
**`WindowManager.addView` 에 넘기는 맨 위 View** 에 단다. ComposeView 가 곧 맨 위 View 면 거기에 달면 된다.

## 재발 방지
오버레이 창을 감싸는 View 를 하나 더 두면 owner 를 그 바깥 View 로 옮긴다. 오버레이를 바꾸면 실기기에서 서비스를 켜서
"Crashed services" 가 비어 있는지(`dumpsys accessibility`) 본다.
