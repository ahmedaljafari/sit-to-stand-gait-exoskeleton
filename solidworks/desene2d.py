"""Desene 2D SolidWorks (A3): python desene2d.py baza|coloana|furca|ansamblu"""
import sys,os,math,json,datetime,pythoncom,win32com.client as wc,win32com.client.dynamic as dy
from win32com.client import VARIANT
D=os.path.dirname(os.path.abspath(__file__)); O=os.path.join(D,'desene')
sw=dy.Dispatch(pythoncom.GetActiveObject('SldWorks.Application').QueryInterface(pythoncom.IID_IDispatch))
e=lambda:VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0); NUL=VARIANT(pythoncom.VT_DISPATCH,None); R8=lambda l:VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[float(v) for v in l])
def call(o,n,*a):
    v=getattr(o,n); return v if type(v).__name__=='CDispatch' else v(*a) if callable(v) else v
info=json.load(open(os.path.join(D,'mase.json')))
# vederi: (orientare, x, y pe coala [mm]); cote: (vedere, tip h/v, p1, p2 in mm model, deplasare text [mm coala]); d: (vedere, centru, raza, deplasare)
K={
 'baza':dict(f='01_Baza.SLDPRT',t='BAZA',m='S235JR',s=(1,8),v=[('*Top',120,190),('*Front',120,95),('*Right',290,95),('*Isometric',315,215)],
   c=[(0,'h',(-190,150,420),(1090,150,420),(0,-12)),(0,'h',(-190,150,-380),(-130,150,-380),(0,16)),(0,'h',(-130,150,-380),(-40,150,-380),(0,16)),(0,'h',(-40,150,-380),(40,150,-380),(0,16)),(0,'v',(1090,150,420),(1090,150,-420),(20,0)),(0,'v',(1090,150,380),(1090,150,-380),(10,0)),(1,'v',(1090,90,420),(1090,150,420),(14,0)),(2,'h',(1090,90,420),(1090,90,380),(0,-12))],d=[],
   n=['Profile: 60x40x3 (longeroane), 80x60x4 (traversa coloanei), 40x40x3 (traversa spate), EN 10219','Diafragme interioare 78x58x6 sub peretii laterali ai coloanei']),
 'coloana':dict(f='02_Coloana.SLDPRT',t='COLOANA',m='S235JR',s=(1,6),v=[('*Front',110,150),('*Right',215,150),('*Isometric',320,205)],
   c=[(0,'v',(-40,150,30),(-40,1200,30),(-24,0)),(0,'v',(-40,150,30),(130,440,38),(34,0)),(0,'v',(130,440,38),(130,560,38),(22,0)),(0,'h',(-40,1200,30),(40,1200,30),(0,14)),(0,'h',(-40,440,38),(130,440,38),(0,-14)),(0,'v',(-40,150,30),(0,1100,60,6),(-12,0)),(0,'v',(130,560,38),(100,500,38,6),(10,0)),(0,'h',(130,560,38),(100,500,38,6),(0,16)),(1,'h',(40,1200,30),(40,1200,-30),(0,14)),(1,'h',(130,440,38),(130,440,-38),(0,-14))],
   d=[(0,(100,500,38),6,(26,-20)),(0,(0,1100,60),6,(24,14))],n=['Teava 80x60x4; la actuator, cate doua urechi de 8 mm pe fiecare parte','Bolt articulatie M12, gr. 10.9, strapuns, la 950 mm de baza coloanei','Gaura actuator: x = 100 mm fata de axa, la 350 mm de baza coloanei']),
 'furca':dict(f='03_Furca.SLDPRT',t='FURCA (varianta intarita)',m='S235JR',s=(1,6),v=[('*Top',113,195),('*Front',113,95),('*Right',280,95),('*Isometric',315,215)],
   c=[(0,'h',(-30,30,-50),(770,80,-305),(0,20)),(0,'v',(770,80,305),(770,80,-305),(18,0)),(0,'h',(225,85,-305),(355,85,-305),(0,9)),(1,'v',(770,30,305),(770,80,305),(14,0)),(1,'h',(0,0,50,6.05),(250,0,55,6.05),(0,-14)),(1,'v',(-30,-30,50),(-30,30,50),(-9,0)),(2,'h',(285,30,50),(285,30,-50),(0,-22))],
   d=[(1,(0,0,50),6.05,(8,22)),(1,(250,0,55),6.05,(-14,22))],n=['Distante: articulatie P - bolt actuator 250 mm; P - prindere ham 750 mm','Brate 50x30x3; traversa 50x50x4; placi 60x8; intarituri 130x90x5','La boltul actuatorului: bucsa D50x5 si urechi interioare de 8 mm']),
 'ansamblu':dict(f='Ansamblu_in_picioare.SLDASM',t='SISTEM KINETOTERAPEUTIC - ANSAMBLU',m='vezi tabelul',s=(1,12),masa=(lambda a:a['m_cadru']+a['m_exo'])(json.load(open(os.path.join(D,'ansamblu.json')))['picioare']),iz=.55,v=[('*Front',105,196),('*Right',208,196),('*Top',105,72),('*Isometric',335,106)],bom=(262,284),pz=0,np=(177,100),comp=True,
   c=[(2,'h',(-190,150,420),(1090,150,420),(0,-8)),(0,'v',(-190,90,420),(-40,1200,30),(-6,0)),(2,'v',(1090,150,420),(1090,150,-420),(12,0))],d=[],
   n=['Inaltime prindere ham: 850-1350 mm','Cursa actuator: 200 mm (162,5 utili)','Sarcina maxima: 120 kg','Pozitia desenata: in picioare']),
}
def desen(k):
    q=K[k]; tpl=r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2026\templates\Drawing.DRWDOT'; pf=os.path.join(D,q['f']); sw.OpenDoc6(pf,1 if pf.endswith('PRT') else 2,1,'',e(),e())
    m=sw.NewDocument(tpl,12,.42,.297); sh=call(m,'GetCurrentSheet'); sh.SetProperties2(12,12,q['s'][0],q['s'][1],True,.42,.297,True)
    P=call(sh,'GetProperties2'); 
    V=[]
    for o,x,y in q['v']:
        v=m.CreateDrawViewFromModelView3(pf,o,x/1000,y/1000,0); 
        if v is None: print('vedere esuata',o); continue
        v.ScaleDecimal=q['s'][0]/q['s'][1]*(q.get('iz',.75) if 'Iso' in o else 1); v.SetDisplayMode3(False,3 if 'Iso' in o else 2,False,True); V.append(v)
    call(m,'ForceRebuild3',False); mu=call(sw,'GetMathUtility'); mu._FlagAsMethod('CreatePoint')
    for i in range(0): pass
    MT,PC,CC={},{},{}                # memorare: transformari, varfuri, cercuri (apelurile COM sunt lente)
    def pr(v,p):
        k=id(v); A=MT.get(k) or MT.setdefault(k,call(v,'ModelToViewTransform').ArrayData)
        return [A[12]*sum(p[i]/1000*A[3*i+j] for i in range(3))+A[9+j] for j in range(3)]
    ent=[]
    if q.get('comp'):
        A=lambda v,t:[x for x in (v.GetVisibleEntities2(NUL,t) or []) if call(call(x,'GetComponent'),'Name2').split('/')[-1][:3] in('01_','02_')]
        for v in V: ent.append((v,A(v,2) if 'v' and v is not V[-1] else [],[]))
    else:
     for v in V: ent.append((v,[x for x in (v.GetVisibleEntities2(NUL,2) or [])],[x for x in (v.GetVisibleEntities2(NUL,1) or [])]))
    def varf(iv,p):
        if len(p)==4: return cerc(iv,p[:3],p[3])
        v,vs,_=ent[iv]; t=pr(v,p); b=None; X0,Y0=q['v'][iv][1:]   # GetPoint include pozitia vederii
        if iv not in PC: PC[iv]=[(x,[c*1000 for c in call(x,'GetPoint')]) for x in vs]
        for x,c in PC[iv]:
            g=pr(v,[c[0]-X0,c[1]-Y0,c[2]]); d=math.hypot(g[0]-t[0],g[1]-t[1])
            if b is None or d<b[0]: b=(d,x,g)
        return b
    def cerc(iv,cc,rz):
        v,_,es=ent[iv]; t=pr(v,cc); b=None; X0,Y0=q['v'][iv][1:]
        if iv not in CC: CC[iv]=[(x,cu.CircleParams) for x in es for cu in [call(x,'GetCurve')] if call(cu,'IsCircle')]
        for x,cp in CC[iv]:
            g=pr(v,[c*1000 for c in cp[:3]]); d=math.hypot(g[0]-t[0],g[1]-t[1])+abs(cp[6]*1000-rz)/1000
            if b is None or d<b[0]: b=(d,x,g)
        return b or (9,None,(0,0))
    def prec(g):
        w=call(g,'GetDimension2',0).SystemValue*1000; z=0 if abs(w-round(w))<.01 else 1
        try: g.SetPrecision3(z,z,z,z)
        except Exception as x: print('precizie',x)
        return round(w,2)
    ok=0
    for iv,tip,p1,p2,(dx,dy_) in q['c']:
        a,b=varf(iv,p1),varf(iv,p2)
        if max(a[0],b[0])>4e-4: print('varf departat',iv,p1,p2,round(a[0]*1000,2),round(b[0]*1000,2)); continue
        m.ClearSelection2(True); v=ent[iv][0]; sd=call(call(m,'SelectionManager'),'CreateSelectData'); sd.View=v
        s1=a[1].Select4(False,sd); s2=b[1].Select4(True,sd)
        x=(a[2][0]+b[2][0])/2; y=(a[2][1]+b[2][1])/2
        if tip=='h': y=(max if dy_>0 else min)(a[2][1],b[2][1])+dy_/1000
        else: x=(max if dx>0 else min)(a[2][0],b[2][0])+dx/1000
        g=(m.AddHorizontalDimension2 if tip=='h' else m.AddVerticalDimension2)(x,y,0)
        if g is None: print('cota esuata',iv,p1,p2,s1,s2)
        else: ok+=1; print('cota',tip,prec(g))
    for iv,cc,r,(dx,dy_) in q['d']:
        v=ent[iv][0]; t=pr(v,cc); b=cerc(iv,cc,r)
        if b is None or b[0]>4e-4: print('cerc lipsa',iv,cc,r,b and b[0]); continue
        m.ClearSelection2(True); sd=call(call(m,'SelectionManager'),'CreateSelectData'); sd.View=v; b[1].Select4(False,sd)
        g=m.AddDiameterDimension2(t[0]+dx/1000,t[1]+dy_/1000,0); ok+=g is not None; print('diametru',None if g is None else prec(g))
    if 'bom' in q: tabel(m,V,q)
    m.ClearSelection2(True); m.EditSheet() if callable(m.EditSheet) else None
    cadru(m,q,k); return m,V,ok
