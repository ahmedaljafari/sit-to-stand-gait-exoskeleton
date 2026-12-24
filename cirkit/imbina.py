"""Imbina capturile din editorul Cirkit Designer intr-o singura imagine."""
import sys,numpy as np
from PIL import Image
D=sys.argv[1]; T=[np.array(Image.open(f'{D}/{i}.png').convert('RGB')) for i in range(6)]
for t in T: print(t.shape)
w=min(T[1].shape[1],T[3].shape[1]); R=[np.hstack([T[2*i],T[2*i+1][:,:w]]) for i in range(3)]
def dec(a,b):
    a=a.astype(int);b=b.astype(int);n=a.shape[0]
    e={s:np.abs(a[s:n-6]-b[:n-6-s]).mean() for s in range(300,n-30)}
    s=min(e,key=e.get); print('decalaj',s,round(e[s],2)); return s
s1,s2=dec(R[0],R[1]),dec(R[1],R[2])
M=np.vstack([R[0][:s1+30],R[1][30:s2+30],R[2][30:]]); 
bg=M[5,5]; m=(np.abs(M.astype(int)-bg).sum(2)>30); ys,xs=np.where(m); q=14
Image.fromarray(M[max(0,ys.min()-q):ys.max()+q,max(0,xs.min()-q):xs.max()+q]).save('schema_cirkit.png'); print(Image.open('schema_cirkit.png').size)
