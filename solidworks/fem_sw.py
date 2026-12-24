"""FEM in SolidWorks Simulation, pe copii ale pieselor (folder fem). Utilizare: python fem_sw.py furca|coloana [element_mm]"""
import time,sys,os,json,shutil,pythoncom,win32com.client as wc
from win32com.client import VARIANT,gencache
D=os.path.dirname(os.path.abspath(__file__)); SIM=r'C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS'
LIB=SIM+r'\lang\english\sldmaterials\solidworks materials.sldmat'
import win32com.client.dynamic as dy
sw=dy.Dispatch(pythoncom.GetActiveObject('SldWorks.Application').QueryInterface(pythoncom.IID_IDispatch)); NUL=VARIANT(pythoncom.VT_DISPATCH,None)
def call(o,n,*a):
    v=getattr(o,n)
    return v if type(v).__name__=='CDispatch' else v(*a) if callable(v) else v
I4=lambda:VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
ARR=lambda l:VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_DISPATCH,l)
MOD=None
import math
F=(120+14.4)*9.81*1.2; GB=json.load(open(os.path.join(D,'mase.json')))['03_Furca']['masa']*9.81*1.2; FT=F+GB/2; _l=math.hypot(150,600); FA=(F*.75+GB*.375)/(.25*600/_l); AX,AY=FA*150/_l,FA*600/_l; print('F',round(F),'FT',round(FT),'Fa',round(FA))
INIT='initial' in sys.argv; SRC='initial' if INIT else '.'; caz=sys.argv[1]; el=float(sys.argv[2]) if len(sys.argv)>2 else 8.0
src,nume={'furca':('03_Furca','FEM_Furca'),'coloana':('02_Coloana','FEM_Coloana'),'baza':('fem/SRC_Baza','FEM_Baza')}[caz]
sw.CloseDoc(nume+'.SLDPRT'); f=os.path.join(D,'fem',nume+'.SLDPRT'); shutil.copy(os.path.join(D,SRC,src+'.SLDPRT'),f)
o=None                         # modulul Simulation se incarca o singura data, inaintea modelului
for k in range(12):
    try: o=wc.GetActiveObject('SldWorks.Application').GetAddInObject('SldWorks.Simulation')
    except Exception: pass
    if o is not None: break
    if k==0: sw.LoadAddIn(SIM+r'\Simulation\cosworks.dll')
    time.sleep(1.5)
m=sw.OpenDoc6(f,1,1,'',I4(),I4()); sw.ActivateDoc3(nume+'.SLDPRT',False,0,I4())
def fete():
    r=[]
    for b in m.GetBodies2(0,True):
        for q in call(b,'GetFaces'):
            s=call(q,'GetSurface'); bx=[v*1000 for v in call(q,'GetBox')]
            r.append((q,[v*1000 for v in s.CylinderParams] if call(s,'IsCylinder') else None,bx))
    print('corpuri',len(m.GetBodies2(0,True)),'fete',len(r)); return r
FE=fete()
def gauri(x,y,r): 
    l=[q for q,c,b in FE if c and abs(c[6]-r)<.02 and abs(c[0]-x)<.2 and abs(c[1]-y)<.2 and max(abs(b[2]),abs(b[5]))>30.5]; print('gaura',x,y,r,len(l)); return l
def plan(i):
    k=0; q=call(m,'FirstFeature')
    while q is not None:
        if call(q,'GetTypeName2')=='RefPlane':
            if k==i: return q
            k+=1
        q=call(q,'GetNextFeature')
import time
cw=dy.Dispatch(o.CosmosWorks); ad=call(cw,'ActiveDoc'); sm=call(ad,'StudyManager')
e=I4(); st=sm.CreateNewStudy3('Static',0,0,e); print('studiu',e.value)
c=call(st,'SolidManager').GetComponentAt(0,I4()); b=c.GetSolidBodyAt(0,I4()); print('material',b.SetLibraryMaterial(LIB,'AISI 1020'))
L=call(st,'LoadsAndRestraintsManager')
TOP,FRONT=plan(1),plan(0)
def forta(fl,fx,fy):          # forta totala [N] pe directiile x si y globale; plan de referinta: Front (dir1=x, dir2=y)
    e=I4(); g=L.AddForce3(0,0,0,0,0,0,VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[0.]),VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[0.]),False,False,0,0,0,0.,
        VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[fx/len(fl),fy/len(fl),0.,0.,0.,0.]),False,False,[q._oleobj_ for q in fl],FRONT,False,e); print('forta',fx,fy,'err',e.value)
    call(g,'ForceBeginEdit'); g.SetForceComponentValues2(1 if fx else 0,1 if fy else 0,0,abs(fx)/len(fl),abs(fy)/len(fl),0.)
    if fx<0 or fy<0: g.SetForceComponentValues2(1 if fx else 0,1 if fy else 0,0,fx/len(fl),fy/len(fl),0.)
    print('edit forta',call(g,'ForceEndEdit')); return g
