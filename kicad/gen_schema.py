"""Genereaza schema KiCad a placii de control si netlista asteptata (nets.json)."""
import re,os,json,uuid,math,time
from trasare import *
LIB=r"C:/Program Files/KiCad/10.0/share/kicad/symbols/"
D=os.path.dirname(os.path.abspath(__file__)); N='placa_control'
U=lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL,N+s)); ROOT=U('root')
cache={}; txt={}
def block(t,i):
    d=0;q=False;k=i
    while 1:
        c=t[k]
        if c=='"' and t[k-1]!='\\': q=not q
        if not q:
            d+=(c=='(')-(c==')')
            if d==0: return t[i:k+1]
        k+=1
def sym(lid):
    if lid in cache: return cache[lid]
    l,n=lid.split(':')
    t=txt.setdefault(l,open(LIB+l+'.kicad_sym',encoding='utf8').read())
    b=block(t,t.index(f'(symbol "{n}"')); e=re.search(r'\(extends "([^"]+)"\)',b)
    if e:
        base=e.group(1); p=block(t,t.index(f'(symbol "{base}"'))
        p=p.replace(f'(symbol "{base}"',f'(symbol "{n}"',1).replace(f'(symbol "{base}_',f'(symbol "{n}_')
        for m in re.finditer(r'\(property "([^"]+)" "([^"]*)"',b):
            full=block(b,m.start()); j=p.find(f'(property "{m[1]}"')
            if j>=0: p=p.replace(block(p,j),full,1)
            else: k=p.index(f'(symbol "{n}_'); p=p[:k]+full+'\n'+p[k:]
        b=p
    pins=[]
    for m in re.finditer(r'\(pin (\w+) \w+\s',b):
        q=block(b,m.start()); a=re.search(r'\(at ([-\d.]+) ([-\d.]+) (\d+)\)',q)
        pins.append((re.search(r'\(number "([^"]*)"',q)[1],m[1],float(a[1]),float(a[2]),int(a[3])))
    props={m[1]:(m[2],float(m[3]),float(m[4])) for m in re.finditer(r'\(property "([^"]+)" "([^"]*)"\s*\(at ([-\d.]+) ([-\d.]+)',b)}
    cache[lid]=(b.replace(f'(symbol "{n}"',f'(symbol "{lid}"',1),pins,props); return cache[lid]
out=[];wires=[];corpuri=[];texte=[];term=[];etic=[];OX=OY=0.0
def bloc(dx,dy):   # deplasarea blocului curent (multipli de 1,27 mm)
    global OX,OY; OX,OY=dx*1.27,dy*1.27
pinpt={};nets={};todo=[];npw=[0];fps={}
r2=lambda v: round(v,3)+0.0
def tr(px,py,X,Y,a,mir):
    if mir: px=-px
    c,s=round(math.cos(math.radians(a))),round(math.sin(math.radians(a)))
    return r2(X+px*c-py*s),r2(Y-(px*s+py*c))
def geometrie(b,pins,X,Y,a,mir,lid):
    if lid.startswith('power:'): 
        q=[tr(x,y,X,Y,a,mir) for x,y in((-1.27,2.54),(1.27,-2.54) if 'GND' in lid else (1.27,0))]
        if 'GND' in lid: q=[tr(x,y,X,Y,a,mir) for x,y in((-1.27,0),(1.27,-2.54))]
        texte.append((min(q[0][0],q[1][0]),min(q[0][1],q[1][1]),max(q[0][0],q[1][0]),max(q[0][1],q[1][1]))); return
    P=[]
    for m in re.finditer(r'\((?:start|end|mid|xy|center) ([-\d.]+) ([-\d.]+)\)',b): P.append((float(m[1]),float(m[2])))
    for m in re.finditer(r'\(center ([-\d.]+) ([-\d.]+)\)\s*\(radius ([\d.]+)\)',b): x,y,q=map(float,m.groups()); P+=[(x-q,y-q),(x+q,y+q)]
    xs,ys=[p[0] for p in P],[p[1] for p in P]; A,B=tr(min(xs),min(ys),X,Y,a,mir),tr(max(xs),max(ys),X,Y,a,mir); corpuri.append((*A,*B))
    for n,ty,px,py,ang in pins:   # tija pinului
        c,s_=round(math.cos(math.radians(ang))),round(math.sin(math.radians(ang)))
        corpuri.append((*tr(px,py,X,Y,a,mir),*tr(px+1.27*c,py+1.27*s_,X,Y,a,mir)))
