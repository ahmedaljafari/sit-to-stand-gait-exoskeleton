"""Genereaza piesele si ansamblurile SolidWorks (mm). x spre pacient, y sus, z lateral."""
import sys, os, json, math, time
import pythoncom, win32com.client as wc
from win32com.client import VARIANT
D=os.path.dirname(os.path.abspath(__file__)); FIG=os.path.join(D,'..','figuri')
sw=wc.Dispatch("SldWorks.Application"); sw.Visible=True
NUL=VARIANT(pythoncom.VT_DISPATCH,None)
def call(o,n,*a):
    v=getattr(o,n)
    if isinstance(v,wc.CDispatch): return v
    return v(*a) if callable(v) else v
def R(x0,x1,y0,y1): return ('r',x0,x1,y0,y1)
def C(x,y,r): return ('c',x,y,r)
def P(ax,a,b,out,*holes): return dict(ax=ax,a=a,b=b,out=out,holes=holes)
def aria(s): return (s[2]-s[1])*(s[4]-s[3]) if s[0]=='r' else math.pi*s[3]**2
def tub(ax,a,b,x0,x1,y0,y1,t): return P(ax,a,b,R(x0,x1,y0,y1),R(x0+t,x1-t,y0+t,y1-t))
# coordonate 2D: ax z -> (x,y); ax x -> (z,y); ax y -> (x,z)
S=[1,-1]; W=lambda s,a,b:(min(s*a,s*b),max(s*a,s*b))
parts={}
def add(n,mat,col,*sol): parts[n]=(mat,col,sol)
OTEL,AL='AISI 1020','6061 Alloy'
b=[]
for s in S: b.append(tub('x',-190,1090,s*400-20,s*400+20,90,150,3))
b+=[tub('z',-380,380,-40,40,90,150,4), tub('z',-380,380,-130,-90,110,150,3), P('x',-90,-40,R(-30,30,110,150))]   # traversa 80x60x4 sub peretii coloanei (rezultat FEM)
for s in S: b.append(P('z',*W(s,24,30),R(-39,39,91,149)))   # diafragme sub peretii laterali ai coloanei
add('01_Baza',OTEL,(.15,.3,.6),*b)
c=[tub('y',150,1200,-40,40,-30,30,4)]
for s in S: c.append(P('z',*W(s,30,38),R(-40,130,440,560),C(100,500,6)))
for s in S: c.append(P('z',*W(s,17,25),R(40,118,440,510),C(100,500,6.05)))   # urechi interioare: jocul boltului 2 mm
c+=[P('z',-60,60,C(0,1100,6))]   # bolt strapuns
add('02_Coloana',OTEL,(.15,.3,.6),*c)
f=[]
for s in S:
    z=W(s,42,50)
    f+=[P('z',*z,R(-30,285,-30,30),C(0,0,6.05),C(250,0,6.05)), tub('x',275,770,s*290-15,s*290+15,30,80,3),
        P('z',*W(s,275,283),R(730,770,-20,30)), P('z',*W(s,232,275),C(750,0,8)), P('y',80,200,C(500,s*290,15))]
f.append(tub('z',-305,305,225,275,30,80,4))
for s in S:   # intarituri rezultate din FEM: diafragme in traversa si placi la coltul brat-traversa
    f+=[P('z',*W(s,42,50),R(226,274,31,79)), P('z',*W(s,273,279),R(226,274,31,79)), P('z',*W(s,299,305),R(226,274,31,79)),
        P('z',*W(s,49,55),C(250,0,25),C(250,0,6.05)),   # bucsa sudata la bolt
        P('y',80,85,R(225,355,*W(s,215,305))), P('y',25,30,R(225,355,*W(s,215,305)))]
