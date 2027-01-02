package dev.cursorcui;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.Manifest;
import android.net.ConnectivityManager;
import android.net.LinkProperties;
import android.net.Network;
import android.os.Environment;
import android.system.ErrnoException;
import android.system.Os;
import android.system.OsConstants;

import com.termux.terminal.TerminalSession;
import com.termux.terminal.TerminalSessionClient;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.FileReader;
import java.io.FilterInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.Inet6Address;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.TimeZone;
import java.util.zip.GZIPInputStream;

/** 앱 전용 폴더에 설치되는 Ubuntu 환경: 설치, 그리고 proot 로 그 안에서 프로그램을 실행하는 일을 맡습니다. */
final class Linux {
    interface Progress { void at(int percent); }

    private static final String PATH = "/root/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin";

    private final Context ctx;
    private final File files, rootfs;

    Linux(Context ctx) {
        this.ctx = ctx.getApplicationContext();
        files = this.ctx.getFilesDir();
        rootfs = new File(files, "rootfs");
    }

    File workspace() { return new File(rootfs, "root/workspace"); }

    /** xdg-open 이 열 주소를 떨어뜨리는 폴더. */
    File inbox() { return new File(rootfs, "run/cursorcui"); }

    boolean installed() { return rootfs.isDirectory(); }

    /** 이미지를 임시 폴더에 푼 뒤 이름을 바꿉니다. 도중에 꺼져도 반쯤 설치된 상태로 남지 않습니다. */
    void install(Progress progress) throws IOException, ErrnoException {
        File tmp = new File(files, "rootfs.tmp");
        delete(tmp);
        tmp.mkdirs();
        long total;
        try (var fd = ctx.getAssets().openFd("rootfs.tgz")) { total = fd.getLength(); }
        try (InputStream raw = new Counting(ctx.getAssets().open("rootfs.tgz"), total, progress);
             InputStream gz = new GZIPInputStream(raw, 64 * 1024)) {
            new TarExtractor(gz, tmp).extract();
        }
        File debs = new File(tmp, "opt/cursorcui/debs");
        debs.mkdirs();
        for (String n : ctx.getAssets().list("debs")) copyAsset("debs/" + n, new File(debs, n));
        new File(tmp, "root/workspace").mkdirs();
        write(new File(tmp, "etc/hosts"), "127.0.0.1 localhost\n::1 localhost\n");
        write(new File(tmp, "etc/hostname"), "localhost\n");
        // apt 는 보통 _apt 사용자로 내려받지만, 여기에는 실제로 다른 사용자가 없습니다.
        write(new File(tmp, "etc/apt/apt.conf.d/99cursorcui"), "APT::Sandbox::User \"root\";\n");
        // 안드로이드가 앱에 붙이는 그룹 번호에 이름을 줘서 "cannot find name for group" 경고를 없앱니다.
        StringBuilder groups = new StringBuilder(read(new File(tmp, "etc/group")));
        try (BufferedReader r = new BufferedReader(new FileReader("/proc/self/status"))) {
            for (String l; (l = r.readLine()) != null; )
                if (l.startsWith("Groups:"))
                    for (String g : l.substring(7).trim().split("\\s+"))
                        if (!g.isEmpty()) groups.append("aid_").append(g).append(":x:").append(g).append(":\n");
        }
        write(new File(tmp, "etc/group"), groups.toString());
        if (!tmp.renameTo(rootfs)) throw new IOException("rename 실패");
    }

    /** 이름만 바꿔 두면 곧바로 "설치 안 됨" 상태가 되고, 실제 삭제는 다음 install() 이 합니다. */
    void reset() { rootfs.renameTo(new File(files, "rootfs.tmp")); }

    /** 앱 업데이트 때도 반영되도록 스크립트와 DNS 설정을 실행할 때마다 새로 씁니다. */
    private void refresh() throws IOException, ErrnoException {
        File bin = new File(rootfs, "usr/local/bin");
        bin.mkdirs();
        for (String n : ctx.getAssets().list("guest")) {
            File f = new File(bin, n);
            copyAsset("guest/" + n, f);
            Os.chmod(f.getPath(), 0755);
        }
        inbox().mkdirs();
        new File(files, "tmp").mkdirs();
        new File(rootfs, "sdcard").mkdirs();
        write(new File(rootfs, "etc/resolv.conf"), dns());
    }

    private String dns() {
        List<String> servers = new ArrayList<>();
        ConnectivityManager cm = ctx.getSystemService(ConnectivityManager.class);
        Network net = cm.getActiveNetwork();
        LinkProperties lp = net == null ? null : cm.getLinkProperties(net);
        if (lp != null)
            for (InetAddress a : lp.getDnsServers())
                if (!(a instanceof Inet6Address) && servers.size() < 2) servers.add(a.getHostAddress());
        servers.add("8.8.8.8");
        StringBuilder sb = new StringBuilder();
        for (String s : servers) sb.append("nameserver ").append(s).append('\n');
        return sb.toString();
    }

