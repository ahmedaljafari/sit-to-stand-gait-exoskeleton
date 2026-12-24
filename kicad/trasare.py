"""Trasator de fire pentru schema: Dijkstra/A* pe grila de 1,27 mm. Firele altor retele pot fi doar traversate perpendicular."""
import heapq,itertools
G=1.27; D4=((1,0),(-1,0),(0,1),(0,-1))
def g(p):
    a,b=p[0]/G,p[1]/G; assert abs(a-round(a))<.02 and abs(b-round(b))<.02,('in afara grilei',p); return round(a),round(b)
def celule(a,b):
    a,b=g(a),g(b); dx=(b[0]>a[0])-(b[0]<a[0]); dy=(b[1]>a[1])-(b[1]<a[1]); r=[a]
    while r[-1]!=b: r.append((r[-1][0]+dx,r[-1][1]+dy))
    return r
class Trasator:
    def __init__(s,W,H): s.W,s.H=int(W/G),int(H/G); s.corp=set(); s.text={}; s.oc={}   # oc[celula]={retea:'H'|'V'|'N'}
    def dreptunghi(s,x0,y0,x1,y1,cost=0):
        import math
        for i in range(math.ceil(min(x0,x1)/G-.01),math.floor(max(x0,x1)/G+.01)+1):
            for j in range(math.ceil(min(y0,y1)/G-.01),math.floor(max(y0,y1)/G+.01)+1):
                if cost: s.text[i,j]=max(cost,s.text.get((i,j),0))
                else: s.corp.add((i,j))
    def ocupa(s,net,cel):
        for k,c in enumerate(cel):
            o='N' if k in(0,len(cel)-1) else ('H' if cel[k-1][1]==c[1] else 'V')
            d=s.oc.setdefault(c,{}); d[net]='N' if d.get(net,o)!=o else o
    def drum(s,net,A,B):
        """A,B multimi de celule; intoarce lista de celule de la A la B"""
        bx=[c[0] for c in B];by=[c[1] for c in B]; x0,x1,y0,y1=min(bx),max(bx),min(by),max(by)
        h=lambda x,y:max(x0-x,0,x-x1)+max(y0-y,0,y-y1)
        q=[];best={};tata={};n=itertools.count()
        for c in A:
            best[c,-1]=0; heapq.heappush(q,(h(*c),next(n),0,c,-1))
        while q:
            f,_,co,c,d=heapq.heappop(q)
            if co>best.get((c,d),1e9): continue
            if c in B:
                r=[c];k=(c,d)
                while k in tata: k=tata[k]; r.append(k[0])
                return r[::-1]
            alt=[o for m,o in s.oc.get(c,{}).items() if m!=net]
            for e,(dx,dy) in enumerate(D4):
                if d>=0 and e==(d^1): continue
                if alt and d>=0 and e!=d: continue       # fara colt pe firul altei retele
                p=(c[0]+dx,c[1]+dy)
                if not(4<=p[0]<=s.W-4 and 4<=p[1]<=s.H-4) or (p in s.corp and p not in B): continue
                hz='H' if dy==0 else 'V'; w=1.0; o2=[o for m,o in s.oc.get(p,{}).items() if m!=net]
                if any(o=='N' or o==hz for o in o2): continue
                if o2:
                    if p in B: continue
                    w+=2.5
                if d>=0 and e!=d: w+=5
                w+=s.text.get(p,0)
                for t in ((p[0]+dy,p[1]+dx),(p[0]-dy,p[1]-dx)):
                    if any(m!=net and o in(hz,'N') for m,o in s.oc.get(t,{}).items()): w+=1.6
                    elif t in s.corp: w+=1
                k=(p,e); c2=co+w
                if c2<best.get(k,1e9)-1e-9: best[k]=c2; tata[k]=(c,d); heapq.heappush(q,(c2+h(*p),next(n),c2,p,e))
        return None
def segmente(cel):
    r=[cel[0]]
    for a,b,c in zip(cel,cel[1:],cel[2:]):
        if (b[0]-a[0],b[1]-a[1])!=(c[0]-b[0],c[1]-b[1]): r.append(b)
    r.append(cel[-1]); return [((a[0]*G,a[1]*G),(b[0]*G,b[1]*G)) for a,b in zip(r,r[1:]) if a!=b]