def tabel(m,V,q):
    v=V[0]; T=r'C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\lang\english\bom-standard.sldbomtbt'
    t=v.InsertBomTable4(False,q['bom'][0]/1000,q['bom'][1]/1000,1,1,'',T,False,0,False); print('tabel',t)
    if t is not None:
        t=dy.Dispatch(t); n=call(t,'RowCount'); 
        U=dict(zip('01 02 03 04 05 06 07 08 09 10 11 12 13 14 15'.split(),['profil S235','profil S235','profil, tablă','corp, 24 V, 6 kN','tijă Ø20','M12, gr. 10.9','Ø75, cu frână','placa de control','LiFePO4 24 V','tablă aluminiu','aluminiu','aluminiu','aluminiu','60 / 45 N·m','chingă ham']))
        idt=t._oleobj_.GetIDsOfNames('Text')
        def pune(i,c,x): t._oleobj_.Invoke(idt,0,pythoncom.DISPATCH_PROPERTYPUT,0,i,c,x)
        try:
            for c,x in enumerate(('Poz.','Denumire','Caracteristici','Buc.')): pune(0,c,x)
            for i in range(1,n): pune(i,2,U[t.Text(i,1)[:2]])
        except Exception as x: print('text tabel',x)
        for i in range(n): t.SetRowHeight(i,.0058,0)
        for c,w in enumerate((.018,.07,.04,.016)): t.SetColumnWidth(c,w,0)
        print('randuri',n,[[t.Text(i,c) for c in range(4)] for i in range(n)])
    call(m,'ClearSelection2',True); m.Extension.SelectByID2(call(V[q['pz']],'GetName2'),'DRAWINGVIEW',0,0,0,False,0,NUL,0)
    try: b=m.AutoBalloon3(1,True,1,2,0,'',1,'','-None-'); print('pozitii',None if b is None else len(b))
    except Exception as x: print('pozitii',x)
