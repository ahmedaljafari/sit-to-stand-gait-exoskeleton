"""Figura simularii Cirkit: trei cadre si unghiurile transmise pe portul serial."""
import sys,json,re,itertools,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
src=sys.argv[1]; r=json.load(open(src+'/rec.json')); K=np.array([k for k in r['K'] if k[1]>=0]); sim=lambda w: float(np.interp(w,K[:,0],K[:,1])); r['EV']=[[k,sim(v)] for k,v in r['EV']]; r['F']=[[n,sim(v)] for n,v in r['F']];   # totul in timp simulat
T=dict(r['EV']); L=open(src+'/consola.txt').read()
D=np.array([[float(x) for x in m] for m in re.findall(r'^stare:(\d+),sold:(-?[\d.]+),genunchi:(-?[\d.]+)\s*$',L,re.M)])
seg=[(int(k/10),len(list(g))) for k,g in itertools.groupby(D[:,0])]; print('stari',seg,'genunchi',D[:,2].min(),D[:,2].max(),'sold',D[:,1].min(),D[:,1].max())
g=D[D[:,0]==20][:,2]; v=[i for i in range(1,len(g)-1) if g[i]>60 and g[i]>=g[i-1] and g[i]>g[i+1]]; print('varfuri',v,'perioada s',np.diff(v)*.06)
cadru=lambda t: Image.open(src+'/'+min(r['F'],key=lambda f:abs(f[1]-t))[0]).crop((575,212,1345,922))
fig=plt.figure(figsize=(12,8.3)); gs=fig.add_gridspec(2,3,height_ratios=[1.35,1],hspace=.13,wspace=.03); plt.rcParams.update({'font.size':13,'font.family':'Arial'})
for i,(t,n) in enumerate([(T['sus']-.3,'(a) Repaus, șezând'),(T['mers']+7,'(b) Mers'),(T['urg']+2.5,'(c) Avarie')]): a=fig.add_subplot(gs[0,i]); a.imshow(np.where(np.array(cadru(t)).min(2,keepdims=True)>=233,255,np.array(cadru(t)))); a.axis('off'); a.set_title(n,fontsize=15)
a=fig.add_subplot(gs[1,:]); i0=max(0,seg[0][1]-34); t=(np.arange(len(D))-i0)*.06; a.plot(t,D[:,2],'r',lw=1.8,label='genunchi'); a.plot(t,D[:,1],'b',lw=1.8,label='șold')
N=['Repaus','Ridicare','Mers','Coborâre','Avarie']; C=['#e8e8e8','#d5e8d4','#dae8fc','#fff2cc','#f8cecc']; x=-i0*.06
for k,n in seg:
    a.axvspan(x,x+n*.06,color=C[k],lw=0); c=(max(x,0)+min(x+n*.06,t[-1]))/2; a.text(c,83,N[k],ha='center',va='center',fontsize=12 if n>60 and k else 9); x+=n*.06
a.set_xlim(0,t[-1]); a.set_ylim(-32,92); a.set_xlabel('Timp [s]',fontsize=13); a.set_ylabel('Unghi [°]',fontsize=13); a.tick_params(labelsize=12); a.legend(loc='lower right',fontsize=12); a.grid(alpha=.4)
fig.savefig('../figuri/sim_macheta.png',dpi=200,bbox_inches='tight',pad_inches=.05)