def inst(lid,ref,val,X,Y,a,mir,fp,rp,vp,hide=False,just=''):
    b,pins,_=sym(lid); X,Y=r2(X+OX),r2(Y+OY); rp=(rp[0]+OX,rp[1]+OY); vp=(vp[0]+OX,vp[1]+OY)
    geometrie(b,pins,X,Y,a,mir,lid)
    for tx,p in ((ref,rp),(val,vp)):
        if (tx is ref and hide) or tx=='PWR_FLAG': continue
        l=len(tx)*1.15; x0=p[0]-(l/2 if not just else l if 'right' in just else 0); texte.append((x0,p[1]-1,x0+l,p[1]+1))
    pr=lambda k,v,p,h:f'(property "{k}" "{v}" (at {r2(p[0])} {r2(p[1])} {90 if a in(90,270) else 0}) (effects (font (size 1.27 1.27)){just}{" (hide yes)" if h else ""}))'
    out.append(f'(symbol (lib_id "{lid}") (at {X} {Y} {a}){" (mirror y)" if mir else ""} (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{U(ref)}")'
      +pr('Reference',ref,rp,hide)+pr('Value',val,vp,val=='PWR_FLAG')+pr('Footprint',fp,(X,Y),True)
      +f'(instances (project "{N}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')
def wire(*p):
    for a,b in zip(p,p[1:]):
        a=(r2(a[0]+OX),r2(a[1]+OY));b=(r2(b[0]+OX),r2(b[1]+OY))
        if a==b: continue
        assert a[0]==b[0] or a[1]==b[1],(a,b); wires.append((a,b))
def label(x,y,n,ang=0): etic.append((r2(x+OX),r2(y+OY),n))
def eticheta(x,y,n,ang=0): out.append(f'(label "{n}" (at {r2(x)} {r2(y)} {ang}) (effects (font (size 1.27 1.27)) (justify {"right" if ang in(180,270) else "left"} bottom)) (uuid "{U(f"l{x}{y}{n}")}"))')
PW={'GND'}; ALIM={'+24V','+5V','+3V3'}   # doar masa ramane simbol; alimentarile sunt fire
def pwr(n,x,y,a=0):
    npw[0]+=1; o={0:(0,-1),180:(0,1),90:(-1,0),270:(1,0)}[a]; k=-1 if n=='GND' else 1; d=5.6 if a in(90,270) else 3.81
    inst('power:'+n,f'#PWR{npw[0]:03d}',n,x,y,a,False,'',(x,y),(x+o[0]*d*k,y+o[1]*d*k),True)
