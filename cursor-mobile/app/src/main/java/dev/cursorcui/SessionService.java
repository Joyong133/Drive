package dev.cursorcui;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.os.IBinder;
import android.os.PowerManager;
import android.os.SystemClock;

import com.termux.terminal.TerminalSession;

import java.util.ArrayList;
import java.util.List;

/** 탭(세션) 목록을 들고 있으면서, 화면을 꺼도 에이전트가 계속 일하도록 앱을 살려 둡니다. */
public final class SessionService extends Service {
    private static final String CHANNEL = "running";

    /** 메인 스레드에서만 씁니다. */
    static final List<TerminalSession> sessions = new ArrayList<>();

    private static PowerManager.WakeLock wakeLock;
    private static long lastAwake;

    static void sync(Context ctx) {
        Intent i = new Intent(ctx, SessionService.class);
        if (sessions.isEmpty()) ctx.stopService(i);
        else ctx.startForegroundService(i);
    }

    /** 터미널에 출력이 있을 때 호출됩니다. 출력이 멎고 3분이 지나면 잠금이 저절로 풀려 배터리를 아낍니다. */
    static void keepAwake(Context ctx) {
        long now = SystemClock.elapsedRealtime();
        if (wakeLock != null && now - lastAwake < 20_000) return;
        lastAwake = now;
        if (wakeLock == null) {
            wakeLock = ctx.getApplicationContext().getSystemService(PowerManager.class)
                .newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "cursorcui:agent");
            wakeLock.setReferenceCounted(false);
        }
        wakeLock.acquire(3 * 60_000);
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        NotificationManager nm = getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel(CHANNEL, "실행 중", NotificationManager.IMPORTANCE_LOW));
        PendingIntent open = PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
        startForeground(1, new Notification.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_note)
            .setContentTitle("Cursor CUI 실행 중")
            .setContentText("탭 " + sessions.size() + "개")
            .setContentIntent(open)
            .setOngoing(true)
            .build());
        if (sessions.isEmpty()) stopSelf();
        return START_NOT_STICKY;
    }

    @Override public void onDestroy() {
        if (wakeLock != null) wakeLock.release();
    }

    @Override public IBinder onBind(Intent intent) { return null; }
}
