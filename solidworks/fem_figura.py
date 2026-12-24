"""Figura FEM din rezultatele nodale SolidWorks Simulation (fem/*_10.npz)."""
import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
plt.rcParams['font.family']='Times New Roman'
def supr(k):
    d=np.load(f'fem/{k}.npz'); X=d['no'][:,1:]*1000; v=d['S'].reshape(-1,12)[:,10]; idx=np.zeros(int(d['no'][:,0].max())+1,int); idx[d['no'][:,0].astype(int)]=np.arange(len(X))
    E=d['el'].reshape(-1,16)[:,1:5].astype(int); E=idx[E]; f=np.vstack([E[:,c] for c in([0,1,2],[0,1,3],[0,2,3],[1,2,3])]); o=np.hstack([E[:,3],E[:,2],E[:,1],E[:,0]])
    _,i,c=np.unique(np.sort(f,1),axis=0,return_index=True,return_counts=True); i=i[c==1]; f,o=f[i],o[i]
    n=np.cross(X[f[:,1]]-X[f[:,0]],X[f[:,2]]-X[f[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]; n*=np.sign((n*(X[f[:,0]]-X[o])).sum(1))[:,None]; return X,v,f,n
def des(a,k,az,el,vm):
    X,v,f,n=supr(k); A,B=np.radians(az),np.radians(el); d=np.array([np.cos(B)*np.sin(A),np.sin(B),np.cos(B)*np.cos(A)]); u=np.array([np.cos(A),0,-np.sin(A)]); w=np.cross(d,u)
    m=n@d>0; f,n=f[m],n[m]; z=X[f].mean(1)@d; o=np.argsort(z); f,n=f[o],n[o]; P=np.stack([X@u,X@w],1); c=plt.cm.turbo(np.clip(v[f].mean(1)/vm,0,1)); c[:,:3]*=(.72+.28*np.clip(n@(d*.6+np.array([.2,.7,.3])),0,1))[:,None]
    a.add_collection(PolyCollection(P[f],facecolors=c,edgecolors=c,linewidths=.2)); a.set_aspect('equal'); a.autoscale_view(); a.axis('off'); j=np.argmax(v); return v[j],P[j]
if __name__=='__main__':
    V=165; g,ax=plt.subplots(1,3,figsize=(13,4.6),gridspec_kw=dict(width_ratios=[1.45,.6,1.45])); 
    for a,k,q in((ax[0],'furca_10',(-35,28)),(ax[1],'coloana_10',(35,18)),(ax[2],'baza_14',(35,28))):
        s,p=des(a,k,*q,V); a.set_title(f'{dict(f="furca",c="coloana",b="baza")[k[0]]}: maximum {s:.0f} MPa',fontsize=13)
    b=g.colorbar(plt.cm.ScalarMappable(plt.Normalize(0,V),'turbo'),ax=ax,shrink=.8,pad=.02); b.set_label('σ von Mises [MPa]',size=12); g.savefig('../figuri/fem.png',dpi=220,bbox_inches='tight')
