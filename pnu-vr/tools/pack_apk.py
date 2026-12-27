"""서명 전 APK 다시 묶기: pack_apk.py <입력.apk> <출력.apk>
라이브러리와 코드는 zopfli 로 더 작게, 이미 눌려 있는 자료(.res)는 그대로 담는다(헤드셋에서 두 번 풀지 않아 빨리 읽힌다).
깃허브가 받는 파일 크기(100 MiB)를 넘지 않게 하는 단계. 뒤이어 zipalign, apksigner 를 돌린다(build_apk.sh)."""
import sys, struct, zipfile, zlib, concurrent.futures as cf
def squeeze(raw, it):
    from zopfli import zlib as zz; return zz.compress(raw, numiterations=it)[2:-4]                          # zlib 머리와 꼬리를 떼면 zip 이 쓰는 deflate
def one(a):
    name, raw, typ, old = a
    if typ == 0 or old > .97 * len(raw): return name, 0, raw                          # 원래 안 눌린 것, 눌러도 안 줄어드는 것
    q = squeeze(raw, 3 if len(raw) > 4e6 else 10 if len(raw) > 2e5 else 15); assert zlib.decompress(q, -15) == raw, name
    return name, 8, q
def main(src, dst):
    z = zipfile.ZipFile(src); I = [i for i in z.infolist() if not (i.filename.startswith('META-INF/') and i.filename.rsplit('.', 1)[-1] in ('SF', 'RSA', 'DSA', 'EC', 'MF'))]
    J = [(i.filename, z.read(i), i.compress_type, i.compress_size) for i in I]; crc = {n: (zlib.crc32(r), len(r)) for n, r, *_ in J}; R = {}
    with cf.ProcessPoolExecutor(4) as ex:
        for n, t, q in ex.map(one, sorted(J, key=lambda j: -len(j[1])), chunksize=1): R[n] = (t, q)
    with open(dst, 'wb') as f:
        cd = []
        for n, *_ in J:
            t, q = R[n]; c, m = crc[n]; b = n.encode(); o = f.tell(); ver = (20, 0x0800, t, 0, 0x21, c, len(q), m); f.write(struct.pack('<IHHHHHIIIHH', 0x04034b50, *ver, len(b), 0)); f.write(b); f.write(q); cd.append(struct.pack('<IHHHHHHIIIHHHHHII', 0x02014b50, 20, *ver, len(b), 0, 0, 0, 0, 0, o) + b)
        s = f.tell(); f.write(b''.join(cd)); e = f.tell(); f.write(struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, len(cd), len(cd), e - s, s, 0))
    y = zipfile.ZipFile(dst); assert y.testzip() is None and [i.filename for i in y.infolist()] == [j[0] for j in J]; print('묶음', len(J), '개,', round(sum(len(q) for t, q in R.values()) / 1e6, 2), 'MB, 그대로 담은 것', sum(t == 0 for t, q in R.values()))
if __name__ == '__main__': main(*sys.argv[1:3])
