package com.joyong.mouseonly;

import android.accessibilityservice.AccessibilityServiceInfo;
import android.app.Activity;
import android.content.Intent;
import android.hardware.input.InputManager;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.view.InputDevice;
import android.view.View;
import android.view.accessibility.AccessibilityManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;

public class MainActivity extends Activity implements InputManager.InputDeviceListener {
    private TextView status;
    private View setup;
    private InputManager inputManager;
    private AccessibilityManager accessibility;
    private final AccessibilityManager.AccessibilityServicesStateChangeListener serviceListener =
            manager -> refresh();

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        inputManager = getSystemService(InputManager.class);
        accessibility = getSystemService(AccessibilityManager.class);

        int pad = dp(24);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(pad, pad, pad, pad);

        status = text("", 20);
        root.addView(status);

        Switch enabled = new Switch(this);
        enabled.setText("마우스 연결 시 터치 막기");
        enabled.setTextSize(18);
        enabled.setPadding(0, pad, 0, pad);
        enabled.setChecked(Prefs.isEnabled(this));
        enabled.setOnCheckedChangeListener((v, on) -> {
            Prefs.get(this).edit().putBoolean(Prefs.ENABLED, on).apply();
            refresh();
        });
        root.addView(enabled);

        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.addView(text("처음 한 번만 설정하면 됩니다.\n\n"
                + "1. 아래 버튼을 눌러 접근성 설정에서 '마우스 전용 터치'를 켜세요. "
                + "('설치된 앱' 메뉴 안에 있을 수 있어요)\n\n"
                + "2. '제한된 설정'이라며 켜지지 않으면, '앱 정보 열기'에서 오른쪽 위 ⋮ 메뉴의 "
                + "'제한된 설정 허용'을 누른 뒤 다시 켜세요.", 16));
        box.addView(button("접근성 설정 열기",
                new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)));
        box.addView(button("앱 정보 열기",
                new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                        Uri.fromParts("package", getPackageName(), null))));
        setup = box;
        root.addView(box);

        ScrollView scroll = new ScrollView(this);
        scroll.addView(root);
        setContentView(scroll);
    }

    @Override
    protected void onResume() {
        super.onResume();
        inputManager.registerInputDeviceListener(this, null);
        accessibility.addAccessibilityServicesStateChangeListener(serviceListener);
        refresh();
    }

    @Override
    protected void onPause() {
        inputManager.unregisterInputDeviceListener(this);
        accessibility.removeAccessibilityServicesStateChangeListener(serviceListener);
        super.onPause();
    }

    private void refresh() {
        boolean serviceOn = isServiceOn();
        InputDevice mouse = MouseDetector.findBluetoothMouse(this);
        setup.setVisibility(serviceOn ? View.GONE : View.VISIBLE);

        String mouseLine = mouse == null
                ? "블루투스 마우스: 연결 안 됨" : "블루투스 마우스: " + mouse.getName();
        String result;
        if (!serviceOn) {
            result = "⚠ 접근성 권한이 필요합니다";
        } else if (!Prefs.isEnabled(this)) {
            result = "기능 꺼짐 (터치 가능)";
        } else if (mouse == null) {
            result = "마우스 대기 중 (터치 가능)";
        } else {
            result = "터치 잠금 중 (마우스만 가능)";
        }
        status.setText(result + "\n" + mouseLine);
    }

    private boolean isServiceOn() {
        for (AccessibilityServiceInfo info : accessibility.getEnabledAccessibilityServiceList(
                AccessibilityServiceInfo.FEEDBACK_ALL_MASK)) {
            if (info.getResolveInfo().serviceInfo.packageName.equals(getPackageName())) {
                return true;
            }
        }
        return false;
    }

    private TextView text(String value, int sp) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(sp);
        return view;
    }

    private Button button(String label, Intent intent) {
        Button button = new Button(this);
        button.setText(label);
        button.setOnClickListener(v -> startActivity(intent));
        return button;
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    @Override public void onInputDeviceAdded(int id) { refresh(); }
    @Override public void onInputDeviceRemoved(int id) { refresh(); }
    @Override public void onInputDeviceChanged(int id) { refresh(); }
}
