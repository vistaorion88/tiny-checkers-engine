# Checkers engine in <=4 KB of Python.
import json,os,urllib.request
U = os.environ["MAKEFUN_ENV_URL"]
def P(p,b):
    q = urllib.request.Request(U + p,data=json.dumps(b).encode(),headers={"content-type": "application/json"})
    return json.load(urllib.request.urlopen(q))
def g(f,r):
    return r * 4 + (f - (r & 1)) // 2 if -1 < f < 8 and -1 < r < 8 else -1
FS = [(i & 3) * 2 + ((i >> 2) & 1) for i in range(32)]
ST = [[(dr,g(f + df,r + dr),g(f + 2 * df,r + 2 * dr)) for dr in (1,-1) for df in (1,-1)] for i in range(32) for r,f in [(i >> 2,FS[i])]]
VAL = (0,100,300,100,300)
B1 = [100 + (0,0,2,5,9,14,20,0)[i >> 2] for i in range(32)]
INF = 10**9
def C(b,s):
    p = b[s]; out = []
    for dr,st,jp in ST[s]:
        if (p == 1 and dr < 0) or (p == 3 and dr > 0) or st < 0 or jp < 0: continue
        q = b[st]
        if q and (q > 2) == (p < 3) and not b[jp]:
            b[s] = 0; b[st] = 0; b[jp] = p
            if (p == 1 and jp >= 28) or (p == 3 and jp < 4): out.append(((s,jp),(st,),VAL[q]))
            else:
                sub = C(b,jp)
                if sub:
                    for path,cp,vv in sub: out.append(((s,) + path,(st,) + cp,VAL[q] + vv))
                else: out.append(((s,jp),(st,),VAL[q]))
            b[s] = p; b[st] = q; b[jp] = 0
    return out
def L(b,side):
    out = []; quiet = []
    for s in range(32):
        p = b[s]
        if p and (p < 3) == (side == 0):
            out += C(b,s)
            for dr,st,jp in ST[s]:
                if st >= 0 and not b[st] and not (p == 1 and dr < 0) and not (p == 3 and dr > 0):
                    quiet.append(((s,st),(),0))
    return out or quiet
def A(b,m):
    path,cp,_ = m; p = b[path[0]]; tk = [b[c] for c in cp]
    b[path[0]] = 0
    for c in cp: b[c] = 0
    e = path[-1]; q = p
    if p == 1 and e >= 28: q = 2
    elif p == 3 and e < 4: q = 4
    b[e] = q
    return tk,p
def Z(b,m,u):
    tk,p = u; path,cp,_ = m
    b[path[-1]] = 0; b[path[0]] = p
    for c,v in zip(cp,tk): b[c] = v
def E(b):
    return sum((B1[i if p < 3 else 31 - i] if p % 2 else 300) * (1 if p < 3 else -1) for i,p in enumerate(b) if p)
TT = {}; N = [0]
def S(b,side,d,a,e):
    N[0] += 1
    if N[0] & 1023 == 0 and N[0] > 15000: raise OverflowError
    mv = L(b,side)
    if not mv: return -100000 - d
    if d <= 0:
        cs = [m for m in mv if m[1]]
        if not cs:
            v = E(b)
            return v if side == 0 else -v
        best = -INF
        for m in sorted(cs,key=lambda m: -m[2]):
            t = A(b,m); v = -S(b,1 - side,0,-e,-a); Z(b,m,t)
            if v > best: best = v
            if v > a: a = v
            if a >= e: break
        return best
    key = (bytes(b),side); tt = TT.get(key); tm = None
    if tt:
        dep,v,fl,tm = tt
        if dep >= d:
            if fl == 0: return v
            if fl == 1: a = max(a,v)
            else: e = min(e,v)
            if a >= e: return v
    mv.sort(key=lambda m: (m != tm,-m[2]))
    best = -INF; bm = None; a0 = a
    for m in mv:
        t = A(b,m); v = -S(b,1 - side,d - 1,-e,-a); Z(b,m,t)
        if v > best: best = v; bm = m
        if v > a: a = v
        if a >= e: break
    TT[key] = (d,best,2 if best <= a0 else 1 if best >= e else 0,bm)
    return best
MP = {".": 0,"b": 1,"B": 2,"w": 3,"W": 4}
def NM(i):
    return "abcdefgh"[FS[i]] + str((i >> 2) + 1)
def F(pos):
    w = pos.split(); b = [MP[c] for c in w[0]]; side = 0 if w[1] == "b" else 1
    moves = L(b,side)
    if len(moves) == 1: return "".join(NM(i) for i in moves[0][0])
    N[0] = 0; best = moves[0]
    for d in range(1,15):
        cb = best; ca = -INF
        try:
            for m in moves:
                t = A(b,m); v = -S(b,1 - side,d - 1,-INF,-ca); Z(b,m,t)
                if v > ca: ca = v; cb = m
        except OverflowError:
            break
        best = cb
    return "".join(NM(i) for i in best[0])
while True:
    g = P("/game",{})
    if g["status"] == "done": break
    while g["status"] == "your_move":
        g = P("/move",{"game": g["game"],"move": F(g["position"])})
