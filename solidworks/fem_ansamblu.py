"""FEA pe ansamblu in SolidWorks Simulation: python fem_ansamblu.py [element_mm]. Bolturile P, A, B sunt conectori de tip pin."""
import sys,os,json,math,pythoncom,win32com.client as wc,win32com.client.dynamic as dy,numpy as np,time
from win32com.client import VARIANT
D=os.path.dirname(os.path.abspath(__file__)); SIM=r'C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS'; LIB=SIM+r'\lang\english\sldmaterials\solidworks materials.sldmat'
sw=dy.Dispatch(pythoncom.GetActiveObject('SldWorks.Application').QueryInterface(pythoncom.IID_IDispatch)); NUL=VARIANT(pythoncom.VT_DISPATCH,None)
def call(o,n,*a):
    v=getattr(o,n); return v if type(v).__name__=='CDispatch' else v(*a) if callable(v) else v
I4=lambda:VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0); R8=lambda l:VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,l)
el=float(sys.argv[1]) if len(sys.argv)>1 else 14.; t0=time.time()
F=(120+14.4)*9.81*1.2; GB=json.load(open(os.path.join(D,'mase.json')))['03_Furca']['masa']*9.81*1.2; FT=F+GB/2
def modul(): return wc.GetActiveObject('SldWorks.Application').GetAddInObject('SldWorks.Simulation')
o=modul()                       # modulul se incarca o singura data, inaintea modelului
if o is None: sw.LoadAddIn(SIM+r'\Simulation\cosworks.dll')
for k in range(12):
    o=o or modul()
    if o is not None: break
    time.sleep(1.5)
f=os.path.join(D,'fem','ANS.SLDASM'); m=sw.OpenDoc6(f,2,1,'',I4(),I4()); sw.ActivateDoc3('ANS.SLDASM',False,0,I4()); m=sw.ActiveDoc
FE=[]
for c in m.GetComponents(True):
    T=np.array(c.Transform2.ArrayData); Rm=T[:9].reshape(3,3); tr=T[9:12]
    for b in c.GetBodies2(0):
        for q in call(b,'GetFaces'):
            s=call(q,'GetSurface'); bx=np.array(call(q,'GetBox')); P=np.array([[bx[i],bx[j],bx[k]] for i in(0,3) for j in(1,4) for k in(2,5)])@Rm+tr; cy=None
            if call(s,'IsCylinder'): u=s.CylinderParams; cy=(*((np.array(u[:3])@Rm+tr)*1000),u[6]*1000)
            FE.append((q,c.Name2.split('-')[0],cy,P.min(0)*1000,P.max(0)*1000))
print('fete',len(FE))
def g(comp,x,y,r):
    l=[(q,(a[2]+b[2])/2) for q,n,c,a,b in FE if n==comp and c and abs(c[3]-r)<.03 and abs(c[0]-x)<.3 and abs(c[1]-y)<.3]; print(comp,x,y,'fete',len(l)); return l
