"""GDScript binds a trailing elif/else to the innermost one-line `if`. Flag every place where that could bite."""
import re, glob
for p in sorted(glob.glob('scripts/*.gd')+glob.glob('dev/*.gd')):
    L = open(p).read().split('\n')
    for i, l in enumerate(L):
        m = re.match(r'(\t*)(elif|else)\b', l)
        if not m: continue
        k = i-1
        while k >= 0 and (not L[k].strip() or len(L[k])-len(L[k].lstrip('\t')) > len(m[1])): k -= 1
        head = L[k].strip()
        if k == i-1 and len(re.findall(r'(?:^|[:;] )(?:el)?if ', head)) > 1: print(f'{p}:{i+1}: {l.strip()[:60]}   <- {head[:90]}')
