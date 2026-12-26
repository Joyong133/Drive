"""shot.py <장면> <시트이름> <열> x,y,눈높이,yaw,pitch[,fov] ... : 지면 높이를 더해서 촬영 후 시트로 합침"""
import sys, subprocess, os
sys.path.insert(0, '/home/user/Drive/pnu-vr/blender'); import terrain, numpy as np
S = '/tmp/claude-0/s/083576543665/scratchpad/shots'; os.makedirs(S, exist_ok=True)
sc, nm, col = sys.argv[1:4]; A = []
for a in sys.argv[4:]:
    v = [float(q) for q in a.split(',')]; v[2] += float(np.ravel(terrain.height(np.array([v[0]]), np.array([v[1]])))[0]); A.append(','.join(f'{q:.3f}' for q in v))
o = subprocess.run(['/home/user/Drive/pnu-vr/godot/tools/shot.sh', sc, f'{S}/{nm}', *A], capture_output=True, text=True).stdout; print('\n'.join(l for l in o.splitlines() if 'V-Sync' not in l)[-3000:])
fs = [f'{S}/{nm}/{i:02d}.png' for i in range(len(A))]; subprocess.run(['/home/user/work/venv/bin/python', '/home/user/work/sheet2.py', f'{S}/{nm}.jpg', col, *fs])
