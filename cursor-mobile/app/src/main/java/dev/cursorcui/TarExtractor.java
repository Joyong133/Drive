package dev.cursorcui;

import android.system.ErrnoException;
import android.system.Os;

import java.io.EOFException;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;

/** 리눅스 이미지(tar)를 앱 전용 폴더에 풉니다. 심볼릭 링크와 실행 권한을 보존하고, 장치 파일은 건너뜁니다. */
final class TarExtractor {
    private final InputStream in;
    private final File root;
    private final byte[] buf = new byte[64 * 1024];

    TarExtractor(InputStream in, File root) {
        this.in = in;
        this.root = root;
    }

    void extract() throws IOException, ErrnoException {
        byte[] h = new byte[512];
        String longName = null, longLink = null;
        while (readFully(h)) {
            if (h[0] == 0) break; // 끝을 알리는 빈 블록
            long size = octal(h, 124, 12);
            char type = (char) h[156];
            if (type == 'L') { longName = text(size); continue; }
            if (type == 'K') { longLink = text(size); continue; }
            if (type == 'x') {
                for (String rec : text(size).split("\n")) {
                    String kv = rec.substring(rec.indexOf(' ') + 1);
                    if (kv.startsWith("path=")) longName = kv.substring(5);
                    else if (kv.startsWith("linkpath=")) longLink = kv.substring(9);
                }
                continue;
            }
            String name = longName != null ? longName : name(h);
            String link = longLink != null ? longLink : str(h, 157, 100);
            longName = longLink = null;
            int mode = (int) octal(h, 100, 8) & 0777;
            File f = resolve(name);
            switch (type) {
                case '5' -> {
                    f.mkdirs();
                    Os.chmod(f.getPath(), mode | 0700);
                }
                case '2' -> {
                    parent(f);
                    f.delete();
                    Os.symlink(link, f.getPath());
                }
                case '1' -> {
                    parent(f);
                    File src = resolve(link);
                    try (InputStream i = new FileInputStream(src)) { copy(i, f, Long.MAX_VALUE); }
                    Os.chmod(f.getPath(), mode | 0600);
                }
                case '0', '\0' -> {
                    parent(f);
                    copy(in, f, size);
                    skip(pad(size));
                    Os.chmod(f.getPath(), mode | 0600);
                }
                default -> skip(size + pad(size));
            }
        }
    }

    private File resolve(String name) throws IOException {
        for (String part : name.split("/")) if (part.equals("..")) throw new IOException("잘못된 경로: " + name);
        return new File(root, name);
    }

    private static void parent(File f) {
        File p = f.getParentFile();
        if (p != null) p.mkdirs();
    }

    private void copy(InputStream from, File to, long size) throws IOException {
        try (OutputStream out = new FileOutputStream(to)) {
            while (size > 0) {
                int n = from.read(buf, 0, (int) Math.min(buf.length, size));
                if (n < 0) {
                    if (size > Long.MAX_VALUE / 2) return; // 하드 링크 원본을 끝까지 읽음
                    throw new EOFException();
                }
                out.write(buf, 0, n);
                size -= n;
            }
        }
    }

    private String text(long size) throws IOException {
        byte[] b = new byte[(int) size];
        if (!readFully(b)) throw new EOFException();
        skip(pad(size));
        int end = b.length;
        while (end > 0 && b[end - 1] == 0) end--;
        return new String(b, 0, end, StandardCharsets.UTF_8);
    }

    private static long pad(long size) { return (512 - size % 512) % 512; }

    private void skip(long n) throws IOException {
        while (n > 0) {
            int k = in.read(buf, 0, (int) Math.min(buf.length, n));
            if (k < 0) throw new EOFException();
            n -= k;
        }
    }

    private boolean readFully(byte[] b) throws IOException {
        int off = 0;
        while (off < b.length) {
            int n = in.read(b, off, b.length - off);
            if (n < 0) {
                if (off == 0) return false;
                throw new EOFException();
            }
            off += n;
        }
        return true;
    }

    private static String name(byte[] h) {
        String prefix = str(h, 257, 5).equals("ustar") && h[262] == 0 ? str(h, 345, 155) : "";
        String n = str(h, 0, 100);
        return prefix.isEmpty() ? n : prefix + "/" + n;
    }

    private static String str(byte[] h, int off, int len) {
        int end = off;
        while (end < off + len && h[end] != 0) end++;
        return new String(h, off, end - off, StandardCharsets.UTF_8);
    }

    private static long octal(byte[] h, int off, int len) {
        long v = 0;
        for (int i = off; i < off + len; i++) if (h[i] >= '0' && h[i] <= '7') v = v * 8 + (h[i] - '0');
        return v;
    }
}