def pdf(m,f):
    x=sw.GetExportFileData(1); x.ViewPdfAfterSaving=False; a,b=e(),e(); return m.Extension.SaveAs(f,0,1,x,a,b),a.value
def cadru(m,q,k):
    P=call(call(m,'GetCurrentSheet'),'GetProperties2'); q['k']=P[3]/P[2]; print('scara foii 1:',q['k'])   # schita foii se deseneaza la scara foii
    sm=m.SketchManager; sm.AddToDB=True; sm.DisplayWhenAdded=False
    def L(x0,y0,x1,y1): z=q['k']/1000; sm.CreateLine(x0*z,y0*z,0,x1*z,y1*z,0)
    for a in((20,10,410,10),(410,10,410,287),(410,287,20,287),(20,287,20,10),(230,10,230,52),(230,52,410,52),(230,38,410,38),(230,24,410,24),(320,10,320,38),(365,10,365,24)): L(*a)
    sm.AddToDB=False; sm.DisplayWhenAdded=True
    def T(x,y,s,h=3.2):
        n=m.InsertNote(s); a=call(n,'GetAnnotation'); a.SetPosition2(x/1000,y/1000,0); tf=call(a,'GetTextFormat',0); tf.CharHeight=h/1000; tf.TypeFaceName='Arial'; a.SetTextFormat(0,False,tf)
    M=q.get('masa') or info[q['f'][:-7]]['masa']
    T(233,49.5,q['t'],5); T(233,34.5,'Desenat: Osama M. I. Ahmed, Stefan Roșca'); T(323,34.5,'UTCN - ARMM, MSB, tema nr. 4'); T(233,20.5,'Material: '+q['m']); T(323,20.5,'Scara %d:%d'%q['s']); T(368,20.5,'Masa: %.1f kg'%M)
    N=['Cote in mm. Tolerante generale ISO 2768-mK.']+(['Suduri in colt a3, continue, daca nu se indica altfel.','Muchii debavurate; vopsire in camp electrostatic.'] if 'PRT' in q['f'] else [])+q['n']
    T(*q.get('np',(24,46)),'\n'.join(N),2.8)
if __name__=='__main__':
    for k in sys.argv[1:]:
        n=os.path.join(O,('Executie_'+k) if k!='ansamblu' else 'Ansamblu_general'); sw.CloseDoc(os.path.basename(n)+' - Sheet1'); sw.CloseDoc(os.path.basename(n)+'.SLDDRW')
        for x in('.SLDDRW','.PDF'):
            if os.path.exists(n+x): os.remove(n+x)
        import time; t0=time.time(); m,V,ok=desen(k); print('timp',round(time.time()-t0)); call(m,'ForceRebuild3',False); call(m,'ViewZoomtofit2'); print(k,'cote',ok); m.SaveAs3(n+'.SLDDRW',0,1); print('pdf',pdf(m,n+'.PDF'),os.path.exists(n+'.PDF')); sw.CloseDoc(call(m,'GetTitle'))
