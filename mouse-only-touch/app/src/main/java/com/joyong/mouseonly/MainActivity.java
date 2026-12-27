package com.joyong.mouseonly;

import android.accessibilityservice.AccessibilityServiceInfo;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.admin.DevicePolicyManager;
import android.content.Intent;
import android.hardware.input.InputManager;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.view.Gravity;
import android.view.InputDevice;
import android.view.View;
import android.view.accessibility.AccessibilityManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.NumberPicker;
import android.widget.RadioButton;
import android.widget.RadioGroup;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;

import java.util.Locale;

public class MainActivity extends Activity implements InputManager.InputDeviceListener {
    private static final int REQUEST_ADMIN = 1;
    private static final String PENDING = "pending_minutes";

    private TextView status;
    private Switch enabled;
    private View timerSetup;
    private TextView timerStatus;
    private NumberPicker hours;
    private NumberPicker minutes;
    private int pendingMinutes;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable tick = this::refresh;
    private View setup;
    private InputManager inputManager;
    private AccessibilityManager accessibility;
    private final AccessibilityManager.AccessibilityServicesStateChangeListener serviceListener =
            manager -> refresh();

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (state != null) pendingMinutes = state.getInt(PENDING);
        inputManager = getSystemService(InputManager.class);
        accessibility = getSystemService(AccessibilityManager.class);

        int pad = dp(24);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(pad, pad, pad, pad);

        status = text("", 20);
        root.addView(status);

