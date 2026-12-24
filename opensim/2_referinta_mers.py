"""Din rezultatele OpenSim: figurile si referinta de mers (serie Fourier) pentru MATLAB, ESP32 si animatie."""
import json,os,re,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
D=os.path.dirname(os.path.abspath(__file__)); A=lambda *p:os.path.join(D,*p); plt.rcParams.update({'font.family':'Times New Roman','font.size':12})
def ld(f):
    L=open(A('date',f)).read().split('\n'); k=next(i for i,l in enumerate(L) if l.strip()=='endheader'); c=L[k+1].split(); return c,np.array([list(map(float,l.split())) for l in L[k+2:] if l.strip()])
c,d=ld('ik_rezultat.mot'); ci,i=ld('id_rezultat.sto'); cg,g=ld('subject01_walk1_grf.mot'); fy=g[:,cg.index('ground_force_vy')]; on=g[1:,0][(fy[1:]>20)&(fy[:-1]<=20)]; off=g[1:,0][(fy[1:]<=20)&(fy[:-1]>20)]
t0,t1=on[0],on[1]; sprijin=(off[off>t0][0]-t0)/(t1-t0); ph=np.linspace(0,1,101); m=72.6
gr=lambda C,X,n,s=1: s*np.interp(t0+ph*(t1-t0),X[:,0],X[:,C.index(n)])
q=dict(sold=gr(c,d,'hip_flexion_r'),genunchi=gr(c,d,'knee_angle_r',-1),glezna=gr(c,d,'ankle_angle_r'))
M=dict(sold=gr(ci,i,'hip_flexion_r_moment',1/m),genunchi=gr(ci,i,'knee_angle_r_moment',-1/m),glezna=gr(ci,i,'ankle_angle_r_moment',1/m))
NH=6; F=lambda y:np.linalg.lstsq(np.column_stack([np.ones(101)]+[f(2*np.pi*k*ph) for k in range(1,NH+1) for f in(np.cos,np.sin)]),y,rcond=None)[0]
E=lambda z,x:z[0]+sum(z[2*k-1]*np.cos(2*np.pi*k*x)+z[2*k]*np.sin(2*np.pi*k*x) for k in range(1,NH+1))
Z={k:F(q[k]).round(4) for k in('sold','genunchi')}; er={k:float(np.sqrt(np.mean((E(Z[k],ph)-q[k])**2))) for k in Z}
r=dict(T=t1-t0,sprijin=float(sprijin),rms_fourier=er,lim={k:[float(v.min()),float(v.max())] for k,v in q.items()},M={k:[float(v.min()),float(v.max())] for k,v in M.items()},rom_ref={k:[float(E(Z[k],ph).min()),float(E(Z[k],ph).max())] for k in Z},coef={k:list(map(float,v)) for k,v in Z.items()})
e=ld('subject01_ik_marker_errors.sto')[1]; r['rms_markeri_mm']=float(e[:,2].mean()*1000); r['max_markeri_mm']=float(e[:,3].max()*1000)
json.dump(r,open(A('referinta.json'),'w'),indent=1); print({k:v for k,v in r.items() if k!='coef'})
ml=lambda v:' '.join('%.4f'%x for x in v)
open(A('..','matlab','mers.m'),'w',encoding='utf8').write(f"""function [qh,qk] = mers(ph)
%#codegen
% MERS  Referinta de mers din OpenSim (model Gait2392, subiect 01), serie Fourier cu {NH} armonici. ph = 0..1, 0 = contactul calcaiului.
% Generat de opensim/2_referinta_mers.py. Flexia pozitiva.
A = [{ml(Z['sold'])}];
B = [{ml(Z['genunchi'])}];
qh = A(1) + zeros(size(ph)); qk = B(1) + zeros(size(ph));
for k = 1:{NH}
    c = cos(2*pi*k*ph); s = sin(2*pi*k*ph);
    qh = qh + A(2*k)*c + A(2*k+1)*s;  qk = qk + B(2*k)*c + B(2*k+1)*s;
end
qh = deg2rad(qh); qk = deg2rad(qk);
end
""")
cc=lambda v:', '.join('%.4ff'%x for x in v)
open(A('..','firmware','control_msb','mers_ref.h'),'w',encoding='utf8').write(f"""// Referinta de mers din OpenSim (Gait2392, subiect 01), serie Fourier cu {NH} armonici. Generat de opensim/2_referinta_mers.py
#pragma once
#include <math.h>
inline void mersRef(float ph, float &sold, float &genunchi) {{        // ph = 0..1, 0 = contactul calcaiului; grade
  static const float A[{2*NH+1}] = {{{cc(Z['sold'])}}};
  static const float B[{2*NH+1}] = {{{cc(Z['genunchi'])}}};
  ph -= floorf(ph); sold = A[0]; genunchi = B[0];
  for (int k = 1; k <= {NH}; k++) {{
    const float c = cosf(2 * (float)M_PI * k * ph), s = sinf(2 * (float)M_PI * k * ph);
    sold += A[2*k-1] * c + A[2*k] * s; genunchi += B[2*k-1] * c + B[2*k] * s;
  }}
}}
""")
# figura 1: modelul in cinci faze
def vtp(f):
    t=open(A('date','Geometry',f)).read(); ar=lambda s:np.array(re.search(r'<%s>.*?<DataArray[^>]*>(.*?)</DataArray>'%s,t,re.S)[1].split(),float); p=ar('Points').reshape(-1,3)
    P=re.search(r'<Polys>(.*?)</Polys>',t,re.S)[1]; a=[np.array(x.split(),int) for x in re.findall(r'<DataArray[^>]*>(.*?)</DataArray>',P,re.S)]; return p,np.split(a[0],a[1][:-1])