def blocaj(t,fl,ref=None):
    global MOD
    for k in ([MOD] if MOD is not None else range(4)):
        e=I4(); A=[lambda:[q._oleobj_ for q in fl],lambda:VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_VARIANT,fl),lambda:VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_DISPATCH,[q._oleobj_ for q in fl]),lambda:tuple(fl)][k]
        try: g=L.AddRestraint(t,A(),ref or NUL,e)
        except Exception as x: print('mod',k,x); continue
        print('blocaj',t,'mod',k,'err',e.value,g)
        if e.value==0 and g is not None: MOD=k; return g
    raise SystemExit('blocaj esuat')
if caz=='furca':
    blocaj(4,gauri(0,0,6.05)); g=blocaj(5,gauri(250,0,6.05),TOP)
    g.RestraintBeginEdit(); g.SetTranslationComponentsValues(0,0,1,0.,0.,0.); print('edit',call(g,'RestraintEndEdit'))
    forta(gauri(750,0,8),0,-FT)   # sarcina la ham + greutatea furcii redusa la varf
elif caz=='baza':    # reazeme la roti: vertical pe toate; x pe cele din spate; z pe una (fara incastrare suplimentara)
    for x in(-150,1050):
        for z in(400,-400):
            q=[f for f,cy,b in FE if abs(b[1]-60)<.1 and abs(b[4]-60)<.1 and abs((b[0]+b[3])/2-x)<1 and abs((b[2]+b[5])/2-z)<1]; print('reazem',x,z,len(q))
            g=blocaj(5,q,TOP); g.RestraintBeginEdit(); g.SetTranslationComponentsValues(1 if x<0 else 0,1 if x<0 and z>0 else 0,1,0.,0.,0.); call(g,'RestraintEndEdit')
    forta(gauri(0,1100,6),AX,AY-F-GB); forta(gauri(100,500,6),-AX,-AY)
else:
    jos=[q for q,cy,bx in FE if abs(bx[1]-150)<.1 and abs(bx[4]-150)<.1]; blocaj(0,jos)
    forta(gauri(0,1100,6),AX,AY-F-GB); forta(gauri(100,500,6),-AX,-AY)
me=call(st,'Mesh'); me.Quality=1
print('retea',st.CreateMesh(0,el,el/20),'noduri',me.NodeCount,'elemente',me.ElementCount,flush=True)
print('rulare',call(st,'RunAnalysis'),flush=True)
R=call(st,'Results')
def mm(fn,*a):
    e=I4(); r=getattr(R,fn)(*a,e); return r,e.value
import numpy as np
if INIT: caz+='_initial'
no=np.array(call(me,'GetNodes'),float).reshape(-1,4); S=mm('GetStress',0,1,NUL,3)[0]; print('noduri',no.shape,no[:2],'stress',len(S),[round(v,2) for v in S[:26]])
rf=np.array(mm('GetReactionForcesAndMoments',1,NUL,0)[0]).reshape(-1,9); s=mm('GetMinMaxStress',9,0,1,NUL,3); u=mm('GetMinMaxDisplacement',3,1,NUL,0)
print('max',s,u); print('suma reactiuni',rf[:,1:4].sum(0))
np.savez_compressed(os.path.join(D,'fem',f'{caz}_{el:g}.npz'),no=no,S=np.array(S),rf=rf,el=np.array(call(me,'GetElements'),float))
json.dump(dict(element=el,noduri=int(me.NodeCount),elemente=int(me.ElementCount),vm_max=s[0][3],vm_nod=int(s[0][2]),u_max=u[0][3]),open(os.path.join(D,'fem',f'{caz}_{el:g}.json'),'w'),indent=1)
call(m,'ViewZoomtofit2'); m.Save3(1,I4(),I4())
try:
    e=I4(); P=R.CreatePlot(2,9,3,False,e); print('grafic',e.value,P)
    if P is not None:
        call(P,'ActivatePlot'); m.ShowNamedView2('*Isometric',7); call(m,'ViewZoomtofit2'); call(m,'GraphicsRedraw2'); print('bmp',m.SaveBMP(os.path.join(D,'fem',f'{caz}_vm.bmp'),1600,1100))
except Exception as x: print('grafic nereusit',x)
