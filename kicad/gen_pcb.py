"""Pas 1: plasare (python gen_pcb.py plasare) ; Pas 2: importa trasee + planuri GND (python gen_pcb.py final)."""
import pcbnew as k, json, re, os, sys, math
D=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(D,'placa_control.kicad_pcb')
FP=r"C:/Program Files/KiCad/10.0/share/kicad/footprints/"; mm=k.FromMM; OX,OY=50,40; BW,BH=120,92
P=lambda x,y:k.VECTOR2I(mm(OX+x),mm(OY+y))
POS={ # ref:(x,y,rot)
'J1':(6,9,270),'J8':(6,28,270),'J10':(6,46,270),
'F1':(18,9,0),'D1':(27,9,180),'C1':(37.5,8,270),'D2':(29.4,15.2,0),'C2':(44.5,18,270),
'U1':(33.5,26,180),'D3':(46,30,90),'L1':(37,44,0),'C3':(24.5,48,90),'C4':(30,57,90),'U2':(37,59,0),'C5':(45,57,90),'C6':(48,57,90),
'R1':(51,45,90),'D4':(51,49.5,90),
'U6':(20,21.7,0),'R9':(16,27,0),'R10':(20,31,0),'D5':(17.5,36,90),'Q1':(17,43,0),'R11':(17,47.5,0),'R12':(17,50.5,0),
'U3':(62,7.4,0),'R2':(49.5,11,90),'C9':(49.5,15,90),'C8':(49.5,7,90),'C7':(47,7,90),
'J9':(80,4,90),'SW1':(80,13,0),'SW2':(89.5,13,0),'R3':(74.5,31,90),
'U4':(95,25,0),'C10':(95,20.5,0),'R4':(88.5,29,90),'R5':(103.5,30,90),'D8':(104,23,0),'J2':(114,31,90),
'U5':(90,45,0),'R6':(82,38,90),'C11':(79.5,42,90),'C12':(82,42.5,90),'C13':(82.5,48,90),'C14':(89,54,0),'R7':(94,54,0),'R8':(94,57,0),'C15':(97.5,41,90),'J3':(114,58,90),
'BZ1':(64,42,0),'Q2':(64,50,0),'R13':(69,50,0),
'R14':(76,58,90),'D6':(76,62.5,90),'R15':(80,58,90),'D7':(80,62.5,90),
'J6':(10,84,0),'J7':(36,84,0),'J4':(62,84,0),'J5':(100,84,0),
'R16':(63,73,90),'R17':(68,73,90),'R18':(73,73,90),'R19':(76,73,90),'R20':(80,73,90),'C16':(83,73,90),'R21':(104,75,90),'C17':(101,75,90)}
for i,(x) in enumerate((9,19,36,43,50)):
    POS[f'R{27+i}']=(x,73,90); POS[f'R{22+i}']=(x+2.6,73,90); POS[f'C{18+i}']=(x+2.6,68.5,90)
