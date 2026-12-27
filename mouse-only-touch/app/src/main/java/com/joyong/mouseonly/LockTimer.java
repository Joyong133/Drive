package com.joyong.mouseonly;

import android.app.admin.DevicePolicyManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.SystemClock;
import android.provider.Settings;

/** 정해진 시간 동안 기능 끄기와 앱 삭제를 막는 타이머. */
final class LockTimer {
    private static final String DURATION = "lock_duration";
    private static final String END_WALL = "lock_end_wall";
    private static final String END_ELAPSED = "lock_end_elapsed";
    private static final String BOOT = "lock_boot";
    private static final String HOLD_REQUIRED = "lock_hold_required";

    private LockTimer() {}

    static void start(Context context, long durationMs) {
        Prefs.get(context).edit()
                .putBoolean(Prefs.ENABLED, true)
                .putLong(DURATION, durationMs)
                .putLong(END_WALL, System.currentTimeMillis() + durationMs)
                .putLong(END_ELAPSED, SystemClock.elapsedRealtime() + durationMs)
                .putInt(BOOT, bootCount(context))
                .remove(HOLD_REQUIRED)
                .commit();
    }

    /** 남은 시간(ms). 잠겨 있지 않으면 0. */
    static long remaining(Context context) {
        SharedPreferences prefs = Prefs.get(context);
        long duration = prefs.getLong(DURATION, 0);
        if (duration == 0) return 0;
        // 같은 부팅 안에서는 시계를 바꿔도 영향이 없는 경과 시간을 쓴다.
        // 재부팅하면 경과 시간이 초기화되므로 시계를 쓰되, 원래 길이를 넘지 않게 한다.
        long left = prefs.getInt(BOOT, -1) == bootCount(context)
                ? prefs.getLong(END_ELAPSED, 0) - SystemClock.elapsedRealtime()
                : prefs.getLong(END_WALL, 0) - System.currentTimeMillis();
        return Math.max(0, Math.min(left, duration));
    }

    static boolean isLocked(Context context) {
        return remaining(context) > 0;
    }

    /**
     * 타이머 중 마우스 연결이 끊기면 화면을 길게 눌러 풀어야 하는지 여부.
     * 마우스가 연결될 때마다 다시 켜지므로 끊길 때마다 새로 풀어야 한다.
     */
    static boolean isHoldRequired(Context context) {
        return isLocked(context) && Prefs.get(context).getBoolean(HOLD_REQUIRED, false);
    }

    static void setHoldRequired(Context context, boolean required) {
        if (Prefs.get(context).getBoolean(HOLD_REQUIRED, false) == required) return;
        Prefs.get(context).edit().putBoolean(HOLD_REQUIRED, required).apply();
    }

    /** 타이머가 끝났으면 기기 관리자를 스스로 해제해 앱을 다시 삭제할 수 있게 한다. */
    static void releaseIfExpired(Context context) {
        SharedPreferences prefs = Prefs.get(context);
        if (!prefs.contains(DURATION) || isLocked(context)) return;
        prefs.edit().remove(DURATION).remove(END_WALL).remove(END_ELAPSED).remove(BOOT)
                .remove(HOLD_REQUIRED).apply();
        DevicePolicyManager dpm = context.getSystemService(DevicePolicyManager.class);
        ComponentName admin = admin(context);
        if (dpm.isAdminActive(admin)) dpm.removeActiveAdmin(admin);
    }

    static boolean isAdminActive(Context context) {
        return context.getSystemService(DevicePolicyManager.class).isAdminActive(admin(context));
    }

    static ComponentName admin(Context context) {
        return new ComponentName(context, AdminReceiver.class);
    }

    private static int bootCount(Context context) {
        return Settings.Global.getInt(
                context.getContentResolver(), Settings.Global.BOOT_COUNT, 0);
    }
}