cw=dy.Dispatch(o.CosmosWorks); sm=call(call(cw,'ActiveDoc'),'StudyManager')
CIT='citeste' in sys.argv; NP=['P 28','P -28','A 34','A 21','A -34','A -21','B 48','B -48','B 21','B -21']
if CIT: st=sm.GetStudy(0); me=call(st,'Mesh')
else:
    for k in range(call(sm,'StudyCount')): sm.DeleteStudy('Ansamblu')
    e=I4(); st=sm.CreateNewStudy3('Ansamblu',0,0,e); print('studiu',e.value)
    Q=call(st,'SolidManager')
    for i in range(call(Q,'ComponentCount')):
        c=Q.GetComponentAt(i,I4()); print('material',call(c,'ComponentName'),[c.GetSolidBodyAt(j,I4()).SetLibraryMaterial(LIB,'AISI 1020') for j in range(call(c,'SolidBodyCount'))])
    print('contact global: fara lipire',call(st,'ContactManager').SetGlobalContact(1,0)); L=call(st,'LoadsAndRestraintsManager')
    def plan(i):
        k=0; q=call(m,'FirstFeature')
        while q is not None:
            if call(q,'GetTypeName2')=='RefPlane':
                if k==i: return q
                k+=1
            q=call(q,'GetNextFeature')
    FRONT,TOP=plan(0),plan(1); ob=lambda l:[q._oleobj_ for q in l]
    def pin(n,A,B):      # cate un conector pentru fiecare pereche de gauri din aceeasi parte
        for a in A:
            for b in B:
                if a[1]*b[1]>=-1: pin1(f'{n} {a[1]:.0f}/{b[1]:.0f}',[a[0]],[b[0]])
    def pin1(n,a,b):
        e=I4(); k=L.AddPinConnector(ob(a),ob(b),e); print('pin',n,'err',e.value,k)
        if e.value: raise SystemExit('pin')
        call(k,'PinConnectorBeginEdit'); k.IncludeTypeWithRetainerRing=1; print('edit',call(k,'PinConnectorEndEdit'),'nume',call(k,'Name') if hasattr(k,'Name') else '')
        return k
    pin('P',g('ANS_Cadru',0,1100,6.05),g('ANS_Furca',0,1100,6.05)); pin('A',g('ANS_Cadru',100,500,6.05),g('ANS_Actuator',100,500,6.05)); pin('B',g('ANS_Furca',250,1100,6.05),g('ANS_Actuator',250,1100,6.05))
    for x in(-150,1050):
        for z in(400,-400):
            q=[q for q,n,c,a,b in FE if n=='ANS_Cadru' and abs(a[1]-60)<.1 and abs(b[1]-60)<.1 and abs((a[0]+b[0])/2-x)<1 and abs((a[2]+b[2])/2-z)<1]; e=I4(); r=L.AddRestraint(5,ob(q),TOP,e)
            r.RestraintBeginEdit(); r.SetTranslationComponentsValues(1 if x<0 else 0,1 if x<0 and z>0 else 0,1,0.,0.,0.); print('reazem',x,z,len(q),e.value,call(r,'RestraintEndEdit'))
    v=[q for q,z in g('ANS_Furca',750,1100,8)]; e=I4(); h=L.AddForce3(0,0,0,0,0,0,R8([0.]),R8([0.]),False,False,0,0,0,0.,R8([0.,-FT/len(v),0.,0.,0.,0.]),False,False,ob(v),FRONT,False,e); print('forta',e.value)
    call(h,'ForceBeginEdit'); h.SetForceComponentValues2(0,1,0,0.,-FT/len(v),0.); print('edit',call(h,'ForceEndEdit'))
    me=call(st,'Mesh'); me.Quality=1; print('retea',st.CreateMesh(0,el,el/20),me.NodeCount,me.ElementCount,round(time.time()-t0),flush=True)
    print('rulare',call(st,'RunAnalysis'),round(time.time()-t0),flush=True)
R=call(st,'Results')
def mm(fn,*a):
    e=I4(); r=getattr(R,fn)(*a,e); return r,e.value
no=np.array(call(me,'GetNodes'),float).reshape(-1,4); Sg=np.array(mm('GetStress',0,1,NUL,3)[0],float); U=mm('GetTranslationalDisplacement',1,NUL,0)
rf=np.array(mm('GetReactionForcesAndMoments',1,NUL,0)[0]).reshape(-1,9); s=mm('GetMinMaxStress',9,0,1,NUL,3); u=mm('GetMinMaxDisplacement',3,1,NUL,0)
print('max',s,u,'reactiuni',rf[:,1:4].sum(0),'FT',FT)
np.savez_compressed(os.path.join(D,'fem',f'ansamblu_{el:g}.npz'),no=no,S=Sg,U=np.array(U[0] if U[0] is not None else []),rf=rf,el=np.array(call(me,'GetElements'),float))
FC={'P':np.zeros(3),'A':np.zeros(3),'B':np.zeros(3)}; VC={}
for i,p in enumerate(NP):
    v=mm('GetConnectorForces2',1,f'Pin Connector-{i+1}',0)[0]; FC[p[0]]+=np.array(v[:3]); VC[p]=[round(q,1) for q in v[:3]]
print('conectori',VC); print('sume',{k:v.round(1).tolist() for k,v in FC.items()},'Fa',np.linalg.norm(FC['A']),np.linalg.norm(FC['B']),'unghi',math.degrees(math.atan2(FC['A'][0],FC['A'][1])))
ECH=np.linalg.norm(FC['A']+FC['B'])/np.linalg.norm(FC['B']); print('dezechilibru actuator %.3f'%ECH)
json.dump(dict(element=el,noduri=int(me.NodeCount),elemente=int(me.ElementCount),vm_max=s[0][3],vm_nod=int(s[0][2]),u_max=u[0][3],Fa_A=float(np.linalg.norm(FC['A'])),Fa_B=float(np.linalg.norm(FC['B'])),dezechilibru=float(ECH),conectori=VC),open(os.path.join(D,'fem',f'ansamblu_{el:g}.json'),'w'),indent=1); CIT or m.Save3(1,I4(),I4()); print('GATA',round(time.time()-t0))
sw.CloseDoc('ANS.SLDASM')