def flag(x,y,a=0): npw[0]+=1; inst('power:PWR_FLAG',f'#FLG{npw[0]:03d}','PWR_FLAG',x,y,a,False,'',(x,y),(x,y-4.5 if a==0 else y+4.5),True)
def put(ref,lid,val,X,Y,fp,net,a=0,mir=False,man=()):
    """net: {pin: retea}; man = pini legati manual prin fire"""
    b,pins,pr=sym(lid); two=len(pins)==2 and lid.split(':')[1] not in('Buzzer','Screw_Terminal_01x02')
    if two:
        vert=pins[0][2]==0 and a in(0,180) or pins[0][2]!=0 and a in(90,270)
        rp,vp=((X+2.54,Y-1.27),(X+2.54,Y+1.27)) if vert else ((X,Y-2.8),(X,Y+3))
    else:
        rp=tr(pr['Reference'][1],pr['Reference'][2],X,Y,a,mir); vp=tr(pr['Value'][1],pr['Value'][2],X,Y,a,mir)
        if 'Terminal' in lid or 'Conn' in lid: ys=[tr(0,p[3],X,Y,0,0)[1] for p in pins]; rp=(X,min(ys)-4.6); vp=(X,min(ys)-2.6 if 0 else max(ys)+3.6)
    j=''
    if two and vert: j=' (justify right)' if a in(90,180) else ' (justify left)'
    if lid.startswith('Transistor'): rp,vp,j=(X+6.35,Y-1.27),(X+6.35,Y+1.27),' (justify left)'
    if ref in('U1','U2'): vp=(X,Y-9.5); rp=(X,Y-7)
    if ref=='U3': vp=(X-12,Y-36.5); rp=(X-12,Y-39)
    if ref=='D8': rp=(X-11,Y-1.27); vp=(X-11,Y+1.27)
    if ref=='BZ1': rp=(X+9,Y-1.27); vp=(X+9,Y+1.27)
    inst(lid,ref,val,X,Y,a,mir,fp,rp,vp,just=j); fps[ref]=(fp,val)
    if two and vert and a in(90,270):   # textul ramane orizontal
        out[-1]=out[-1].replace(' 90) (effects',' 90) (effects')
    for n,ty,px,py,ang in pins:
        P=tr(px,py,X,Y,a,mir); lst=n.strip('[]').split(',')
        dx,dy=-round(math.cos(math.radians(ang))),-round(math.sin(math.radians(ang)))
        q=tr(px+dx,py+dy,X,Y,a,mir); dr=(round(q[0]-P[0]),round(q[1]-P[1]))
        PS=(r2(P[0]+OX),r2(P[1]+OY))
        for k in lst: pinpt[f'{ref}.{k}']=PS
        w=net.get(n) or net.get(lst[0])
        if w is None:
            if ty!='no_connect': out.append(f'(no_connect (at {PS[0]} {PS[1]}) (uuid "{U("nc"+ref+n)}"))')
            continue
        for k in lst: nets.setdefault(w,[]).append(f'{ref}.{k}')
        if n in man: continue
        E=(P[0]+2.54*dr[0],P[1]+2.54*dr[1]); wire(P,E)
        if w in PW:
            up={(0,-1):0,(0,1):180,(-1,0):90,(1,0):270}[dr]; pwr(w,*E,(up+180)%360 if w=='GND' else up)
        else: term.append((r2(E[0]+OX),r2(E[1]+OY),w))
def V(ref,lid,val,x,ytop,fp,n1,n2,man=(),flip=False):   # componenta verticala, pinul 1 sus
    h=sym(lid)[1][0][2]!=0; a=(270 if h else 0); a=(a+180)%360 if flip else a
    put(ref,lid,val,x,ytop+3.81,fp,{'1':n1,'2':n2},a,man=man)
def H(ref,lid,val,x,y,fp,n1,n2,man=(),flip=False):      # orizontala, pinul 1 in stanga
    h=sym(lid)[1][0][2]!=0; a=(0 if h else 90); a=(a+180)%360 if flip else a
    put(ref,lid,val,x,y,fp,{'1':n1,'2':n2},a,man=man)
def titlu(t,x0,y0,x1,y1):
    x0,x1,y0,y1=r2(x0+OX),r2(x1+OX),r2(y0+OY),r2(y1+OY); texte.append((x0+1,y0+2,x0+3+len(t)*1.8,y0+6))
    out.append(f'(rectangle (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid "{U("r"+t)}"))')
    out.append(f'(text "{t}" (exclude_from_sim no) (at {x0+2} {y0+4} 0) (effects (font (size 2 2) bold) (justify left)) (uuid "{U("t"+t)}"))')
