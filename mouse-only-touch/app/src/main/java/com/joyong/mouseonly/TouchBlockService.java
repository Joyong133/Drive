package com.joyong.mouseonly;

import android.accessibilityservice.AccessibilityService;
import android.accessibilityservice.AccessibilityServiceInfo;
import android.accessibilityservice.TouchInteractionController;
import android.annotation.SuppressLint;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.hardware.input.InputManager;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.util.Log;
import android.view.Display;
import android.view.Gravity;
import android.view.InputDevice;
import android.view.MotionEvent;
import android.view.WindowManager;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;
import android.widget.TextView;
import android.widget.Toast;

import java.util.ArrayDeque;

/**
 * 블루투스 마우스가 연결된 동안 터치스크린 이벤트를 받아서 버린다.
 * 잠금 타이머 중에 마우스가 끊기면 화면을 정한 시간만큼 눌러야 터치가 풀린다.
 * 마우스 이벤트는 가로채지 않으므로 평소대로 앱에 전달된다.
 * 서비스가 꺼지거나 죽으면 시스템이 가로채기를 해제하므로 터치가 복구된다.
 */
public class TouchBlockService extends AccessibilityService
        implements InputManager.InputDeviceListener,
        SharedPreferences.OnSharedPreferenceChangeListener {

    private static final String TAG = "TouchBlockService";
    private static final long RECHECK_MS = 400;

    private enum Mode {
        /** 터치 가능 */
        FREE,
        /** 마우스가 연결되어 터치를 막음 */
        MOUSE,
        /** 타이머 중 마우스가 끊김: 길게 눌러 풀 때까지 터치를 막음 */
        HOLD
    }

    private final TouchInteractionController.Callback blockedTouches =
            new TouchInteractionController.Callback() {
                @Override public void onMotionEvent(MotionEvent event) {
                    onBlockedTouch(event);
                }
                @Override public void onStateChanged(int state) {}
            };

    private InputManager inputManager;
    private Mode mode = Mode.FREE;
    private long holdUntil;
    private TextView countdown;
    private boolean guarding;
    private long lastExitAt;
    private long lastSettingsEventAt;
    private int exitStreak;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable holdTick = this::holdTick;
    private final Runnable updateLater = this::update;
    private final Runnable checkScreen = this::leaveIfTamperScreen;

    @Override
    protected void onServiceConnected() {
        mode = Mode.FREE;
        guarding = false;
        setCacheEnabled(false); // 항상 현재 화면을 읽는다.
        if (inputManager == null) {
            inputManager = getSystemService(InputManager.class);
            inputManager.registerInputDeviceListener(this, null);
            Prefs.get(this).registerOnSharedPreferenceChangeListener(this);
        }
        update();
    }

    @Override
    public void onDestroy() {
        endHold();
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
        if (guard) scheduleCheck(0);
    }

    private void updateBlocking() {
        boolean enabled = Prefs.isEnabled(this);
        boolean mouse = MouseDetector.findBluetoothMouse(this) != null;
        if (mouse && LockTimer.isLocked(this)) LockTimer.setHoldRequired(this, true);

        Mode next = !enabled ? Mode.FREE
                : mouse ? Mode.MOUSE
                : LockTimer.isHoldRequired(this) ? Mode.HOLD
                : Mode.FREE;
        if (next == mode) return;

        boolean block = next != Mode.FREE;
        if (block != (mode != Mode.FREE)) {
            AccessibilityServiceInfo info = getServiceInfo();
            if (info == null) return; // 서비스 연결이 이미 끊긴 상태

            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
                interceptTouchscreen(info, block);
            } else {
                interceptWithTouchController(info, block);
            }
        }
        mode = next;
        endHold();
        Log.i(TAG, "mode = " + mode);
        String message = mode == Mode.MOUSE ? "블루투스 마우스 연결됨: 터치 잠금"
                : mode == Mode.HOLD ? "마우스 연결 끊김: 화면을 "
                        + Prefs.holdLabel(Prefs.holdSeconds(this)) + "간 누르고 있으면 터치가 풀립니다"
                : "터치 잠금 해제";
        Toast.makeText(this, message, Toast.LENGTH_SHORT).show();
    }

    /** 가로챈 터치. 앱에는 전달하지 않고, HOLD 상태에서 길게 누르기만 확인한다. */
    private void onBlockedTouch(MotionEvent event) {
        switch (event.getActionMasked()) {
            case MotionEvent.ACTION_DOWN:
                if (mode == Mode.HOLD) {
                    holdUntil = SystemClock.uptimeMillis()
                            + Prefs.holdSeconds(this) * 1000L;
                    handler.removeCallbacks(holdTick);
                    holdTick();
                }
                break;
            case MotionEvent.ACTION_UP:
            case MotionEvent.ACTION_CANCEL:
                endHold();
                break;
        }
    }

    private void holdTick() {
        long left = holdUntil - SystemClock.uptimeMillis();
        if (left <= 0) {
            endHold();
            Log.i(TAG, "hold completed");
            LockTimer.setHoldRequired(this, false);
            update();
            return;
        }
        showCountdown((left + 999) / 1000);
        // 남은 시간이 정확히 초 단위로 떨어지는 때에 다시 부른다.
        handler.postDelayed(holdTick, (left - 1) % 1000 + 1);
    }

    private void endHold() {
        handler.removeCallbacks(holdTick);
        if (countdown != null) {
            getSystemService(WindowManager.class).removeView(countdown);
            countdown = null;
        }
    }

    private void showCountdown(long seconds) {
        if (countdown == null) {
            countdown = new TextView(this);
            countdown.setTextSize(20);
            countdown.setTextColor(Color.WHITE);
            countdown.setBackgroundColor(0xCC000000);
            countdown.setGravity(Gravity.CENTER);
            int pad = Math.round(24 * getResources().getDisplayMetrics().density);
            countdown.setPadding(pad, pad, pad, pad);
            WindowManager.LayoutParams params = new WindowManager.LayoutParams(
                    WindowManager.LayoutParams.WRAP_CONTENT,
                    WindowManager.LayoutParams.WRAP_CONTENT,
                    WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
                    WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                            | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE,
                    PixelFormat.TRANSLUCENT);
            params.gravity = Gravity.CENTER;
            getSystemService(WindowManager.class).addView(countdown, params);
        }
        countdown.setText("계속 누르고 있으세요\n" + seconds + "초 후 터치가 풀립니다");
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
            controller.registerCallback(getMainExecutor(), blockedTouches);
            info.flags |= AccessibilityServiceInfo.FLAG_REQUEST_TOUCH_EXPLORATION_MODE;
            setServiceInfo(info);
        } else {
            info.flags &= ~AccessibilityServiceInfo.FLAG_REQUEST_TOUCH_EXPLORATION_MODE;
            setServiceInfo(info);
            controller.unregisterCallback(blockedTouches);
        }
    }

    @Override public void onMotionEvent(MotionEvent event) {
        onBlockedTouch(event);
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
            lastSettingsEventAt = SystemClock.uptimeMillis();
            scheduleCheck(50);
        }
    }

    /** 이벤트가 몰려와도 화면 확인은 한 번만 예약한다. */
    private void scheduleCheck(long delayMs) {
        if (handler.hasCallbacks(checkScreen)) return;
        handler.postDelayed(checkScreen, delayMs);
    }

    /**
     * 설정이나 앱 삭제 화면에 이 앱의 이름이 보이면 뒤로 나간다.
     * 접근성 끄기, 강제 종료, 데이터 삭제, 기기 관리자 해제, 앱 삭제가 모두 해당한다.
     */
    private void leaveIfTamperScreen() {
        if (!LockTimer.isLocked(this)) return;
        long now = SystemClock.uptimeMillis();
        AccessibilityNodeInfo root = getRootInActiveWindow();
        if (root == null) {
            // 화면이 아직 준비되지 않았다.
            if (now - lastSettingsEventAt < 5000) scheduleCheck(RECHECK_MS);
            return;
        }
        if (!isSettingsPackage(root.getPackageName())) return;
        // 목록이 늦게 채워지면 이벤트만으로는 놓치므로 설정 화면에 있는 동안 계속 확인한다.
        scheduleCheck(RECHECK_MS);
        if (!containsText(root, getString(R.string.app_name))) return;

        exitStreak = now - lastExitAt < 2000 ? exitStreak + 1 : 1;
        lastExitAt = now;
        boolean stuck = exitStreak > 3;
        performGlobalAction(stuck ? GLOBAL_ACTION_HOME : GLOBAL_ACTION_BACK);
        Log.i(TAG, "left protected screen, home = " + stuck);
        if (exitStreak == 1) {
            Toast.makeText(this, "잠금 타이머가 끝날 때까지 열 수 없습니다",
                    Toast.LENGTH_SHORT).show();
        }
    }

    /**
     * 화면 요소를 직접 훑는다. findAccessibilityNodeInfosByText는
     * Compose로 만든 설정 화면(Android 14의 앱 정보 등)에서 아무것도 찾지 못한다.
     */
    private static boolean containsText(AccessibilityNodeInfo root, String text) {
        ArrayDeque<AccessibilityNodeInfo> queue = new ArrayDeque<>();
        queue.add(root);
        for (int visited = 0; !queue.isEmpty() && visited < 1000; visited++) {
            AccessibilityNodeInfo node = queue.poll();
            if (contains(node.getText(), text)
                    || contains(node.getContentDescription(), text)) {
                return true;
            }
            for (int i = 0; i < node.getChildCount(); i++) {
                AccessibilityNodeInfo child = node.getChild(i);
                if (child != null) queue.add(child);
            }
        }
        return false;
    }

    private static boolean contains(CharSequence value, String text) {
        return value != null && value.toString().contains(text);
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
