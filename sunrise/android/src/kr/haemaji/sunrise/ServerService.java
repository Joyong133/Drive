package kr.haemaji.sunrise;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.os.IBinder;
import java.io.BufferedReader;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** 앱에 담긴 파일만 127.0.0.1 에서 읽기 전용으로 내어 주는 아주 작은 웹 서버. */
public class ServerService extends Service {
    static final int PORT = 8327;
    private ServerSocket socket;
    private final ExecutorService pool = Executors.newFixedThreadPool(6);

    @Override public void onCreate() {
        super.onCreate();
        NotificationManager nm = getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel("s", "해맞이", NotificationManager.IMPORTANCE_LOW));
        startForeground(1, new Notification.Builder(this, "s").setContentTitle("새해 해맞이").setSmallIcon(R.drawable.icon).build());
        new Thread(this::serve).start();
    }

    private void serve() {
        try {
            socket = new ServerSocket(PORT, 32, InetAddress.getByName("127.0.0.1"));
            while (!socket.isClosed()) { Socket c = socket.accept(); pool.execute(() -> handle(c)); }
        } catch (IOException ignored) { }
    }

    private void handle(Socket c) {
        try (Socket s = c) {
            s.setSoTimeout(5000);
            BufferedReader r = new BufferedReader(new InputStreamReader(s.getInputStream(), StandardCharsets.US_ASCII));
            String line = r.readLine();
            if (line == null) return;
            for (String h = r.readLine(); h != null && !h.isEmpty(); h = r.readLine()) { }
            String[] q = line.split(" ");
            String path = q.length > 1 ? q[1].split("\\?")[0] : "/";
            if (path.equals("/")) path = "/sunrise/index.html";
            OutputStream o = s.getOutputStream();
            byte[] d;
            try (InputStream in = getAssets().open("web" + path)) {
                ByteArrayOutputStream b = new ByteArrayOutputStream(1 << 16);
                byte[] buf = new byte[1 << 16];
                for (int n; (n = in.read(buf)) > 0; ) b.write(buf, 0, n);
                d = b.toByteArray();
            } catch (IOException e) {
                o.write("HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n".getBytes(StandardCharsets.US_ASCII));
                return;
            }
            o.write(("HTTP/1.1 200 OK\r\nContent-Type: " + mime(path) + "\r\nContent-Length: " + d.length + "\r\nCache-Control: no-cache\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));
            o.write(d);
            o.flush();
        } catch (IOException ignored) { }
    }

    private static String mime(String p) {
        if (p.endsWith(".html")) return "text/html; charset=utf-8";
        if (p.endsWith(".js")) return "text/javascript; charset=utf-8";
        if (p.endsWith(".webp")) return "image/webp";
        if (p.endsWith(".woff2")) return "font/woff2";
        if (p.endsWith(".glb")) return "model/gltf-binary";
        return "application/octet-stream";
    }

    @Override public int onStartCommand(Intent i, int f, int id) { return START_STICKY; }
    @Override public void onDestroy() { try { if (socket != null) socket.close(); } catch (IOException ignored) { } pool.shutdownNow(); super.onDestroy(); }
    @Override public IBinder onBind(Intent i) { return null; }
}
