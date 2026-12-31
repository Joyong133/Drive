import sys, importlib, time
OUT = '../game/assets/monsters'
def run(mods, names, fast):
    for m in mods:
        try: M = importlib.import_module(m)
        except ModuleNotFoundError as e:
            if m in str(e): continue
            raise
        for n, fn in M.ALL.items():
            if names and n not in names: continue
            c = fn(); s = c.pop('s')
            if fast: c['size'] = 512; c['nsize'] = None; c['vox'] *= 1.5
            s.build(OUT, **c); s.save(OUT)
if __name__ == '__main__':
    a = sys.argv[1:]; fast = '-f' in a; run(['mon_a', 'mon_b', 'mon_c', 'mon_d', 'mon_boss1', 'mon_boss2'], [x for x in a if x != '-f'], fast)
