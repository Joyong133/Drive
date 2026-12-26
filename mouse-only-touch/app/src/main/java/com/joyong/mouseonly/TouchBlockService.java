package com.joyong.mouseonly;

import android.accessibilityservice.AccessibilityService;
import android.accessibilityservice.AccessibilityServiceInfo;
import android.accessibilityservice.TouchInteractionController;
import android.annotation.SuppressLint;
import android.content.SharedPreferences;
import android.hardware.input.InputManager;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.util.Log;
import android.view.Display;
import android.view.InputDevice;
import android.view.MotionEvent;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;
import android.widget.Toast;

/**
 * 블루투스 마우스가 연결된 동안 터치스크린 이벤트를 받아서 버린다.
 * 마우스 이벤트는 가로채지 않으므로 평소대로 앱에 전달된다.
 * 서비스가 꺼지거나 죽으면 시스템이 가로채기를 해제하므로 터치가 복구된다.
 */
public class TouchBlockService extends AccessibilityService
        implements InputManager.InputDeviceListener,
        SharedPreferences.OnSharedPreferenceChangeListener {

    private static final String TAG = "TouchBlockService";

    private final TouchInteractionController.Callback discardTouches =
            new TouchInteractionController.Callback() {
                @Override public void onMotionEvent(MotionEvent event) {}
                @Override public void onStateChanged(int state) {}
            };

    private InputManager inputManager;
    private boolean blocking;
    private boolean guarding;
    private long lastExitAt;
    private int exitStreak;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable updateLater = this::update;
    private final Runnable recheck = () -> {
        if (LockTimer.isLocked(this)) leaveIfTamperScreen();
    };

    @Override
    protected void onServiceConnected() {
        blocking = false;
        guarding = false;
        if (inputManager == null) {
            inputManager = getSystemService(InputManager.class);
            inputManager.registerInputDeviceListener(this, null);
            Prefs.get(this).registerOnSharedPreferenceChangeListener(this);
        }
        update();
    }

    @Override
    public void onDestroy() {
        handler.removeCallbacksAndMessages(null);
        if (inputManager != null) {
            inputManager.unregisterInputDeviceListener(this);
            Prefs.get(this).unregisterOnSharedPreferenceChangeListener(this);
            inputManager = null;
        }
        super.onDestroy();
    }

    private void update() {
        updateGuard();
        updateBlocking();
    }

    /** 잠금 타이머가 도는 동안에만 화면 전환 이벤트를 받는다. */
    private void updateGuard() {
        LockTimer.releaseIfExpired(this);
        long remaining = LockTimer.remaining(this);
        boolean guard = remaining > 0;

        handler.removeCallbacks(updateLater);
        if (guard) handler.postDelayed(updateLater, remaining + 100);
        if (guard == guarding) return;

        AccessibilityServiceInfo info = getServiceInfo();
        if (info == null) return;
        info.eventTypes = guard
                ? AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED
                        | AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED
                : 0;
        setServiceInfo(info);
        guarding = guard;
        Log.i(TAG, "guarding = " + guard);
        if (guard) leaveIfTamperScreen();
    }

    private void updateBlocking() {
        boolean block = Prefs.isEnabled(this) && MouseDetector.findBluetoothMouse(this) != null;
        if (block == blocking) return;

        AccessibilityServiceInfo info = getServiceInfo();
        if (info == null) return; // 서비스 연결이 이미 끊긴 상태

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
            interceptTouchscreen(info, block);
        } else {
            interceptWithTouchController(info, block);
        }
        blocking = block;
        Log.i(TAG, "touch blocking = " + block);
        Toast.makeText(this,
                block ? "블루투스 마우스 연결됨: 터치 잠금" : "터치 잠금 해제",
                Toast.LENGTH_SHORT).show();
    }

    @SuppressLint({"NewApi", "WrongConstant"})
    private void interceptTouchscreen(AccessibilityServiceInfo info, boolean block) {
        info.setMotionEventSources(block ? InputDevice.SOURCE_TOUCHSCREEN : 0);
        setServiceInfo(info);
    }

    private void interceptWithTouchController(AccessibilityServiceInfo info, boolean block) {
        TouchInteractionController controller =
                getTouchInteractionController(Display.DEFAULT_DISPLAY);
        if (block) {
            controller.registerCallback(null, discardTouches);
            info.flags |= AccessibilityServiceInfo.FLAG_REQUEST_TOUCH_EXPLORATION_MODE;
            setServiceInfo(info);
        } else {
            info.flags &= ~AccessibilityServiceInfo.FLAG_REQUEST_TOUCH_EXPLORATION_MODE;
            setServiceInfo(info);
            controller.unregisterCallback(discardTouches);
        }
    }

    @Override public void onMotionEvent(MotionEvent event) {
        // 가로챈 터치는 그대로 버린다.
    }

    @Override public void onInputDeviceAdded(int id) { update(); }
    @Override public void onInputDeviceRemoved(int id) { update(); }
    @Override public void onInputDeviceChanged(int id) { update(); }
    @Override public void onSharedPreferenceChanged(SharedPreferences p, String key) { update(); }

    @Override
    public void onAccessibilityEvent(AccessibilityEvent event) {
        if (!LockTimer.isLocked(this)) {
            update();
        } else if (isSettingsPackage(event.getPackageName())) {
            leaveIfTamperScreen();
        }
    }

    /**
     * 설정이나 앱 삭제 화면에 이 앱의 이름이 보이면 뒤로 나간다.
     * 접근성 끄기, 강제 종료, 데이터 삭제, 기기 관리자 해제, 앱 삭제가 모두 해당한다.
     */
    private void leaveIfTamperScreen() {
        AccessibilityNodeInfo root = getRootInActiveWindow();
        if (root == null || !isSettingsPackage(root.getPackageName())) return;
        if (root.findAccessibilityNodeInfosByText(getString(R.string.app_name)).isEmpty()) return;

        long now = SystemClock.uptimeMillis();
        if (now - lastExitAt < 500) {
            // 뒤로 가기가 반영되는 동안 중복 실행을 막되, 그대로 머물면 다시 확인한다.
            handler.removeCallbacks(recheck);
            handler.postDelayed(recheck, 500);
            return;
        }
        exitStreak = now - lastExitAt < 2000 ? exitStreak + 1 : 1;
        lastExitAt = now;
        boolean stuck = exitStreak > 3;
        performGlobalAction(stuck ? GLOBAL_ACTION_HOME : GLOBAL_ACTION_BACK);
        Log.i(TAG, "left protected screen, home = " + stuck);
        if (exitStreak == 1) {
            Toast.makeText(this, "잠금 타이머가 끝날 때까지 열 수 없습니다",
                    Toast.LENGTH_SHORT).show();
        }
        handler.removeCallbacks(recheck);
        handler.postDelayed(recheck, 600);
    }

    private static boolean isSettingsPackage(CharSequence packageName) {
        if (packageName == null) return false;
        String name = packageName.toString();
        return name.contains("settings")
                || name.contains("packageinstaller")
                || name.contains("permissioncontroller")
                || name.contains("securitycenter")
                || name.equals("com.samsung.accessibility");
    }

    @Override public void onInterrupt() {}
}