def plasare():
    d=json.load(open(os.path.join(D,'nets.json'))); t=open(os.path.join(D,'placa_control.net'),encoding='utf8').read()
    root=re.search(r'\(uuid "([^"]+)"\)',open(os.path.join(D,'placa_control.kicad_sch'),encoding='utf8').read())[1]
    if os.path.exists(F): os.remove(F)
    b=k.NewBoard(F); ds=b.GetDesignSettings(); ds.SetCopperLayerCount(2)
    ds.m_TrackMinWidth=mm(.2); ds.m_MinClearance=mm(.2); ds.m_CopperEdgeClearance=mm(.4); ds.m_ViasMinSize=mm(.6); ds.m_MinThroughDrill=mm(.2)
    net={}
    for q in re.split(r'\(net\s',t[t.index('(nets'):])[1:]:
        n=re.search(r'\(name "([^"]*)"',q)[1]; ni=k.NETINFO_ITEM(b,n); b.Add(ni)
        for a,p in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"',q): net[a,p]=ni
    for r,(fp,val) in d['fps'].items():
        l,n=fp.split(':'); f=k.FootprintLoad(FP+l+'.pretty',n); assert f,fp
        f.SetFPID(k.LIB_ID(l,n)); f.SetReference(r); f.SetValue(val); f.SetPath(k.KIID_PATH(f'/{d["uid"][r]}'))
        if r=='F1':   # biblioteca KiCad nu contine modelul Fuse_1812; corp 1812 echivalent
            m=k.FP_3DMODEL(); m.m_Filename='${KICAD10_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_1812_4532Metric.step'; f.Models().clear(); f.Add3DModel(m)
        b.Add(f); x,y,a=POS[r]; f.SetPosition(P(x,y)); f.SetOrientationDegrees(a)
        for p in f.Pads():
            if (r,p.GetNumber()) in net: p.SetNet(net[r,p.GetNumber()])
            if (r in('U3','J9')) and p.GetNetname()=='GND': p.SetLocalZoneConnection(k.ZONE_CONNECTION_FULL)
        rf=f.Reference(); rf.SetTextSize(k.VECTOR2I(mm(.8),mm(.8))); rf.SetTextThickness(mm(.12))
    for i,(x,y) in enumerate(((3.5,21.1),(116.5,3.5),(3.5,60),(116.5,68))):
        f=k.FootprintLoad(FP+'MountingHole.pretty','MountingHole_3.2mm_M3'); f.SetReference(f'H{i+1}'); f.SetPosition(P(x,y)); f.Reference().SetVisible(False)
        f.SetAttributes(k.FP_EXCLUDE_FROM_BOM|k.FP_EXCLUDE_FROM_POS_FILES|k.FP_BOARD_ONLY); b.Add(f)
    s=k.PCB_SHAPE(b); s.SetShape(k.SHAPE_T_RECT); s.SetStart(P(0,0)); s.SetEnd(P(BW,BH)); s.SetLayer(k.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
    k.SaveBoard(F,b)
    # export pentru autorouter
    pads=[];keep=[]
    for f in b.GetFootprints():
        for p in f.Pads():
            c=p.GetPosition(); z=p.GetSize(); L=[int(p.IsOnLayer(k.F_Cu)),int(p.IsOnLayer(k.B_Cu))]
            if not any(L): L=[1,1] if p.GetDrillSize().x else L
            if not any(L): continue
            pads.append(dict(r=f.GetReference(),n=p.GetNumber(),x=c.x/1e6-OX,y=c.y/1e6-OY,w=z.x/1e6,h=z.y/1e6,a=p.GetOrientationDegrees(),L=L,net=p.GetNetname(),o=int(p.GetShape() in (k.PAD_SHAPE_CIRCLE,k.PAD_SHAPE_OVAL)),th=int(p.GetDrillSize().x>0)))
        for z in f.Zones():
            bb=z.GetBoundingBox(); keep.append([bb.GetLeft()/1e6-OX,bb.GetTop()/1e6-OY,bb.GetRight()/1e6-OX,bb.GetBottom()/1e6-OY])
    json.dump(dict(W=BW,H=BH,pads=pads,keep=keep),open(os.path.join(D,'rutare_in.json'),'w')); print(len(pads),'paduri',keep)
def inscriptii(b,TX):
    # aseaza referintele in spatii libere de pe serigrafie; altfel raman doar pe F.Fab
    def bx(o,m=.15): q=o.GetBoundingBox(); return [q.GetLeft()/1e6-m,q.GetTop()/1e6-m,q.GetRight()/1e6+m,q.GetBottom()/1e6+m]
    hit=lambda a,c:a[0]<c[2] and c[0]<a[2] and a[1]<c[3] and c[1]<a[3]
    fs=list(b.GetFootprints()); oc=[bx(p) for f in fs for p in f.Pads()]+[bx(g,.1) for f in fs for g in f.GraphicalItems() if g.GetLayer()==k.F_SilkS]
    oc=[o for o in oc]
    def liber(t): q=bx(t,.05); return q[0]>OX+.6 and q[1]>OY+.6 and q[2]<OX+BW-.6 and q[3]<OY+BH-.6 and not any(hit(q,o) for o in oc)
    for t in TX:
        p0=t.GetPosition()
        for d in sorted(((i*.5,j*.5) for i in range(-16,17) for j in range(-10,11)),key=lambda d:abs(d[0])+abs(d[1])):
            t.SetPosition(k.VECTOR2I(p0.x+mm(d[0]),p0.y+mm(d[1])))
            if liber(t): break
        else: print('text fara loc',t.GetText())
        oc.append(bx(t))
    nf=0
    for f in fs:
        if not f.GetReference()[0] in 'RCDLUQJFSB': continue
        t=f.Reference(); t.SetTextSize(k.VECTOR2I(mm(.8),mm(.8))); t.SetTextThickness(mm(.12)); t.SetKeepUpright(True)
        c=f.GetPosition(); q=f.GetBoundingBox(False); w,h=q.GetWidth()/2e6,q.GetHeight()/2e6; c=q.GetCenter(); ok=False
        for e in (.6,.9,1.3,1.8,2.4):
            for ang,dx,dy in ((0,0,-h-e),(0,0,h+e),(90,-w-e,0),(90,w+e,0),(0,w+e+.8,0),(0,-w-e-.8,0),(0,w,-h-e),(0,-w,-h-e),(0,w,h+e),(0,-w,h+e)):
                t.SetTextAngleDegrees(ang); t.SetPosition(k.VECTOR2I(c.x+mm(dx),c.y+mm(dy)))
                if liber(t): ok=True; break
            if ok: break
        if ok: oc.append(bx(t))
        else: t.SetLayer(k.F_Fab); nf+=1; t.SetPosition(c)
    print('referinte mutate pe F.Fab:',nf)
def final():
    b=k.LoadBoard(F); r=json.load(open(os.path.join(D,'rutare_out.json'))); N=b.GetNetsByName()
    for t in list(b.GetTracks()): b.Delete(t)
    for z in list(b.Zones()): b.Delete(z)
    for q in r['tracks']:
        t=k.PCB_TRACK(b); t.SetStart(P(q[0],q[1])); t.SetEnd(P(q[2],q[3])); t.SetLayer([k.F_Cu,k.B_Cu][q[4]]); t.SetWidth(mm(q[5])); t.SetNet(N[q[6]]); b.Add(t)
    for q in r['vias']:
        v=k.PCB_VIA(b); v.SetPosition(P(q[0],q[1])); v.SetWidth(mm(.7)); v.SetDrill(mm(.35)); v.SetNet(N[q[2]]); b.Add(v)
    for l in (k.F_Cu,k.B_Cu):
        z=k.ZONE(b); z.SetLayer(l); z.SetNet(N['GND']); o=z.Outline(); o.NewOutline()
        for x,y in ((.5,.5),(BW-.5,.5),(BW-.5,BH-.5),(.5,BH-.5)): o.Append(P(x,y))
        z.SetLocalClearance(mm(.25)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.5)); z.SetIslandRemovalMode(k.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
    TX=[]
    for tx,x,y,h in (('Placa de control MSB - v1.0',62,34,1.2),('24V IN',14.5,14,1),('E-STOP',6,37.3,1),('K1',6,55.4,1),('CAN',114,16,1),('CELULA',113,38,1),('LIMITATOARE',17,78,1),('BUTOANE',43,78,1),('DRIVER ACTUATOR',75,78,1),('POT',107,79,1)):
        t=k.PCB_TEXT(b); t.SetText(tx); t.SetPosition(P(x,y)); t.SetLayer(k.F_SilkS); t.SetTextSize(k.VECTOR2I(mm(h),mm(h))); t.SetTextThickness(mm(.15)); b.Add(t); TX.append(t)
    inscriptii(b,TX)
    k.ZONE_FILLER(b).Fill(b.Zones()); k.SaveBoard(F,b); print('trasee',len(r['tracks']),'vias',len(r['vias']))
{'plasare':plasare,'final':final}[sys.argv[1]]()
