"""동네 간판 그림판 2장(외벽 텍스처 배열 뒤에 붙음): 가로 간판 6:1 서른 개, 세로 간판 1:3 열여섯 개. 상호는 전부 지어낸 일반 이름."""
from decal import *
import mats
H_ = [('새벽벌국밥', '돼지국밥 · 순대국밥', 'r'), ('장전약국', 'PHARMACY', 'g'), ('금정분식', '떡볶이 튀김 순대', 'y'), ('온천천커피', 'COFFEE ROASTERS', 'k'), ('대학로 복사 · 제본', '논문 출력 스캔', 'b'), ('24시 스터디카페', 'STUDY & COFFEE', 'n'), ('효원노래연습장', 'KARAOKE', 'p'), ('부산밀면', '밀면 · 만두', 'w'),
      ('숯불갈비', '1인분 가능', 'k'), ('골목서점', '새 책 헌 책', 'd'), ('밝은안경원', 'OPTICAL', 'b'), ('청춘포차', '안주 맛집', 'o'), ('바삭치킨 · 호프', 'CHICKEN & BEER', 'r'), ('하루미용실', 'HAIR SHOP', 'w'), ('스마트폰 수리', '액정 · 배터리 당일', 'g'), ('엄마손밥상', '백반 · 찌개', 'd'),
      ('큐당구클럽', '국제식 · 중대', 'n'), ('코인세탁소', 'COIN LAUNDRY', 'b'), ('편의점 24시', 'ATM · 택배', 'g'), ('중화요리 만리향', '짜장 짬뽕 탕수육', 'r'), ('화덕피자', 'WOOD-FIRED PIZZA', 'd'), ('아침빵집', 'BAKERY', 'c'), ('장전부동산', '원룸 · 투룸 · 전세', 'y'), ('한걸음 어학원', '토익 · 회화', 'b'),
      ('피트니스 PT', '2F · 3F', 'k'), ('얼얼마라탕', '麻辣湯', 'r'), ('문구 · 사무용품', 'STATIONERY', 'y'), ('꽃집 하루', 'FLOWER', 'c'), ('튼튼치과의원', 'DENTAL CLINIC', 'w'), ('즉석사진관', '증명 · 여권', 'p')]
V_ = [('국밥', 'r'), ('커피', 'k'), ('약국', 'g'), ('노래방', 'p'), ('당구장', 'n'), ('치킨', 'o'), ('미용실', 'w'), ('독서실', 'b'), ('피자', 'd'), ('분식', 'y'), ('안경', 'b'), ('학원', 'w'), ('PC방', 'k'), ('호프', 'o'), ('치과', 'w'), ('세탁', 'b')]
C_ = dict(r=((.55, .015, .02), (.95, .93, .88), (.95, .80, .10)), g=((.01, .26, .09), (.95, .95, .92), (.85, .92, .55)), y=((.88, .60, .02), (.04, .02, .01), (.50, .03, .02)), k=((.012, .012, .014), (.93, .92, .88), (.80, .55, .18)), b=((.01, .07, .38), (.95, .95, .95), (.55, .80, .95)), n=((.02, .03, .07), (.95, .95, .95), (.95, .65, .10)),
          p=((.24, .02, .22), (.96, .94, .96), (.95, .75, .20)), w=((.88, .88, .86), (.02, .06, .28), (.55, .02, .04)), d=((.13, .065, .028), (.93, .86, .70), (.88, .60, .25)), o=((.80, .20, .01), (.97, .95, .90), (.10, .02, .01)), c=((.84, .77, .62), (.20, .08, .04), (.45, .18, .10)))
def horiz(dr, x, y, w, h, i):
    s, sub, k = H_[i]; bg, fg, ac = C_[k]; dr.rectangle((x, y, x + w - 1, y + h - 1), fill=L(*bg)); m = i % 3
    if m == 0: dr.rectangle((x, y + h - 9, x + w - 1, y + h - 4), fill=L(*ac)); f = fit(s, w * .56, h * .62); tx(dr, (x + 22, y + h * .46), s, f, L(*fg), 'lm'); tx(dr, (x + w - 18, y + h * .50), sub, fit(sub, w * .34, h * .28, False), L(*ac), 'rm')
    elif m == 1: f = fit(s, w * .70, h * .56); tx(dr, (x + w / 2 + 26, y + h * .40), s, f, L(*fg)); tx(dr, (x + w / 2 + 26, y + h * .80), sub, fit(sub, w * .5, h * .22, False), L(*ac)); l = f.getlength(s) / 2; dr.ellipse((x + w / 2 - l - 34, y + h * .18, x + w / 2 - l - 34 + h * .5, y + h * .68), fill=L(*ac))
    else: f = fit(s, w * .80, h * .70); tx(dr, (x + w / 2, y + h * .50), s, f, L(*fg)); dr.rectangle((x + 5, y + 5, x + w - 6, y + h - 6), outline=L(*ac), width=3)
def vert(dr, x, y, w, h, i):
    s, k = V_[i]; bg, fg, ac = C_[k]; dr.rectangle((x, y, x + w - 1, y + h - 1), fill=L(*bg)); q = ['PC', '방'] if s == 'PC방' else list(s); n = len(q); st = min(w * .92, (h - 60) / n)
    for j, c in enumerate(q): tx(dr, (x + w / 2, y + h * .46 + (j - (n - 1) / 2) * st), c, F(st * (.86 if len(c) < 2 else .62)), L(*fg))
    dr.rectangle((x, y + h - 34, x + w - 1, y + h - 28), fill=L(*ac)); tx(dr, (x + w / 2, y + h - 14), ('1F', '2F', '3F', '지하')[i % 4], F(20), L(*ac)); dr.rectangle((x + 3, y + 3, x + w - 4, y + h - 4), outline=L(*ac), width=2)
def rect(kind, i):
    """(층 이름, u0, v0(위), u1, v1(아래))"""
    if kind == 'h': return ('sign0', i % 2 * .5, i // 2 / 12, i % 2 * .5 + .5, (i // 2 + 1) / 12) if i < 24 else ('sign1', (i - 24) % 2 * .5, .75 + (i - 24) // 2 / 12, (i - 24) % 2 * .5 + .5, .75 + ((i - 24) // 2 + 1) / 12)
    return ('sign1', i % 8 / 8, i // 8 * .375, i % 8 / 8 + .125, i // 8 * .375 + .375)
if __name__ == '__main__':
    A = [new((90, 90, 90)) for _ in range(2)]
    for kind, n, fn in (('h', 30, horiz), ('v', 16, vert)):
        for i in range(n): q, u0, v0, u1, v1 = rect(kind, i); fn(A[int(q[4])][1], round(u0 * N), round(v0 * N), round((u1 - u0) * N), round((v1 - v0) * N), i)
    for j, (im, _) in enumerate(A): k = mats.IDX['facade'][f'sign{j}']; im.save(f'{TEX}/facade_{k:02d}_a.png'); Image.new('RGB', (N, N), (128, 128, 96)).save(f'{TEX}/facade_{k:02d}_n.png'); print('간판', k)