        enabled = new Switch(this);
        enabled.setText("마우스 연결 시 터치 막기");
        enabled.setTextSize(18);
        enabled.setPadding(0, pad, 0, pad);
        enabled.setChecked(Prefs.isEnabled(this));
        enabled.setOnCheckedChangeListener((v, on) -> {
            Prefs.get(this).edit().putBoolean(Prefs.ENABLED, on).apply();
            refresh();
        });
        root.addView(enabled);
        root.addView(createTimer());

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
        handler.removeCallbacks(tick);
        accessibility.removeAccessibilityServicesStateChangeListener(serviceListener);
        super.onPause();
    }

    private View createTimer() {
        LinearLayout timer = new LinearLayout(this);
        timer.setOrientation(LinearLayout.VERTICAL);
        timer.setPadding(0, 0, 0, dp(24));
        timer.addView(text("잠금 타이머", 18));
        timerStatus = text("", 16);
        timer.addView(timerStatus);

        LinearLayout pickers = new LinearLayout(this);
        pickers.setGravity(Gravity.CENTER_VERTICAL);
        hours = picker(23, 0);
        minutes = picker(59, 30);
        pickers.addView(hours);
        pickers.addView(text(" 시간   ", 16));
        pickers.addView(minutes);
        pickers.addView(text(" 분", 16));

        Button start = new Button(this);
        start.setText("타이머 시작");
        start.setOnClickListener(v -> confirmTimer());

        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.addView(pickers);
        box.addView(createHoldChoice());
        box.addView(start);
        timerSetup = box;
        timer.addView(box);
        return timer;
    }

    /** 타이머가 도는 동안에는 줄일 수 없도록 타이머 설정과 함께 숨겨진다. */
    private View createHoldChoice() {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(0, dp(16), 0, dp(16));
        box.addView(text("마우스가 끊겼을 때 터치를 풀려면 누르는 시간", 16));

        RadioGroup group = new RadioGroup(this);
        group.setOrientation(RadioGroup.HORIZONTAL);
        for (int seconds : Prefs.HOLD_CHOICES) {
            RadioButton choice = new RadioButton(this);
            choice.setId(seconds); // 초를 그대로 id로 쓴다.
            choice.setText(Prefs.holdLabel(seconds));
            choice.setTextSize(16);
            choice.setPadding(0, 0, dp(24), 0);
            group.addView(choice);
        }
        group.check(Prefs.holdSeconds(this));
        group.setOnCheckedChangeListener((g, seconds) -> Prefs.setHoldSeconds(this, seconds));
        box.addView(group);
        return box;
    }

    private void confirmTimer() {
        // 직접 입력 중이던 숫자를 반영한다.
        hours.clearFocus();
        minutes.clearFocus();
        int total = hours.getValue() * 60 + minutes.getValue();
        if (total == 0) {
            Toast.makeText(this, "시간을 정해 주세요", Toast.LENGTH_SHORT).show();
            return;
        }
        new AlertDialog.Builder(this)
                .setTitle(hours.getValue() + "시간 " + minutes.getValue() + "분 동안 잠글까요?")
                .setMessage("끝날 때까지 기능을 끄거나 앱을 삭제할 수 없고, 타이머도 취소할 수 없습니다.\n\n"
                        + "마우스 연결이 끊길 때마다 화면을 "
                        + Prefs.holdLabel(Prefs.holdSeconds(this))
                        + "간 누르고 있어야 터치가 풀립니다.")
                .setNegativeButton("취소", null)
                .setPositiveButton("시작", (d, w) -> requestTimer(total))
                .show();
    }

    private void requestTimer(int total) {
        if (LockTimer.isAdminActive(this)) {
            startTimer(total);
            return;
        }
        pendingMinutes = total;
        startActivityForResult(new Intent(DevicePolicyManager.ACTION_ADD_DEVICE_ADMIN)
                .putExtra(DevicePolicyManager.EXTRA_DEVICE_ADMIN, LockTimer.admin(this))
                .putExtra(DevicePolicyManager.EXTRA_ADD_EXPLANATION,
                        getString(R.string.admin_description)), REQUEST_ADMIN);
    }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request != REQUEST_ADMIN || pendingMinutes == 0) return;
        if (LockTimer.isAdminActive(this)) {
            startTimer(pendingMinutes);
        } else {
            Toast.makeText(this, "기기 관리자를 허용해야 타이머를 쓸 수 있습니다",
                    Toast.LENGTH_LONG).show();
        }
        pendingMinutes = 0;
    }

    @Override
    protected void onSaveInstanceState(Bundle state) {
        super.onSaveInstanceState(state);
        state.putInt(PENDING, pendingMinutes);
    }

    private void startTimer(int total) {
        LockTimer.start(this, total * 60_000L);
        refresh();
    }

    private void refreshTimer(boolean serviceOn) {
        handler.removeCallbacks(tick);
        LockTimer.releaseIfExpired(this);
        long remaining = LockTimer.remaining(this);
        boolean locked = remaining > 0;
        // 타이머를 시작하면 기능도 함께 켜지므로 스위치 표시를 맞춘다.
        enabled.setChecked(Prefs.isEnabled(this));
        enabled.setEnabled(!locked);
        timerSetup.setVisibility(serviceOn && !locked ? View.VISIBLE : View.GONE);
        if (locked) {
            long s = (remaining + 999) / 1000;
            timerStatus.setText(String.format(Locale.ROOT,
                    "🔒 %02d:%02d:%02d 남음\n기능 끄기와 앱 삭제가 막혀 있습니다",
                    s / 3600, s / 60 % 60, s % 60));
            handler.postDelayed(tick, 1000);
        } else {
            timerStatus.setText(serviceOn
                    ? "정한 시간 동안 기능 끄기와 앱 삭제를 막습니다"
                    : "접근성 권한을 켜면 쓸 수 있습니다");
        }
    }

    private NumberPicker picker(int max, int value) {
        NumberPicker picker = new NumberPicker(this);
        picker.setMaxValue(max);
        picker.setValue(value);
        return picker;
    }

    private void refresh() {
        boolean serviceOn = isServiceOn();
        refreshTimer(serviceOn);
        InputDevice mouse = MouseDetector.findBluetoothMouse(this);
        setup.setVisibility(serviceOn ? View.GONE : View.VISIBLE);

        String mouseLine = mouse == null
                ? "블루투스 마우스: 연결 안 됨" : "블루투스 마우스: " + mouse.getName();
        String result;
        if (!serviceOn) {
            result = "⚠ 접근성 권한이 필요합니다";
        } else if (!Prefs.isEnabled(this)) {
            result = "기능 꺼짐 (터치 가능)";
        } else if (mouse == null && LockTimer.isHoldRequired(this)) {
            result = "터치 잠금 중 ("
                    + Prefs.holdLabel(Prefs.holdSeconds(this)) + "간 누르면 해제)";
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