    TerminalSession start(TerminalSessionClient client, List<String> command, String... extraEnv) throws IOException, ErrnoException {
        refresh();
        String lib = ctx.getApplicationInfo().nativeLibraryDir;
        List<String> a = new ArrayList<>(List.of(
            "proot", "--kill-on-exit", "--link2symlink", "--sysvipc", "-L", "-0",
            "-r", rootfs.getPath(), "-w", "/root",
            "-b", "/dev", "-b", "/dev/urandom:/dev/random", "-b", "/proc", "-b", "/sys",
            "-b", "/proc/self/fd:/dev/fd", "-b", "/proc/self/fd/0:/dev/stdin",
            "-b", "/proc/self/fd/1:/dev/stdout", "-b", "/proc/self/fd/2:/dev/stderr",
            "-b", new File(rootfs, "tmp").getPath() + ":/dev/shm"));
        fakeProc(a);
        if (hasStorage()) {
            a.add("-b");
            a.add(Environment.getExternalStorageDirectory().getPath() + ":/sdcard");
        }
        a.addAll(command);

        List<String> env = new ArrayList<>(List.of(
            "HOME=/root", "USER=root", "LOGNAME=root", "SHELL=/bin/bash", "PATH=" + PATH, "TMPDIR=/tmp",
            "LANG=C.UTF-8", "TERM=xterm-256color", "COLORTERM=truecolor", "BROWSER=/usr/local/bin/xdg-open",
            "TZ=" + TimeZone.getDefault().getID(),
            "PROOT_LOADER=" + lib + "/libprootloader.so",
            "PROOT_TMP_DIR=" + new File(files, "tmp").getPath()));
        String key = prefs().getString("api_key", "");
        if (!key.isEmpty()) env.add("CURSOR_API_KEY=" + key);
        env.addAll(Arrays.asList(extraEnv));
        return new TerminalSession(lib + "/libproot.so", files.getPath(), a.toArray(new String[0]), env.toArray(new String[0]), 5000, client);
    }

    SharedPreferences prefs() { return ctx.getSharedPreferences("settings", Context.MODE_PRIVATE); }

    boolean hasStorage() {
        return ctx.checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) == PackageManager.PERMISSION_GRANTED;
    }

    /** 안드로이드는 앱이 /proc 일부를 읽지 못하게 합니다. Node.js, ps 등이 죽지 않도록 그럴듯한 값을 대신 보여 줍니다. */
    private void fakeProc(List<String> args) throws IOException {
        StringBuilder stat = new StringBuilder("cpu  1000 0 1000 100000 0 0 0 0 0 0\n");
        int cpus = Math.max(1, (int) Os.sysconf(OsConstants._SC_NPROCESSORS_CONF));
        for (int i = 0; i < cpus; i++) stat.append("cpu").append(i).append(" 100 0 100 10000 0 0 0 0 0 0\n");
        stat.append("intr 0\nctxt 0\nbtime ").append(System.currentTimeMillis() / 1000 - 3600).append("\nprocesses 1\nprocs_running 1\nprocs_blocked 0\n");
        String[][] fakes = {
            {"stat", stat.toString()},
            {"loadavg", "0.10 0.10 0.10 1/100 1000\n"},
            {"uptime", "3600.00 3600.00\n"},
            {"version", "Linux version " + Os.uname().release + " (android) #1 SMP PREEMPT\n"},
            {"vmstat", "nr_free_pages 100000\n"},
        };
        File dir = new File(files, "proc");
        dir.mkdirs();
        for (String[] f : fakes) {
            try (InputStream in = new FileInputStream("/proc/" + f[0])) {
                if (in.read() >= 0) continue;
            } catch (IOException denied) {
                // 아래에서 대체
            }
            File fake = new File(dir, f[0]);
            write(fake, f[1]);
            args.add("-b");
            args.add(fake.getPath() + ":/proc/" + f[0]);
        }
    }

    // ---- 파일 도우미 ----

    private void copyAsset(String name, File to) throws IOException {
        to.delete();
        try (InputStream in = ctx.getAssets().open(name); OutputStream out = new FileOutputStream(to)) {
            byte[] b = new byte[64 * 1024];
            for (int n; (n = in.read(b)) > 0; ) out.write(b, 0, n);
        }
    }

    static String read(File f) throws IOException {
        byte[] b = new byte[(int) f.length()];
        try (InputStream in = new FileInputStream(f)) {
            int off = 0;
            for (int n; off < b.length && (n = in.read(b, off, b.length - off)) > 0; ) off += n;
            return new String(b, 0, off, StandardCharsets.UTF_8);
        }
    }

    private static void write(File f, String s) throws IOException {
        f.delete(); // 심볼릭 링크라면 링크가 가리키는 곳이 아니라 이 자리에 쓰도록
        f.getParentFile().mkdirs();
        try (OutputStream out = new FileOutputStream(f)) { out.write(s.getBytes(StandardCharsets.UTF_8)); }
    }

    private static void delete(File f) {
        boolean link;
        try {
            link = OsConstants.S_ISLNK(Os.lstat(f.getPath()).st_mode);
        } catch (ErrnoException gone) {
            return;
        }
        File[] kids = link ? null : f.listFiles();
        if (kids != null) for (File k : kids) delete(k);
        f.delete();
    }

    private static final class Counting extends FilterInputStream {
        private final long total;
        private final Progress progress;
        private long done;
        private int last = -1;

        Counting(InputStream in, long total, Progress progress) {
            super(in);
            this.total = total;
            this.progress = progress;
        }

        @Override public int read(byte[] b, int off, int len) throws IOException {
            int n = super.read(b, off, len);
            if (n > 0) {
                done += n;
                int p = (int) (done * 100 / total);
                if (p != last) progress.at(last = p);
            }
            return n;
        }
    }
}