for s in S: f+=[P('z',*W(s,17,25),R(225,275,-22,30),C(250,0,6.05)), P('z',*W(s,17,25),R(226,274,31,79))]   # urechi interioare la boltul actuatorului + diafragme
add('03_Furca',OTEL,(.85,.45,.1),*f)
add('04_Actuator_corp',AL,(.25,.25,.27),P('z',-15,15,C(0,0,20),C(0,0,6.05)),P('y',18,340,C(0,0,29),C(0,0,11)),P('z',-29,29,R(30,95,40,160)))
add('05_Actuator_tija',OTEL,(.8,.8,.82),P('y',-400,-14,C(0,0,10)),P('z',-15,15,C(0,0,16),C(0,0,6.05)))
add('06_Bolt_actuator',OTEL,(.7,.7,.7),P('z',-55,55,C(0,0,6)),P('z',55,63,C(0,0,10)),P('z',-63,-55,C(0,0,10)))
add('07_Roata',AL,(.1,.1,.1),P('z',-14,14,C(0,0,37.5)),P('z',-18,-14,R(-15,15,-10,52.5)),P('z',14,18,R(-15,15,-10,52.5)),P('y',48.5,52.5,R(-15,15,-18,18)))
add('08_Cutie_electronica','ABS',(.9,.9,.92),P('x',-130,-40,R(-90,90,600,850)),P('x',-136,-130,C(0,790,18)))
add('09_Acumulator','ABS',(.2,.5,.25),P('y',150,300,R(-185,-45,-90,90)))
h=[P('x',150,158,R(-231,231,20,100)),tub('x',158,200,-120,120,40,260,4), P('x',158,162,R(-116,116,44,256))]
for s in S: h.append(P('z',*W(s,225,231),R(-45,158,-45,120),C(0,0,8))); h.append(P('z',*W(s,231,246),C(0,90,6)))
add('10_Centura_pelviana',AL,(.75,.75,.78),*h)
# tronsoane exoschelet: articulatia superioara in origine, spre -y; z: fata spre exterior
for s,l in ((1,'dr'),(-1,'st')):   # piese dreapta / stanga, in oglinda fata de planul xy
    add('11_Coapsa_'+l,AL,(.12,.12,.13),P('z',*W(s,0,6),R(-22,22,-487.5,22),C(0,0,8),C(0,-465.5,8)),P('z',*W(s,-30,6),R(-60,-22,-290,-230)))
    add('12_Gamba_'+l,AL,(.12,.12,.13),P('z',*W(s,0,6),R(-20,20,-485,22),C(0,0,8),C(0,-467.4,6.05)),P('z',*W(s,-30,6),R(-60,-20,-270,-210)))
    add('13_Talpa_'+l,AL,(.12,.12,.13),P('z',*W(s,-6,0),R(-20,20,-66,20)),P('z',*W(s,0,8),C(0,0,6)),P('y',-74,-66,R(-180,70,*W(s,-100,0))))
add('14_Motoreductor',AL,(.3,.3,.33),P('z',0,30,C(0,0,45)),P('z',30,90,C(0,0,32)),P('z',-20,0,C(0,0,7.9)))
add('15_Chinga','ABS',(.7,.1,.1),P('z',0,4,R(-20,20,-273,20),C(0,0,8.1),C(0,-253,6.05)))

def plane(m,i):
    f=call(m,'FirstFeature'); k=0
    while f is not None:
        if call(f,'GetTypeName2')=='RefPlane':
            if k==i: return f
            k+=1
        f=call(f,'GetNextFeature')
def make(n):
    mat,col,sol=parts[n]; m=sw.NewDocument(sw.GetUserPreferenceStringValue(8),0,0,0)
    sm=m.SketchManager
    for q in sol:
        m.ClearSelection2(True); plane(m,{'z':0,'y':1,'x':2}[q['ax']]).Select2(False,0)
        sm.InsertSketch(True); sm.AddToDB=True
        for sh in (q['out'],)+q['holes']:
            if sh[0]=='r':
                x0,x1,y0,y1=[v/1000 for v in sh[1:]]
                if q['ax']=='x': x0,x1=-x0,-x1
                if q['ax']=='y': y0,y1=-y0,-y1
                sm.CreateCornerRectangle(x0,y0,0,x1,y1,0)
            else:
                x,y,r=[v/1000 for v in sh[1:]]
                if q['ax']=='x': x=-x
                if q['ax']=='y': y=-y
                sm.CreateCircleByRadius(x,y,0,r)
        sm.AddToDB=False
        L=(q['b']-q['a'])/1000; o=q['a']/1000
        ft=m.FeatureManager.FeatureExtrusion3(True,False,False,0,0,L,0,False,False,False,False,0,0,False,False,False,False,True,True,True,3 if o else 0,abs(o),o<0)
        if ft is None: raise RuntimeError(f'{n}: extrudare esuata {q}')
    m.SetMaterialPropertyName2('','SOLIDWORKS Materials.sldmat',mat)
    m.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,list(col)+[.5,.8,.4,.4,0,0])
    call(m,'ForceRebuild3',False)
    mp=call(m.Extension,'CreateMassProperty'); bb=[round(v*1000,1) for v in m.GetPartBox(True)]
    info=dict(masa=mp.Mass,cg=[v*1000 for v in mp.CenterOfMass],box=bb)
    m.SaveAs3(os.path.join(D,n+'.SLDPRT'),0,1)
    print(n,round(info['masa'],3),bb,flush=True); return info

def deschide(n):
    e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0); w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
    m=sw.OpenDoc6(os.path.join(D,n+'.SLDPRT'),1,1,'',e,w)
    if m is None: raise RuntimeError('deschidere '+n)
    c=[min(1,.25+.85*v) for v in parts[n][1]]   # culori deschise pentru capturi
    m.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,c+[1,1,.2,.3,0,.25]); m.SaveAs3(os.path.join(D,n+'.SLDPRT'),0,1)