R=json.load(open(A('date','pozitii.json'))); f,ax=plt.subplots(figsize=(11,4.3)); ax.set_aspect('equal'); ax.axis('off'); ca={}
n0=['contactul călcâiului','preluarea sarcinii','sprijin median','desprinderea vârfului','balans']; sun=np.array([.35,.55,.75]); sun/=np.linalg.norm(sun)
for k,s in enumerate(R):
    pel=next(b for b in s['corpuri'] if b['n']=='pelvis')['p'][0]; X0=k*1.02-pel; PT=[];CO=[];Zz=[]
    for b in s['corpuri']:
        Q=np.array(b['R'])
        for fi,sc in b['g']:
            if fi not in ca: ca[fi]=vtp(os.path.basename(fi))
            p,F_=ca[fi]; w=(p*sc)@Q.T+b['p']; w=w-[0,0,0]
            for q_ in F_:
                v=w[q_]; nn=np.cross(v[1]-v[0],v[2]-v[0]); l=np.linalg.norm(nn); 
                if l==0: continue
                sh=.45+.55*abs(nn@sun)/l; PT.append(v[:,:2]+[X0,0]); CO.append((.96*sh,.92*sh,.82*sh)); Zz.append(v[:,2].mean())
    o=np.argsort(Zz); ax.add_collection(PolyCollection([PT[j] for j in o],facecolors=[CO[j] for j in o],edgecolors='none',antialiased=False,zorder=2))
    for n,p in s['muschi']:
        if n.endswith('_l'): continue
        p=np.array(p); ax.plot(p[:,0]+X0,p[:,1],c='#c0282d',lw=.8,alpha=.75,zorder=3)
    p=np.array(s['markeri']); ax.plot(p[:,0]+X0,p[:,1],'o',c='#e667a8',ms=2.2,zorder=4)
    ax.text(k*1.02,-.13,f"{n0[k]}\n{s['ph']*100:.0f}%",ha='center',va='top',size=12)
ax.plot([-.6,4.7],[-.01,-.01],c='.5',lw=1); ax.set_xlim(-.55,4.65); ax.set_ylim(-.38,1.9); f.tight_layout(pad=.2); f.savefig(A('..','figuri','opensim_model.png'),dpi=220)
# figura 2: unghiuri si momente
f,ax=plt.subplots(1,2,figsize=(10,3.4)); K=(('sold','șold','#1f4e9c'),('genunchi','genunchi','#c0392b'),('glezna','gleznă','#2e7d32'))
for k,n,co in K:
    ax[0].plot(ph*100,q[k],c=co,label=n); ax[1].plot(ph*100,M[k],c=co,label=n)
    if k in Z: ax[0].plot(ph*100,E(Z[k],ph),'k--',lw=1,label='referința folosită' if k=='sold' else None)
for a in ax: a.axvline(sprijin*100,c='.5',ls=':'); a.grid(alpha=.3); a.set_xlabel('Ciclul de mers [%]'); a.set_xlim(0,100)
ax[0].set_ylabel('Unghi [°]'); ax[1].set_ylabel('Moment articular [N·m/kg]'); ax[0].legend(fontsize=10); f.tight_layout(); f.savefig(A('..','figuri','opensim_unghiuri.png'),dpi=220)