R,C,CP='Device:R','Device:C','Device:C_Polarized'
r08='Resistor_SMD:R_0805_2012Metric';c08='Capacitor_SMD:C_0805_2012Metric';led='LED_SMD:LED_0805_2012Metric'
T=lambda n:f'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-{n}-5.08_1x0{n}_P5.08mm_Horizontal'
ST=lambda n:f'Connector:Screw_Terminal_01x0{n}'
G='GND'
# ---------- 1. Alimentare
bloc(0, 0)
titlu('1. Alimentare 24 V / 5 V / 3,3 V',12.7,25.4,223,80); y=50.8
put('J1',ST(2),'24V IN',25.4,y,T(2),{'1':'24V_IN','2':G},mir=True,man=('1','2')); wire((30.48,y+2.54),(33.02,y+2.54),(33.02,y+7.62)); pwr(G,33.02,y+7.62)
H('F1','Device:Fuse','2A',40.64,y,'Fuse:Fuse_1812_4532Metric','24V_IN','24V_F',('1','2'))
H('D1','Diode:SS34','SS34',54.61,y,'Diode_SMD:D_SMA','+24V','24V_F',('1','2'),flip=True)
wire((30.48,y),(36.83,y)); wire((44.45,y),(50.8,y)); label(31.75,y,'24V_IN'); label(45.72,y,'24V_F')
wire((58.42,y),(101.6,y)); wire((60.96,y),(60.96,y-5.08)); pwr('+24V',60.96,y-5.08); wire((66.04,y),(66.04,y-3.81)); flag(66.04,y-3.81)
V('C1',CP,'100uF 50V',66.04,y,'Capacitor_SMD:CP_Elec_8x10','+24V',G,('1',))
V('D2','Device:D_TVS','SMBJ28A',80.01,y,'Diode_SMD:D_SMB','+24V',G,('1',))
V('C2',C,'100nF',93.98,y,c08,'+24V',G,('1',))
put('U1','Regulator_Switching:LM2596S-5','LM2596S-5',114.3,y+2.54,'Package_TO_SOT_SMD:TO-263-5_TabPin3',{'1':'+24V','2':'SW','3':G,'4':'+5V','5':G},man=('1','2','4','5'))
wire((101.6,y+5.08),(101.6,y+12.7)); pwr(G,101.6,y+12.7)
y2=y+5.08; wire((127.0,y2),(140.97,y2)); label(128.27,y2,'SW')
V('D3','Diode:SS34','SS34',134.62,y2,'Diode_SMD:D_SMA','SW',G,('1',))
H('L1','Device:L','68uH',144.78,y2,'Inductor_SMD:L_Bourns_SRR1260','SW','+5V',('1','2'))
wire((148.59,y2),(172.72,y2)); wire((127.0,y),(154.94,y),(154.94,y2)); wire((162.56,y2),(162.56,y-2.54)); pwr('+5V',162.56,y-2.54); wire((170.18,y2),(170.18,y)); flag(170.18,y)
V('C3',CP,'220uF 16V',152.4,y2,'Capacitor_SMD:CP_Elec_8x10','+5V',G,('1',)); V('C4',C,'10uF',167.64,y2,c08,'+5V',G,('1',))
put('U2','Regulator_Linear:AMS1117-3.3','AMS1117-3.3',180.34,y2,'Package_TO_SOT_SMD:SOT-223-3_TabPin2',{'1':G,'2':'+3V3','3':'+5V'},man=('2','3'))
wire((187.96,y2),(213.36,y2)); wire((193.04,y2),(193.04,y-2.54)); pwr('+3V3',193.04,y-2.54)
V('C5',C,'22uF',193.04,y2,c08,'+3V3',G,('1',)); V('C6',C,'100nF',203.2,y2,c08,'+3V3',G,('1',))
V('R1',R,'1k',213.36,y2,r08,'+3V3','LED_P',('1','2')); wire((213.36,y2+7.62),(213.36,y2+11.43)); V('D4','Device:LED','VERDE',213.36,y2+11.43,led,G,'LED_P',('2',),flip=True)
flag(25.4,71.12); wire((25.4,71.12),(25.4,73.66)); pwr(G,25.4,73.66)
# ---------- 2. CAN
bloc(340,15)
titlu('2. CAN catre driverele exoscheletului',12.7,81,135,132)
put('U4','Interface_CAN_LIN:SN65HVD230','SN65HVD230',60.96,109.22,'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',{'1':'CAN_TX','2':G,'3':'+3V3','4':'CAN_RX','6':'CANL','7':'CANH','8':'CAN_RS'},man=('6','7'))
put('J2',ST(3),'CAN',124.46,111.76,T(3),{'1':'CANH','2':'CANL','3':G},man=('1','2'))
wire((71.12,109.22),(119.38,109.22)); wire((71.12,111.76),(119.38,111.76)); label(73.66,109.22,'CANH'); label(73.66,111.76,'CANL')
V('R4',R,'10k',27.94,109.22,r08,'CAN_RS',G); V('C10',C,'100nF',40.64,95.25,c08,'+3V3',G)
V('R5',R,'120',88.9,116.84,r08,'CANH','CANL',('1','2')); wire((88.9,116.84),(88.9,109.22)); wire((88.9,124.46),(96.52,124.46),(96.52,111.76))
put('D8','Power_Protection:NUP2105L','NUP2105L',106.68,96.52,'Package_TO_SOT_SMD:SOT-23',{'1':'CANH','2':'CANL','3':G},a=180,man=('1','2','3'))
wire((104.14,101.6),(104.14,111.76)); wire((109.22,101.6),(109.22,109.22)); wire((106.68,91.44),(114.3,91.44),(114.3,93.98)); pwr(G,114.3,93.98)
# ---------- 3. Celula de sarcina
bloc(340,24)
titlu('3. Celula de sarcina (greutatea sustinuta)',12.7,135,135,203)
put('U5','Analog_ADC:HX711','HX711',55.88,170.18,'Package_SO:SOIC-16_3.9x9.9mm_P1.27mm',{'1':'AVDD','3':'AVDD','4':G,'5':G,'6':'VBG','7':'INA_N','8':'INA_P','9':G,'10':G,'11':'HX_SCK','12':'HX_DT','14':G,'15':'+3V3','16':'+3V3'})
put('J3',ST(4),'CELULA E+ A- A+ E-',124.46,152.4,T(4),{'1':'AVDD','2':'CELL_N','3':'CELL_P','4':G})
H('R7',R,'100',104.14,167.64,r08,'CELL_P','INA_P'); H('R8',R,'100',104.14,177.8,r08,'CELL_N','INA_N')
V('C14',C,'100nF',86.36,182.88,c08,'INA_P','INA_N'); V('C13',C,'100nF',22.86,182.88,c08,'VBG',G)
H('R6',R,'10',88.9,147.32,r08,'+3V3','AVDD',('2',)); wire((92.71,147.32),(104.14,147.32)); label(97.79,147.32,'AVDD'); flag(104.14,147.32)
V('C11',C,'10uF',101.6,187.96,c08,'AVDD',G); V('C12',C,'100nF',111.76,187.96,c08,'AVDD',G); V('C15',C,'100nF',121.92,187.96,c08,'+3V3',G)
# ---------- 4. Microcontroler
bloc(-110,47)
titlu('4. Microcontroler',223,25.4,405,130)
io={'2':'+3V3','3':'EN','4':'LIM_SUS','5':'LIM_JOS','6':'ACT_IS','7':'ACT_POZ','8':'BTN_SUS','9':'BTN_JOS','10':'PWM','11':'DIR','12':'DRV_EN','13':'LED_R','16':'BUZ','25':'IO0','26':'LED_G','27':'CAN_RX','28':'CAN_TX','30':'HX_SCK','31':'HX_DT','33':'ESTOP_N','34':'RX','35':'TX','36':'K_EN','37':'BTN_MOD','[1,15,38,39]':G}
put('U3','RF_Module:ESP32-WROOM-32E','ESP32-WROOM-32E',345.44,78.74,'RF_Module:ESP32-WROOM-32E',io)
V('R2',R,'10k',241.3,43.18,r08,'+3V3','EN',('2',)); wire((241.3,50.8),(261.62,50.8)); label(251.46,50.8,'EN')
V('C9',C,'1uF',241.3,50.8,c08,'EN',G,('1',)); V('SW1','Switch:SW_Push','RESET',261.62,52.07,'Button_Switch_SMD:SW_SPST_TL3342','EN',G,('1',))
V('R3',R,'10k',241.3,81.28,r08,'+3V3','IO0',('2',)); wire((241.3,88.9),(261.62,88.9)); label(251.46,88.9,'IO0')
V('SW2','Switch:SW_Push','BOOT',261.62,90.17,'Button_Switch_SMD:SW_SPST_TL3342','IO0',G,('1',))
V('C7',C,'10uF',284.48,43.18,c08,'+3V3',G); V('C8',C,'100nF',297.18,43.18,c08,'+3V3',G)
put('J9','Connector_Generic:Conn_01x06','PROG 3V3 GND TX RX EN IO0',294.64,88.9,'Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical',{'1':'+3V3','2':G,'3':'TX','4':'RX','5':'EN','6':'IO0'})
# ---------- 5. Oprire de urgenta
bloc(163,15)
titlu('5. Oprire de urgenta si contactor motoare',138,81,220,203)
put('J8',ST(2),'E-STOP NC',208.28,93.98,T(2),{'1':'+24V','2':'ESTOP_24V'})
put('J10',ST(2),'BOBINA K1',208.28,109.22,T(2),{'1':'ESTOP_24V','2':'BOB_N'})
V('D5','Diode:SS34','SS34',152.4,104.14,'Diode_SMD:D_SMA','ESTOP_24V','BOB_N',('2',)); wire((152.4,111.76),(152.4,119.38)); label(152.4,116.84,'BOB_N')
put('Q1','Transistor_FET:Q_NMOS_GSD','IRLML0060',149.86,124.46,'Package_TO_SOT_SMD:SOT-23',{'1':'K_G','2':G,'3':'BOB_N'},man=('3',))
H('R11',R,'100',177.8,124.46,r08,'K_EN','K_G'); V('R12',R,'10k',205.74,119.38,r08,'K_G',G)
put('U6','Isolator:PC817','PC817',180.34,157.48,'Package_DIP:SMDIP-4_W9.53mm',{'1':'OPT_A','2':G,'3':G,'4':'ESTOP_N'})
H('R9',R,'4k7',170.18,144.78,'Resistor_SMD:R_1206_3216Metric','ESTOP_24V','OPT_A'); V('R10',R,'10k',205.74,146.05,r08,'+3V3','ESTOP_N')
# semnalizare
put('BZ1','Device:Buzzer','5V activ',200.66,182.88,'Buzzer_Beeper:Buzzer_12x9.5RM7.6',{'1':'+5V','2':'BZ_N'})
put('Q2','Transistor_BJT:MMBT3904','MMBT3904',170.18,187.96,'Package_TO_SOT_SMD:SOT-23',{'1':'BZ_B','2':G,'3':'BZ_N'})
H('R13',R,'1k',154.94,175.26,r08,'BUZ','BZ_B')
# ---------- 6. Driver actuator
bloc(128,-84)
titlu('6. Driver actuator liniar (modul extern)',223,133,405,190)
put('J4',ST(6),'DRV PWM DIR EN IS 5V GND',393.7,157.48,T(6),{'1':'DRV_PWM','2':'DRV_DIR','3':'DRV_ENA','4':'DRV_IS','5':'+5V','6':G})
H('R16',R,'100',246.38,147.32,r08,'PWM','DRV_PWM'); H('R17',R,'100',246.38,160.02,r08,'DIR','DRV_DIR'); H('R18',R,'100',246.38,172.72,r08,'DRV_EN','DRV_ENA')
V('R19',R,'10k',274.32,160.02,r08,'DRV_ENA',G)
def cell(x,y,i,o,r,c,rp=None):
    n=i
    if rp: V(rp,R,'10k',x+5.08,y-7.62,r08,'+3V3',i,('2',))
    H(r,R,'1k',x+13.97,y,r08,i,o,('1','2')); wire((x,y),(x+10.16,y)); label(x,y,i,180)
    V(c,C,'100nF',x+22.86,y,c08,o,G,('1',)); wire((x+17.78,y),(x+27.94,y)); label(x+27.94,y,o)
