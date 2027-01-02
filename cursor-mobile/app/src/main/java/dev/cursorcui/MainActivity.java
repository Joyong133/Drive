package dev.cursorcui;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.content.res.ColorStateList;
import android.net.Uri;
import android.os.Bundle;
import android.os.FileObserver;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.util.Log;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.HorizontalScrollView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.PopupMenu;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import com.termux.terminal.TerminalColors;
import com.termux.terminal.TerminalEmulator;
import com.termux.terminal.TerminalSession;
import com.termux.terminal.TerminalSessionClient;
import com.termux.view.TerminalView;
import com.termux.view.TerminalViewClient;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Properties;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class MainActivity extends Activity implements TerminalSessionClient, TerminalViewClient {
    private static final String TAG = "CursorCUI";
    private static final Pattern URL = Pattern.compile("https?://[^\\s\"'<>│]+");
    private static final List<TerminalSession> sessions = SessionService.sessions;

    // 설치는 앱 전체에서 하나만 돌아야 합니다. 화면이 다시 만들어져도 새 화면이 이어서 진행 상황을 보여 줍니다.
    // (모두 메인 스레드에서만 씁니다)
    private static MainActivity current;
    private static boolean installing;
    private static int installPercent;

    private final Handler ui = new Handler(Looper.getMainLooper());
    private Linux linux;
    private FileObserver urlObserver;
    private TerminalView terminal;
    private LinearLayout tabs, main, setup;
    private TextView ctrlKey, setupText;
    private ProgressBar setupBar;
    private EditText input;
    private boolean ctrl;
    private int textSize;

    // ---- 화면 만들기 ----

    @SuppressLint("ClickableViewAccessibility")
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        current = this;
        linux = new Linux(this);
        textSize = linux.prefs().getInt("text_size", dp(12));

        Properties colors = new Properties();
        colors.setProperty("background", "#141414");
        colors.setProperty("foreground", "#e8e8e8");
        colors.setProperty("cursor", "#7c95ff");
        TerminalColors.COLOR_SCHEME.updateWith(colors);

        terminal = new TerminalView(this, null);
        terminal.setTerminalViewClient(this);
        terminal.setTextSize(textSize);
        terminal.setTypeface(Typeface.MONOSPACE);
        terminal.setBackgroundColor(getColor(R.color.bg));
        terminal.setFocusable(true);
        terminal.setFocusableInTouchMode(true);
        terminal.setPadding(dp(4), dp(4), dp(4), 0);

        main = column();
        main.addView(topBar());
        main.addView(terminal, new LinearLayout.LayoutParams(-1, 0, 1));
        main.addView(keyBar());
        main.addView(inputBar());

        setup = column();
        setup.setGravity(Gravity.CENTER);
        setup.setPadding(dp(32), 0, dp(32), 0);
        setup.setBackgroundColor(getColor(R.color.bg));
        setup.setClickable(true);
        setupText = label("", 16, R.color.text);
        setupText.setGravity(Gravity.CENTER);
        setupBar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        setup.addView(setupText);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = dp(20);
        setup.addView(setupBar, lp);
        setup.setVisibility(View.GONE);

        FrameLayout root = new FrameLayout(this);
        root.addView(main);
        root.addView(setup);
        setContentView(root);

        for (TerminalSession s : sessions) s.updateTerminalSessionClient(this);
        if (installing || !linux.installed()) install();
        else if (sessions.isEmpty()) ready();
        else {
            show(sessions.get(sessions.size() - 1));
            watchUrls();
        }
    }

    @Override protected void onDestroy() {
        if (urlObserver != null) urlObserver.stopWatching();
        if (current == this) current = null;
        super.onDestroy();
    }

    private View topBar() {
        LinearLayout bar = new LinearLayout(this);
        bar.setBackgroundColor(getColor(R.color.bar));
        bar.setGravity(Gravity.CENTER_VERTICAL);
        tabs = new LinearLayout(this);
        tabs.setPadding(dp(6), 0, 0, 0);
        HorizontalScrollView scroll = new HorizontalScrollView(this);
        scroll.setHorizontalScrollBarEnabled(false);
        scroll.addView(tabs);
        bar.addView(scroll, new LinearLayout.LayoutParams(0, dp(48), 1));
        TextView add = icon("＋", "새 Cursor 탭");
        add.setOnClickListener(v -> chooseProject());
        TextView more = icon("⋮", "메뉴");
        more.setOnClickListener(this::menu);
        bar.addView(add);
        bar.addView(more);
        return bar;
    }

    private View keyBar() {
        LinearLayout row = new LinearLayout(this);
        row.setPadding(dp(4), dp(4), dp(4), dp(4));
        key(row, "Esc", () -> send("\033"));
        key(row, "⇧Tab", () -> send("\033[Z"));
        key(row, "Tab", () -> send("\t"));
        ctrlKey = key(row, "Ctrl", () -> setCtrl(!ctrl));
        key(row, "^C", () -> send("\003"));
        repeat(key(row, "↑", () -> press(KeyEvent.KEYCODE_DPAD_UP)), KeyEvent.KEYCODE_DPAD_UP);
        repeat(key(row, "↓", () -> press(KeyEvent.KEYCODE_DPAD_DOWN)), KeyEvent.KEYCODE_DPAD_DOWN);
        repeat(key(row, "←", () -> press(KeyEvent.KEYCODE_DPAD_LEFT)), KeyEvent.KEYCODE_DPAD_LEFT);
        repeat(key(row, "→", () -> press(KeyEvent.KEYCODE_DPAD_RIGHT)), KeyEvent.KEYCODE_DPAD_RIGHT);
        repeat(key(row, "⌫", () -> press(KeyEvent.KEYCODE_DEL)), KeyEvent.KEYCODE_DEL);
        key(row, "Enter", () -> send("\r"));
        key(row, "/", () -> send("/"));
        key(row, "@", () -> send("@"));
        HorizontalScrollView scroll = new HorizontalScrollView(this);
        scroll.setHorizontalScrollBarEnabled(false);
        scroll.setBackgroundColor(getColor(R.color.bar));
        scroll.addView(row);
        return scroll;
    }

    private View inputBar() {
        LinearLayout row = new LinearLayout(this);
        row.setBackgroundColor(getColor(R.color.bar));
        row.setGravity(Gravity.BOTTOM);
        row.setPadding(dp(8), dp(2), dp(8), dp(8));
        input = new EditText(this);
        input.setHint("메시지 입력");
        input.setHintTextColor(getColor(R.color.dim));
        input.setTextColor(getColor(R.color.text));
        input.setTextSize(16);
        input.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        input.setImeOptions(EditorInfo.IME_FLAG_NO_EXTRACT_UI | EditorInfo.IME_FLAG_NO_FULLSCREEN);
        input.setMaxLines(6);
        input.setMinHeight(dp(44));
        input.setPadding(dp(14), dp(10), dp(14), dp(10));
        input.setBackground(round(R.color.key, 22));
        row.addView(input, new LinearLayout.LayoutParams(0, -2, 1));
        ImageView go = new ImageView(this);
        go.setImageResource(R.drawable.ic_send);
        go.setScaleType(ImageView.ScaleType.CENTER);
        go.setContentDescription("보내기");
        go.setBackground(ripple(R.color.key_on, 22));
        go.setOnClickListener(v -> submit());
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(dp(52), dp(44));
        lp.leftMargin = dp(8);
        row.addView(go, lp);
        return row;
    }

    private TextView key(LinearLayout row, String text, Runnable action) {
        TextView k = label(text, 14, R.color.text);
        k.setGravity(Gravity.CENTER);
        k.setMinWidth(dp(44));
        k.setPadding(dp(10), 0, dp(10), 0);
        k.setBackground(ripple(R.color.key, 8));
        k.setOnClickListener(v -> action.run());
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, dp(40));
        lp.setMargins(dp(2), 0, dp(2), 0);
        row.addView(k, lp);
        return k;
    }

    /** 길게 누르고 있으면 반복 입력. */
    @SuppressLint("ClickableViewAccessibility")
    private void repeat(TextView k, int code) {
        Runnable again = new Runnable() {
            @Override public void run() {
                press(code);
                ui.postDelayed(this, 60);
            }
        };
        k.setOnLongClickListener(v -> { ui.post(again); return true; });
        k.setOnTouchListener((v, e) -> {
            int a = e.getActionMasked();
            if (a == MotionEvent.ACTION_UP || a == MotionEvent.ACTION_CANCEL) ui.removeCallbacks(again);
            return false;
        });
    }

    // ---- 설치 ----

    private void install() {
        setup.setVisibility(View.VISIBLE);
        setup.setOnClickListener(null);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        setupText.setText("처음 한 번만 준비할게요\n\n리눅스 환경을 푸는 중…");
        setupBar.setVisibility(View.VISIBLE);
        setupBar.setProgress(installPercent);
        if (installing) return;
        installing = true;
        installPercent = 0;
        new Thread(() -> {
            Exception error = null;
            try {
                linux.install(p -> ui.post(() -> {
                    installPercent = p;
                    if (current != null) current.setupBar.setProgress(p);
                }));
            } catch (Exception e) {
                Log.e(TAG, "install", e);
                error = e;
            }
            Exception result = error;
            ui.post(() -> {
                installing = false;
                if (current == null) return; // 다음에 화면이 열릴 때 이어집니다
                if (result == null) current.ready();
                else current.installFailed(result);
            });
        }, "install").start();
    }

    private void ready() {
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        setup.setVisibility(View.GONE);
        openCursor("/root/workspace", null);
        watchUrls();
    }

    private void installFailed(Exception e) {
        setupBar.setVisibility(View.GONE);
        setupText.setText("준비하지 못했어요. 저장 공간(2GB 이상)을 확인한 뒤\n화면을 눌러 다시 시도해 주세요.\n\n" + e.getMessage());
        setup.setOnClickListener(v -> install());
    }

    // ---- 탭 ----

    private void openCursor(String dir, String cloneUrl) {
        String name = cloneUrl != null ? "복제" : dir.equals("/root/workspace") ? "Cursor" : new File(dir).getName();
        open(name, List.of("/usr/local/bin/cursor-start"),
            "CURSORCUI_DIR=" + dir, "CURSORCUI_CLONE=" + (cloneUrl == null ? "" : cloneUrl));
    }

    private void open(String name, List<String> command, String... env) {
        try {
            TerminalSession s = linux.start(this, command, env);
            s.mSessionName = name;
            sessions.add(s);
            SessionService.sync(this);
            show(s);
        } catch (Exception e) {
            Log.e(TAG, "open", e);
            toast("탭을 열지 못했어요: " + e.getMessage());
        }
    }

    private void show(TerminalSession s) {
        terminal.attachSession(s);
        terminal.onScreenUpdated();
        drawTabs();
    }

    private void drawTabs() {
        tabs.removeAllViews();
        for (TerminalSession s : sessions) {
            boolean on = s == terminal.getCurrentSession();
            TextView t = label(s.mSessionName, 14, on ? R.color.text : R.color.dim);
            t.setGravity(Gravity.CENTER);
            t.setPadding(dp(14), 0, dp(14), 0);
            t.setBackground(ripple(on ? R.color.key : R.color.bar, 8));
            t.setOnClickListener(v -> show(s));
            t.setOnLongClickListener(v -> { confirmClose(s); return true; });
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, dp(36));
            lp.setMargins(dp(2), dp(6), dp(2), dp(6));
            tabs.addView(t, lp);
        }
    }

    private void confirmClose(TerminalSession s) {
        if (!s.isRunning()) { close(s); return; }
        new AlertDialog.Builder(this)
            .setMessage("'" + s.mSessionName + "' 탭을 닫을까요? 실행 중인 작업이 중단됩니다.")
            .setPositiveButton("닫기", (d, w) -> close(s))
            .setNegativeButton("취소", null).show();
    }

    private void close(TerminalSession s) {
        int i = sessions.indexOf(s);
        if (i < 0) return;
        sessions.remove(i);
        s.finishIfRunning();
        SessionService.sync(this);
        if (sessions.isEmpty()) finishAndRemoveTask();
        else show(sessions.get(Math.min(i, sessions.size() - 1)));
    }

    // ---- 메뉴 ----

    private void menu(View anchor) {
        PopupMenu m = new PopupMenu(this, anchor);
        String[] items = {"새 Cursor 탭…", "새 셸 탭", "이 탭 닫기", "붙여넣기", "Cursor API 키…", "폰 저장소 연결", "Cursor CLI 업데이트", "전부 지우고 다시 설치…"};
        for (int i = 0; i < items.length; i++) m.getMenu().add(0, i, i, items[i]);
        m.setOnMenuItemClickListener(item -> {
            switch (item.getItemId()) {
                case 0 -> chooseProject();
                case 1 -> open("셸", List.of("/bin/bash", "-l"));
                case 2 -> { if (terminal.getCurrentSession() != null) confirmClose(terminal.getCurrentSession()); }
                case 3 -> onPasteTextFromClipboard(terminal.getCurrentSession());
                case 4 -> askApiKey();
                case 5 -> connectStorage();
                case 6 -> open("업데이트", List.of("/bin/bash", "-lc", "agent update; echo; read -rp '[Enter] 닫기 '"));
                case 7 -> confirmReset();
            }
            return true;
        });
        m.show();
    }

    private void chooseProject() {
        List<String> names = new ArrayList<>(List.of("작업 폴더 (workspace)", "＋ Git 저장소 복제", "＋ 새 폴더"));
        File[] dirs = linux.workspace().listFiles(f -> f.isDirectory() && !f.getName().startsWith("."));
        if (dirs != null) {
            Arrays.sort(dirs);
            for (File f : dirs) names.add(f.getName());
        }
        new AlertDialog.Builder(this).setTitle("어디에서 시작할까요?")
            .setItems(names.toArray(new String[0]), (d, i) -> {
                if (i == 0) openCursor("/root/workspace", null);
                else if (i == 1) ask("Git 저장소 주소", "https://github.com/…", "", InputType.TYPE_TEXT_VARIATION_URI, url -> {
                    if (!url.isEmpty()) openCursor("/root/workspace", url);
                });
                else if (i == 2) ask("새 폴더 이름", "my-app", "", 0, n -> {
                    if (!n.isEmpty() && !n.contains("/") && !n.startsWith(".")) openCursor("/root/workspace/" + n, null);
                });
                else openCursor("/root/workspace/" + names.get(i), null);
            }).show();
    }

    private void askApiKey() {
        ask("Cursor API 키", "비워 두면 로그인 방식을 씁니다", linux.prefs().getString("api_key", ""),
            InputType.TYPE_TEXT_VARIATION_PASSWORD, k -> {
                linux.prefs().edit().putString("api_key", k).apply();
                toast("새로 여는 탭부터 적용돼요");
            });
    }

    private void connectStorage() {
        if (linux.hasStorage()) toast("연결돼 있어요. 새 탭에서 /sdcard 로 접근하세요");
        else requestPermissions(new String[]{Manifest.permission.READ_EXTERNAL_STORAGE, Manifest.permission.WRITE_EXTERNAL_STORAGE}, 1);
    }

    @Override public void onRequestPermissionsResult(int code, String[] perms, int[] results) {
        if (code == 1) toast(linux.hasStorage() ? "연결했어요. 새 탭에서 /sdcard 로 접근하세요" : "권한이 없어 연결하지 못했어요");
    }

    private void confirmReset() {
        new AlertDialog.Builder(this).setTitle("전부 지울까요?")
            .setMessage("리눅스 환경, Cursor 로그인 정보, workspace 안의 모든 프로젝트 파일이 삭제됩니다. 되돌릴 수 없어요.")
            .setPositiveButton("지우고 다시 설치", (d, w) -> {
                for (TerminalSession s : new ArrayList<>(sessions)) s.finishIfRunning();
                sessions.clear();
                SessionService.sync(this);
                drawTabs();
                if (urlObserver != null) urlObserver.stopWatching();
                linux.reset();
                install();
            })
            .setNegativeButton("취소", null).show();
    }

    private interface Answer { void got(String text); }

    private void ask(String title, String hint, String value, int variation, Answer answer) {
        EditText e = new EditText(this);
        e.setHint(hint);
        e.setText(value);
        e.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS | variation);
        FrameLayout box = new FrameLayout(this);
        box.setPadding(dp(20), dp(8), dp(20), 0);
        box.addView(e);
        AlertDialog d = new AlertDialog.Builder(this).setTitle(title).setView(box)
            .setPositiveButton("확인", (x, w) -> answer.got(e.getText().toString().trim()))
            .setNegativeButton("취소", null).create();
        d.getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE);
        d.show();
        e.requestFocus();
    }

    // ---- 입력 ----

    private void submit() {
        TerminalSession s = terminal.getCurrentSession();
        if (s == null) return;
        if (!s.isRunning()) { close(s); return; }
        String text = input.getText().toString();
        input.setText("");
        if (text.isEmpty()) { send("\r"); return; }
        if (text.indexOf('\n') >= 0) s.getEmulator().paste(text);
        else send(text);
        // 글자와 Enter 가 한 덩어리로 들어가면 CLI 가 붙여넣기로 여겨 줄바꿈으로 처리합니다. 잠깐 떼어 보냅니다.
        ui.postDelayed(() -> { if (s.isRunning()) s.write("\r"); }, 120);
    }

    private void send(String text) {
        TerminalSession s = terminal.getCurrentSession();
        if (s == null) return;
        if (!s.isRunning()) { if (text.equals("\r")) close(s); return; }
        terminal.setTopRow(0);
        s.write(text);
    }

    private void press(int keyCode) {
        TerminalSession s = terminal.getCurrentSession();
        if (s == null || !s.isRunning()) return;
        terminal.handleKeyCode(keyCode, 0);
    }

    private void setCtrl(boolean on) {
        ctrl = on;
        ctrlKey.setBackground(ripple(on ? R.color.key_on : R.color.key, 8));
        if (on) focusTerminal();
    }

    private void focusTerminal() {
        terminal.requestFocus();
        getSystemService(InputMethodManager.class).showSoftInput(terminal, 0);
    }

    // ---- 링크 ----

    private void watchUrls() {
        if (urlObserver != null) urlObserver.stopWatching();
        linux.inbox().mkdirs();
        urlObserver = new FileObserver(linux.inbox().getPath(), FileObserver.MOVED_TO) {
            @Override public void onEvent(int event, String path) {
                if (!"open-url".equals(path)) return;
                try {
                    String url = Linux.read(new File(linux.inbox(), path)).trim();
                    ui.post(() -> browse(url));
                } catch (Exception e) {
                    Log.w(TAG, "open-url", e);
                }
            }
        };
        urlObserver.startWatching();
    }

    private void browse(String url) {
        if (!url.startsWith("https://") && !url.startsWith("http://")) return;
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
        } catch (ActivityNotFoundException e) {
            copy(url);
            toast("브라우저가 없어 주소를 복사했어요");
        }
    }

    private void copy(String text) {
        getSystemService(ClipboardManager.class).setPrimaryClip(ClipData.newPlainText("terminal", text));
    }

    // ---- TerminalSessionClient ----

    @Override public void onTextChanged(TerminalSession s) {
        SessionService.keepAwake(this);
        if (s == terminal.getCurrentSession()) terminal.onScreenUpdated();
    }
    @Override public void onTitleChanged(TerminalSession s) { }
    @Override public void onSessionFinished(TerminalSession s) { if (s.getExitStatus() == 0) close(s); }
    @Override public void onCopyTextToClipboard(TerminalSession s, String text) { copy(text); }
    @Override public void onPasteTextFromClipboard(TerminalSession s) {
        ClipData c = getSystemService(ClipboardManager.class).getPrimaryClip();
        if (s == null || c == null || c.getItemCount() == 0) return;
        CharSequence t = c.getItemAt(0).coerceToText(this);
        if (s.isRunning() && t.length() > 0) s.getEmulator().paste(t.toString());
    }
    @Override public void onBell(TerminalSession s) { }
    @Override public void onColorsChanged(TerminalSession s) { terminal.invalidate(); }
    @Override public void onTerminalCursorStateChange(boolean state) { }
    @Override public void setTerminalShellPid(TerminalSession s, int pid) { }
    @Override public Integer getTerminalCursorStyle() { return TerminalEmulator.DEFAULT_TERMINAL_CURSOR_STYLE; }
    @Override public boolean hasLogLevelDebug() { return false; }
    @Override public boolean hasLogLevelVerbose() { return false; }

    // ---- TerminalViewClient ----

    @Override public float onScale(float scale) {
        if (scale > 0.9f && scale < 1.1f) return scale;
        textSize = Math.max(dp(6), Math.min(dp(30), textSize + (scale > 1 ? 1 : -1) * Math.max(1, dp(1) / 2)));
        linux.prefs().edit().putInt("text_size", textSize).apply();
        terminal.setTextSize(textSize);
        return 1;
    }

    @Override public void onSingleTapUp(MotionEvent e) {
        if (terminal.mEmulator != null) {
            int[] at = terminal.getColumnAndRow(e, true);
            Matcher m = URL.matcher(terminal.mEmulator.getScreen().getWordAtLocation(at[0], at[1]));
            if (m.find()) { browse(m.group()); return; }
        }
        focusTerminal();
    }

    @Override public boolean shouldBackButtonBeMappedToEscape() { return false; }
    @Override public boolean shouldEnforceCharBasedInput() { return true; }
    @Override public boolean shouldUseCtrlSpaceWorkaround() { return false; }
    @Override public boolean isTerminalViewSelected() { return terminal.hasFocus(); }
    @Override public void copyModeChanged(boolean copyMode) { }
    @Override public boolean onKeyDown(int code, KeyEvent e, TerminalSession s) {
        if (code == KeyEvent.KEYCODE_ENTER && s != null && !s.isRunning()) { close(s); return true; }
        return false;
    }
    @Override public boolean onKeyUp(int code, KeyEvent e) { return false; }
    @Override public boolean onLongPress(MotionEvent e) { return false; }
    @Override public boolean readControlKey() { return ctrl; }
    @Override public boolean readAltKey() { return false; }
    @Override public boolean readShiftKey() { return false; }
    @Override public boolean readFnKey() { return false; }
    @Override public boolean onCodePoint(int codePoint, boolean ctrlDown, TerminalSession s) {
        if (ctrl) ui.post(() -> setCtrl(false)); // Ctrl 은 한 글자에만 적용
        return false;
    }
    @Override public void onEmulatorSet() { }

    // ---- 로그 (두 인터페이스 공용) ----

    @Override public void logError(String t, String m) { Log.e(t, m); }
    @Override public void logWarn(String t, String m) { Log.w(t, m); }
    @Override public void logInfo(String t, String m) { }
    @Override public void logDebug(String t, String m) { }
    @Override public void logVerbose(String t, String m) { }
    @Override public void logStackTraceWithMessage(String t, String m, Exception e) { Log.e(t, m, e); }
    @Override public void logStackTrace(String t, Exception e) { Log.e(t, "", e); }

    // ---- 모양 도우미 ----

    private int dp(float v) { return Math.round(v * getResources().getDisplayMetrics().density); }

    private LinearLayout column() {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setLayoutParams(new ViewGroup.LayoutParams(-1, -1));
        return l;
    }

    private TextView label(String text, int sp, int color) {
        TextView t = new TextView(this);
        t.setText(text);
        t.setTextSize(sp);
        t.setTextColor(getColor(color));
        return t;
    }

    private TextView icon(String text, String description) {
        TextView t = label(text, 22, R.color.text);
        t.setContentDescription(description);
        t.setGravity(Gravity.CENTER);
        t.setLayoutParams(new LinearLayout.LayoutParams(dp(48), dp(48)));
        t.setBackground(ripple(R.color.bar, 24));
        return t;
    }

    private GradientDrawable round(int color, int radius) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(getColor(color));
        g.setCornerRadius(dp(radius));
        return g;
    }

    private RippleDrawable ripple(int color, int radius) {
        return new RippleDrawable(ColorStateList.valueOf(0x40FFFFFF), round(color, radius), null);
    }

    private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_LONG).show(); }
}
