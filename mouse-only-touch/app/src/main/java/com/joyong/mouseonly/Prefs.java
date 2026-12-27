package com.joyong.mouseonly;

import android.content.Context;
import android.content.SharedPreferences;

final class Prefs {
    static final String ENABLED = "enabled";
    /** 타이머 중 마우스가 끊겼을 때 터치를 풀기 위해 누르는 시간(초)의 선택지. */
    static final int[] HOLD_CHOICES = {10, 30, 60};
    private static final String HOLD_SECONDS = "hold_seconds";

    private Prefs() {}

    static SharedPreferences get(Context context) {
        return context.getSharedPreferences("settings", Context.MODE_PRIVATE);
    }

    static boolean isEnabled(Context context) {
        return get(context).getBoolean(ENABLED, true);
    }

    static int holdSeconds(Context context) {
        return get(context).getInt(HOLD_SECONDS, HOLD_CHOICES[0]);
    }

    static void setHoldSeconds(Context context, int seconds) {
        get(context).edit().putInt(HOLD_SECONDS, seconds).apply();
    }

    static String holdLabel(int seconds) {
        return seconds % 60 == 0 ? seconds / 60 + "분" : seconds + "초";
    }
}
