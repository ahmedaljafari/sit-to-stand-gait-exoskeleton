"""Prelucrare FEA ansamblu: maxime pe piese + figura. python fem_ansamblu_fig.py [element]"""
import sys,json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.tri as mt
import fem_figura as FF
k=f'ansamblu_{sys.argv[1] if len(sys.argv)>1 else 14}'; d=np.load(f'fem/{k}.npz'); X=d['no'][:,1:]*1000; ids=d['no'][:,0].astype(int); v=d['S'].reshape(-1,12)[:,10]
idx=np.zeros(ids.max()+1,int); idx[ids]=np.arange(len(X)); E=idx[d['el'].reshape(-1,16)[:,1:11].astype(int)]
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
A=sp.coo_matrix((np.ones(len(E)*9),(np.repeat(E[:,0],9),E[:,1:].ravel())),shape=(len(X),)*2); _,l=cc(A,False); lb=l[E[:,0]]
U=d['U'].reshape(-1,d['U'].size//len(X)) if d['U'].size else None
R={}
for c in np.unique(lb):
    n=np.unique(E[lb==c]); b=X[n]; nm='baza+coloana' if b[:,0].min()<-150 else 'furca' if np.ptp(b[:,2])>400 else 'actuator'
    j=n[np.argmax(v[n])]; q=dict(vm=float(v[j]),loc=[round(t,1) for t in X[j]],noduri=len(n),p999=float(np.percentile(v[n],99.9)),p99=float(np.percentile(v[n],99)))
    if nm not in R or R[nm]['vm']<q['vm']: R[nm]=q
    if nm=='baza+coloana':
        for t,s in(('coloana',b[:,1]>152),('baza',b[:,1]<=152)): m=n[s]; i=m[np.argmax(v[m])]; R[t]=dict(vm=float(v[i]),loc=[round(z,1) for z in X[i]])
for a,b in R.items(): print(a,b)
print('U',None if U is None else (U.shape,U[:1]))
json.dump(R,open(f'fem/{k}_piese.json','w'),indent=1)
V=100; g,ax=plt.subplots(1,2,figsize=(12,6.2)); s,p=FF.des(ax[0],k,35,25,V); FF.des(ax[1],k,0,4,V); ax[0].set_title('(a)',y=-.06); ax[1].set_title('(b)',y=-.06)
b=g.colorbar(plt.cm.ScalarMappable(plt.Normalize(0,V),'turbo'),ax=ax,shrink=.8,pad=.02,extend='max'); b.set_label('σ von Mises [MPa]',size=13); g.savefig('../figuri/fem_ansamblu.png',dpi=200,bbox_inches='tight')
