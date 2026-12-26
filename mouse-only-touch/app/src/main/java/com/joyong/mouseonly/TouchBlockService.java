package com.joyong.mouseonly;

import android.accessibilityservice.AccessibilityService;
import android.accessibilityservice.AccessibilityServiceInfo;
import android.accessibilityservice.TouchInteractionController;
import android.annotation.SuppressLint;
import android.content.SharedPreferences;
import android.hardware.input.InputManager;
import android.os.Build;
import android.util.Log;
import android.view.Display;
import android.view.InputDevice;
import android.view.MotionEvent;
import android.view.accessibility.AccessibilityEvent;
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

    @Override
    protected void onServiceConnected() {
        blocking = false;
        if (inputManager == null) {
            inputManager = getSystemService(InputManager.class);
            inputManager.registerInputDeviceListener(this, null);
            Prefs.get(this).registerOnSharedPreferenceChangeListener(this);
        }
        update();
    }

    @Override
    public void onDestroy() {
        if (inputManager != null) {
            inputManager.unregisterInputDeviceListener(this);
            Prefs.get(this).unregisterOnSharedPreferenceChangeListener(this);
            inputManager = null;
        }
        super.onDestroy();
    }

    private void update() {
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

    @Override public void onAccessibilityEvent(AccessibilityEvent event) {}
    @Override public void onInterrupt() {}
}