cell(302.26,149.86,'DRV_IS','ACT_IS','R20','C16'); cell(302.26,172.72,'POT','ACT_POZ','R21','C17')
put('J5',ST(3),'POT 3V3 W GND',393.7,180.34,T(3),{'1':'+3V3','2':'POT','3':G})
# ---------- 7. Intrari
bloc(0,8)
titlu('7. Limitatoare, butoane si LED-uri',12.7,206,292,284)
for k,(i,o) in enumerate((('L_SUS','LIM_SUS'),('L_JOS','LIM_JOS'),('B_SUS','BTN_SUS'),('B_JOS','BTN_JOS'),('B_MOD','BTN_MOD'))):
    cell(27.94+(k%3)*58.42,228.6+(k//3)*33.02,i,o,f'R{22+k}',f'C{18+k}',f'R{27+k}')
put('J6',ST(4),'LIMITATOARE',213.36,223.52,T(4),{'1':'L_SUS','2':G,'3':'L_JOS','4':G})
put('J7',ST(4),'BUTOANE',213.36,256.54,T(4),{'1':'B_SUS','2':'B_JOS','3':'B_MOD','4':G})
for k,(n,rr,dd,v) in enumerate((('LED_G','R14','D6','VERDE'),('LED_R','R15','D7','ROSU'))):
    x=251.46+k*25.4; V(rr,R,'1k',x,226.06,r08,n,n+'A',('2',)); wire((x,233.68),(x,237.49)); V(dd,'Device:LED',v,x,237.49,led,G,n+'A',('2',),flip=True)
bloc(0,0)
# ---------- trasarea firelor intre blocuri
T0=time.time(); TR=Trasator(594,330); PC={}
for q in corpuri: TR.dreptunghi(*q)
for q in texte: TR.dreptunghi(*q,cost=7)
TR.dreptunghi(470,284,594,330)                       # indicatorul
par={}
def rad(x):
    while par.setdefault(x,x)!=x: x=par[x]
    return x
seg=[(a,b,celule(a,b)) for a,b in wires]; pinN={}
for n,l in nets.items():
    for p in l: pinN[g(pinpt[p])]=n
for k,(a,b,c) in enumerate(seg):                     # firele locale care se ating formeaza un grup
    for m,(a2,b2,c2) in enumerate(seg[:k]):
        if {c[0],c[-1]}&set(c2) or {c2[0],c2[-1]}&set(c): par[rad(k)]=rad(m)
grup={}
for k,(a,b,c) in enumerate(seg): grup.setdefault(rad(k),set()).update(c)
RET={}
for k,c in grup.items():
    n={pinN[x] for x in c if x in pinN} | {t[2] for t in term if g(t) in c}
    for m in out:
        q=re.match(r'\(symbol \(lib_id "power:(\+\w+)"\) \(at ([\d.]+) ([\d.]+)',m)
        if q and g((float(q[2]),float(q[3]))) in c: n.add(q[1])
    if not n: n={'GND'}                              # numai simboluri de masa
    assert len(n)==1,(n,sorted(c)[:3]); n=n.pop(); RET[k]=n; PC.setdefault(n,[]).append(c)
for k,(a,b,c) in enumerate(seg): TR.ocupa(RET[rad(k)],c)
for n,l in nets.items():                             # pini lipiti direct, fara fir
    for p in l:
        c=g(pinpt[p])
        if not any(c in q for q in PC.setdefault(n,[])): PC[n].append({c}); TR.ocupa(n,[c])
def leaga(n):
    cl=PC[n]
    while len(cl)>1:
        A=min(cl,key=lambda c:(len(c),min(c))); B=set().union(*[c for c in cl if c is not A]); r=TR.drum(n,A,B)
        if r is None: return False
        s2=segmente(r)
        for a,b in s2: wires.append(((r2(a[0]),r2(a[1])),(r2(b[0]),r2(b[1])))); TR.ocupa(n,celule(a,b))
        t=next(c for c in cl if c is not A and r[-1] in c); cl.remove(A); t|=A|set(r)
    return True
def marime(n): X=[c for q in PC[n] for c in q]; return (n in ALIM,(max(x for x,y in X)-min(x for x,y in X)+max(y for x,y in X)-min(y for x,y in X)))
import hashlib
H0=hashlib.md5((repr((wires,corpuri,texte,sorted(nets.items())))+open(os.path.join(D,'trasare.py'),encoding='utf8').read()).encode()).hexdigest(); CF=os.path.join(D,'trasee.json')
Z=json.load(open(CF)) if os.path.exists(CF) else {}
if Z.get('h')==H0:                                   # geometrie neschimbata: refoloseste traseele
    esec=Z['esec']; wires=[(tuple(a),tuple(b)) for a,b in Z['wires']]
    for n,a,b in Z['nou']: TR.ocupa(n,celule(a,b))
else:
    nou=[]; oc0=TR.ocupa; esec=[]
    for n in sorted((k for k in PC if k!='GND'),key=marime):
        k0=len(wires)
        if not leaga(n): esec.append(n)
        nou+=[(n,a,b) for a,b in wires[k0:]]
    json.dump(dict(h=H0,wires=wires,nou=nou,esec=esec),open(CF,'w'))
Pn=set(pinpt.values())
for m in out:
    q=re.match(r'\(symbol \(lib_id "power:[^"]+"\) \(at ([\d.]+) ([\d.]+)',m)
    if q: Pn.add((float(q[1]),float(q[2])))
Pn={g(p) for p in Pn}; W=[(g(a),g(b)) for a,b in wires]
pe=lambda p,w: min(w[0][0],w[1][0])<=p[0]<=max(w[0][0],w[1][0]) and min(w[0][1],w[1][1])<=p[1]<=max(w[0][1],w[1][1])
gata=False
while not gata:
    gata=True
    for k,w in enumerate(W):
        for p,o in (w,w[::-1]):
            if p in Pn or any(j!=k and (p in v or pe(p,v) and any(n in TR.oc[p] for n in TR.oc[v[0]] if n in TR.oc[w[0]] and n in TR.oc[o])) for j,v in enumerate(W)): continue
            C=[q for q in Pn|{e for j,v in enumerate(W) if j!=k for e in v} if pe(q,w) and q!=p]
            W[k:k+1]=[(min(C,key=lambda q:abs(q[0]-p[0])+abs(q[1]-p[1])),o)] if C else []; W=[v for v in W if v[0]!=v[1]]; gata=False; break
        if not gata: break
wires=[((r2(a[0]*1.27),r2(a[1]*1.27)),(r2(b[0]*1.27),r2(b[1]*1.27))) for a,b in W]
# un singur nume pe retea, pe cel mai lung segment orizontal liber
lib=[q for q in texte]
def liber(x,y,l): return not any(x<q[2] and x+l>q[0] and y-2.2<q[3] and y>q[1] for q in lib+corpuri) and not any(TR.oc.get((int(i),int(y/1.27)-1)) for i in range(round(x/1.27),round((x+l)/1.27)+1))
for n in PC:
    if n in ALIM|PW: continue
    C=[]
    for a,b in wires:
        if a[1]!=b[1] or n not in TR.oc[g(a)] or n not in TR.oc[g(b)]: continue
        x0,x1=sorted((a[0],b[0])); l=len(n)*1.2+1
        if not all(n in TR.oc.get(c,{}) for c in celule(a,b)): continue
        for i in range(round(x0/1.27),round(x1/1.27)+1):
            x=r2(i*1.27); C.append((not liber(x,a[1],l),x+l>x1,abs(x-x0),x,a[1]))
    if C: _,_,_,x,y=min(C); eticheta(x,y,n); texte.append((x,y-2.2,x+len(n)*1.2,y)); lib.append(texte[-1])
    else:
        a=next((a for a,b in wires if n in TR.oc[g(a)] and n in TR.oc[g(b)]),pinpt[nets[n][0]]); eticheta(*a,n)
print('trasare',round(time.time()-T0,1),'s; fire',len(wires),'; nereusite',esec)
# jonctiuni: >=3 capete/pini in acelasi punct sau capat pe mijlocul unui fir
pts={}
for a,b in wires: pts[a]=pts.get(a,0)+1; pts[b]=pts.get(b,0)+1
for p in set(pinpt.values()): pts[p]=pts.get(p,0)+1
for p in list(pts):
    k=pts[p]+sum(2 for a,b in wires if p not in(a,b) and min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1]))
    if k>=3: out.append(f'(junction (at {p[0]} {p[1]}) (diameter 0) (color 0 0 0 0) (uuid "{U(f"j{p}")}"))')
for k,(a,b) in enumerate(wires): out.append(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{U(f"w{k}")}"))')
s=f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{ROOT}") (paper "User" 594 330) (title_block (title "Placa de control - sistem de mers cu transfer") (date "2026-12-23") (rev "1.1") (company "Universitatea Tehnica din Cluj-Napoca") (comment 1 "Osama Mohamed Ibrahim Ahmed, Rosca Stefan"))\n(lib_symbols '
s+='\n'.join(v[0] for v in cache.values())+')\n'+'\n'.join(out)+f'\n(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n'
open(os.path.join(D,N+'.kicad_sch'),'w',encoding='utf8').write(s)
json.dump(dict(nets=nets,fps=fps,uid={r:U(r) for r in fps}),open(os.path.join(D,'nets.json'),'w'),indent=1)
pj=os.path.join(D,N+'.kicad_pro')
if not os.path.exists(pj): json.dump({"meta":{"filename":N+".kicad_pro","version":3}},open(pj,'w'))
print(len(fps),'componente',len(nets),'retele')