MASA_IMPUSA={'14_Motoreductor':2.0}   # masa presupusa a motoreductorului real [kg]
def rot(a): c,s=math.cos(a),math.sin(a); return c,s
def asm(nume,th,qh,qk,hip,info):
    """th unghi furca, qh/qk unghiuri coapsa/gamba fata de verticala (spre -x)"""
    m=sw.NewDocument(sw.GetUserPreferenceStringValue(9),0,0,0); mu=call(sw,'GetMathUtility'); mu._FlagAsMethod('CreateTransform')
    tot=[0,0,0,0]; exo=[0]; n0=[0]
    def put(n,x=0,y=0,z=0,a=0,oglinda=False,e=False):
        c=m.AddComponent5(os.path.join(D,n+'.SLDPRT'),0,'',False,'',0,0,0)
        if c is None: raise RuntimeError('inserare '+n)
        cs,sn=rot(a)
        # rotatie cu a in jurul z; oglindire = rotatie 180 in jurul y inainte
        k=-1 if oglinda else 1
        r=[k*cs,k*sn,0, -sn,cs,0, 0,0,k]
        c.Select4(False,NUL,False); m.UnfixComponent()
        c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,r+[x/1000,y/1000,z/1000,1,0,0,0]))
        c.Select4(False,NUL,False); m.FixComponent()
        i=info[n]; g=i['cg']; gx=k*cs*g[0]-sn*g[1]+x; gy=k*sn*g[0]+cs*g[1]+y; M=MASA_IMPUSA.get(n,i['masa'])
        if e: exo[0]+=M
        else: tot[0]+=M; tot[1]+=M*gx; tot[2]+=M*gy
        n0[0]+=1
    for n in ('01_Baza','02_Coloana','08_Cutie_electronica','09_Acumulator'): put(n)
    for x in (-150,1050):
        for s in S: put('07_Roata',x,37.5,s*400)
    put('03_Furca',0,1100,0,th)
    Bx,By=250*math.cos(th),1100+250*math.sin(th); a=math.atan2(By-500,Bx-100)-math.pi/2
    put('04_Actuator_corp',100,500,0,a); put('05_Actuator_tija',Bx,By,0,a); put('06_Bolt_actuator',Bx,By,0,a)
    hx,hy=hip; tx,ty=750*math.cos(th),1100+750*math.sin(th)
    put('10_Centura_pelviana',hx,hy,e=True)
    for s,l in ((1,'dr'),(-1,'st')):
        A,B,o=qh,qk,s<0
        kx=hx-465.5*math.sin(A); ky=hy-465.5*math.cos(A); ax=kx-467.4*math.sin(B); ay=ky-467.4*math.cos(B)
        put('11_Coapsa_'+l,hx,hy,s*215,-A,e=True); put('12_Gamba_'+l,kx,ky,s*207,-B,e=True); put('13_Talpa_'+l,ax,ay,s*205,e=True)
        put('14_Motoreductor',hx,hy,s*231,0,o,True); put('14_Motoreductor',kx,ky,s*224,0,o,True)
        put('15_Chinga',tx,ty,236 if s>0 else -240,e=True)
    call(m,'ForceRebuild3',False)
    m.ShowNamedView2('*Isometric',7); call(m,'ViewZoomtofit2')
    p=os.path.join(D,nume+'.SLDASM'); m.SaveAs3(p,0,1); m.SaveAs3(os.path.join(D,nume+'.STEP'),0,1)
    r=dict(m_cadru=tot[0],xc=tot[1]/tot[0],yc=tot[2]/tot[0],m_exo=exo[0],n=n0[0]); print(nume,r,flush=True); return r
if __name__=='__main__':
    for t in ('Ansamblu_sezand.SLDASM','Ansamblu_in_picioare.SLDASM'): sw.CloseDoc(t)
    jf=os.path.join(D,'mase.json'); info=json.load(open(jf)) if os.path.exists(jf) else {}
    sel=sys.argv[1:] or list(parts)
    for n in parts:
        if any(n.startswith(k) for k in sel):
            info[n]=make(n); sw.CloseDoc(n+'.SLDPRT'); sw.CloseDoc(n)
    json.dump(info,open(jf,'w'),indent=1)
    if not sys.argv[1:] or 'asm' in sel:
        for n in parts: deschide(n)
        t=math.asin(250/750); x=750*math.cos(t)
        r={'sezand':asm('Ansamblu_sezand',-t,math.acos(-34.4/465.5),0,(x,507),info),
           'picioare':asm('Ansamblu_in_picioare',t,0,0,(x,1007),info)}
        json.dump(r,open(os.path.join(D,'ansamblu.json'),'w'),indent=1)
