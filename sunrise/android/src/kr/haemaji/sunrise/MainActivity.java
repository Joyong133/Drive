package kr.haemaji.sunrise;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

/** 앱 안의 페이지를 기기 안에서만 열리는 주소(localhost)로 띄우고 Quest 브라우저로 넘긴다. */
public class MainActivity extends Activity {
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        startForegroundService(new Intent(this, ServerService.class));
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setGravity(Gravity.CENTER);
        l.setPadding(60, 60, 60, 60);
        l.setBackgroundColor(Color.rgb(24, 16, 32));
        TextView t = new TextView(this);
        t.setText("새해 해맞이\n\nQuest 브라우저에서 해맞이 화면이 열립니다.\n열린 화면에서 [VR로 해맞이 보기]를 누르세요.");
        t.setTextSize(24);
        t.setTextColor(Color.rgb(255, 238, 215));
        t.setGravity(Gravity.CENTER);
        Button go = new Button(this);
        go.setText("해맞이 열기");
        go.setTextSize(22);
        go.setOnClickListener(v -> open());
        l.addView(t);
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-2, -2);
        p.topMargin = 50;
        l.addView(go, p);
        setContentView(l);
        if (b == null) t.postDelayed(this::open, 900);
    }

    private void open() {
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse("http://localhost:" + ServerService.PORT + "/sunrise/index.html"));
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        i.setPackage("com.oculus.browser");
        try { startActivity(i); } catch (ActivityNotFoundException e) { i.setPackage(null); try { startActivity(i); } catch (ActivityNotFoundException ignored) { } }
    }
}
