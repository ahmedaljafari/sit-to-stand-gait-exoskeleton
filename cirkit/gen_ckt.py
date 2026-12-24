"""Genereaza macheta_arduino.ckt (Cirkit Designer: File > Open) din lista de pini a programului."""
import json, uuid, zipfile, sys
NS=uuid.UUID('6ba7b810-9dad-11d1-80b4-00c04fd430c8'); U=lambda s:str(uuid.uuid5(NS,'msb-tema4-'+s))
OX,OY=2000,2000
def p(id,label,value,**k): return dict(version=2,id=id,label=label,description='',units=k.pop('units',''),type=k.pop('type','string'),value=value,displayFormat=k.pop('fmt','input'),showOnComp=k.pop('show',False),**k)
opt=lambda *a:[dict(label=x,value=x) for x in a]
T={ # typeId, versiune, pini (fata de centru), proprietati
'uno':('b269da49-8c00-4ebb-bd25-5859ea0c7cad',16,None,dict(mpn=p('mpn','mpn','A000066',isVisibleToUser=False),manufacturer=p('manufacturer','manufacturer','Arduino',isVisibleToUser=False))),
'servo':('6436dfaa-fa4a-e2e2-d596-e7f6f99d2d01',8,[(-211.25,-20),(-211.25,-5),(-211.25,10)],{}),
'buton':('232ac546-6e45-4194-9a27-0fa614949a21',8,[(22.5,-15),(22.5,15),(-22.5,-15),(-22.5,15)],dict(mpn=p('mpn','mpn','Not specified (generic)',isVisibleToUser=False),manufacturer=p('manufacturer','manufacturer','Generic',isVisibleToUser=False))),
'urg':('582bc858-1b9f-4bf6-aee2-ab266df89bd6',3,[(-61.71,146.16),(61.72,146.16)],{}),
'ledv':('a70bb5a8-99ed-4f1b-882e-eac0873b75ef',11,[(-7.5,47.89),(7.5,47.89)],{}),
'ledr':('2eefc065-63a1-48ac-b805-e71b78850c6d',6,[(-7.5,47.89),(7.5,47.89)],{}),
'rez':('1c569fa1-772b-452c-b113-493dd976b9c0',10,[(0,-37.5),(0,37.5)],{'Resistance':p('Resistance','Resistance','220',units='Ω',type='decimal',show=True),
  'Tolerance':p('Tolerance','Tolerance','5%',fmt='dropdown',options=opt('0.1%','0.25%','0.5%','1%','2%','5%','10%')),
  'Number Of Bands':p('Number Of Bands','Number Of Bands','5',type='integer',fmt='dropdown',options=opt('4','5','6'))}),
'pot':('cc03c8ee-909a-4085-863c-ededb100351c',11,[(-15,22.5),(0,-22.5),(15,22.5)],{'Resistance':p('Resistance','Resistance','10000',fmt='dropdown',isVisibleToUser=True,
  options=[dict(label=a,value=b) for a,b in(('100 Ω','100'),('1 kΩ','1000'),('10 kΩ','10000'),('100 kΩ','100000'),('1 MΩ','1000000'))])}),
'buz':('0e464bff-269b-4e13-a0de-cb265d02ed05',5,[(-7.5,119.34),(7.5,119.34)],dict(mode=p('mode','Mode','smooth',fmt='dropdown',options=[dict(label='Smooth',value='smooth'),dict(label='Accurate',value='accurate')],isVisibleToUser=True))),
'sursa':('2a219c84-f9a5-406f-be9c-32fed83628ec',6,[(-.17,-56.21),(-.17,55.28)],{}),
}
unoN='UNUSED IOREF RESET 3V3 5V GND GND2 VIN A0 A1 A2 A3 A4 A5 SCL SDA AREF GND3 D13 D12 D11 D10 D9 D8 D7 D6 D5 D4 D3 D2 D1 D0'.split()
circ=[602.5,617.5,632.5,647.5,662.5,677.5,692.5,707.5,737.5,752.5,767.5,782.5,797.5,812.5]
sus=[548.5+15*i for i in range(10)]+[707.5+15*i for i in range(8)]
unoP=[(x-621.25,142.5) for x in circ]+[(x-621.25,-142.5) for x in sus]
C={}  # nume:(tip,x,y,eticheta)
C['uno']=('uno',0,0,'Arduino UNO')
SV=[('sv_gst',-220,'Servo genunchi stâng (D10)'),('sv_sst',-15,'Servo șold stâng (D9)'),('sv_gdr',190,'Servo genunchi drept (D6)'),('sv_sdr',395,'Servo șold drept (D5)'),('sv_furca',600,'Servo furcă de ridicare (D3)')]
for n,y,t in SV: C[n]=('servo',950,y,t)
C['led_r']=('ledr',-560,-480,'LED roșu (D13)'); C['r1']=('rez',-552.5,-375,'R1 220 Ω')
C['led_v']=('ledv',-430,-480,'LED verde (D12)'); C['r2']=('rez',-422.5,-375,'R2 220 Ω')
C['buz']=('buz',-230,-480,'Buzzer activ (D11)')
C['b_mers']=('buton',39.75,-390,'Mers (D8)'); C['b_jos']=('buton',165,-390,'Jos (D7)'); C['b_sus']=('buton',290,-390,'Sus (D4)')
C['urg']=('urg',560,-560,'Oprire de urgență, contact NC (D2)')
C['pot']=('pot',116.25,360,'Potențiometru 10 kΩ (A0)')
C['sursa']=('sursa',470,850,'Sursă externă 5 V / 5 A')
def P(c,pin):
    t,x,y,_=C[c]
    i=unoN.index(pin) if t=='uno' else pin
    dx,dy=(unoP if t=='uno' else T[t][2])[i]; return str(i),(x+dx,y+dy)
W=[] # (retea, culoare, (comp,pin), (comp,pin), puncte intermediare)
def w(net,col,a,b,*m): W.append((net,col,a,b,list(m)))
def drept(a,b): return None
Xu=lambda pin:P('uno',pin)[1][0]
# servomotoare: semnal
cul={'D10':'#7B3FF2','D9':'#0070C0','D6':'#00A3A3','D5':'#2E9E3F','D3':'#F08A00'}
for k,(n,pin,ly,lx) in enumerate([('sv_gst','D10',-240,None),('sv_sst','D9',-225,360),('sv_gdr','D6',-210,340),('sv_sdr','D5',-195,320),('sv_furca','D3',-180,300)]):
    y=P(n,0)[1][1]
    w(pin,cul[pin],('uno',pin),(n,0),*([(Xu(pin),ly)] if lx is None else [(Xu(pin),ly),(lx,ly),(lx,y)]))
# alimentare servo: +5 V extern si GND, in lant
prev=None
for n,_,_ in SV:
    if prev:
        for net,pin,bx,col in(('V5EXT',1,670,'#E00000'),('GND',2,700,'#000000')):
            w(net,col,(prev,pin),(n,pin),(bx,P(prev,pin)[1][1]),(bx,P(n,pin)[1][1]))
    prev=n
yv=P('sv_furca',1)[1][1]; yg=P('sv_furca',2)[1][1]; sx=P('sursa',0)[1][0]
w('V5EXT','#E00000',('sv_furca',1),('sursa',0),(670,yv),(670,760),(sx,760))
w('GND','#000000',('sv_furca',2),('sursa',1),(700,yg),(700,940),(sx,940))
w('GND','#000000',('sursa',1),('uno','GND'),(sx,940),(Xu('GND'),940))
# potentiometru
w('A0','#C000A0',('uno','A0'),('pot',1))
w('GND','#000000',('uno','GND2'),('pot',0),(Xu('GND2'),410),(P('pot',0)[1][0],410))
w('V5UNO','#FF5050',('uno','5V'),('pot',2),(Xu('5V'),425),(P('pot',2)[1][0],425))
# LED-uri
for led,r,pin,ly,col in(('led_r','r1','D13',-180,'#C00000'),('led_v','r2','D12',-195,'#2E9E3F')):
    x=P(r,1)[1][0]
    w(pin,col,('uno',pin),(r,1),(Xu(pin),ly),(x,ly)); w('N_'+led,col,(r,0),(led,1))
w('D11','#F0A000',('uno','D11'),('buz',1),(Xu('D11'),-210),(P('buz',1)[1][0],-210))
w('D8','#0070C0',('uno','D8'),('b_mers',1))
w('D7','#7B3FF2',('uno','D7'),('b_jos',1),(Xu('D7'),-285),(P('b_jos',1)[1][0],-285))
w('D4','#00A3A3',('uno','D4'),('b_sus',1),(Xu('D4'),-270),(P('b_sus',1)[1][0],-270))
w('D2','#C000A0',('uno','D2'),('urg',1),(Xu('D2'),-255),(P('urg',1)[1][0],-255))
# GND comenzi, in lant
G=-310
def iesire(c,pin):
    x,y=P(c,pin)[1]; t=C[c][0]
    if t in('ledr','ledv'): return [(x,y+14),(x-32,y+14),(x-32,G)]
    if t=='buton': return [(x-24,y),(x-24,G)]
    return [(x,G)]
ch=[('led_r',0),('led_v',0),('buz',0),('b_mers',2),('b_jos',2),('b_sus',2),('urg',0)]
f=iesire(*ch[0])[-1][0]
w('GND','#000000',('uno','GND3'),ch[0],(Xu('GND3'),-165),(f,-165),*iesire(*ch[0])[::-1])
for a,b in zip(ch,ch[1:]): w('GND','#000000',a,b,*iesire(*a),*iesire(*b)[::-1])

def pid(c,i): return f'pin-type-component_{U(c)}_{i}'
comps=[];graph={};col={};st={};uid={};c2p={}
for n,(t,x,y,lab) in C.items():
    tid,v,pp,pr=T[t]; pp=unoP if t=='uno' else pp
    comps.append(dict(compProperties=pr,position=[x+OX,y+OY],typeId=tid,componentVersion=v,instanceId=U(n),orientation='right' if t=='rez' else 'up',
      circleData=[[x+a+OX,y+b+OY] for a,b in pp],instanceLabelData=dict(version=1,text=lab,visible=True,offset=None),componentAssets=[],cirkitStudioVersion='1.3.3'))
    c2p[U(n)]=[str(i) for i in range(len(pp))]
    for i in range(len(pp)): k=pid(n,i); graph[k]=[];col[k]='#000000';st[k]='neutral';uid[k]='_'
nets={'_':[]};placed=[];cached=[]
s=lambda q:f'{q[0]+OX:.10f}_{q[1]+OY:.10f}'
for net,c,a,b,m in W:
    (ia,pa),(ib,pb)=P(*a),P(*b); ka,kb=pid(a[0],ia),pid(b[0],ib); pts=[pa,*m,pb]
    for q,r in zip(pts,pts[1:]): assert abs(q[0]-r[0])<.5 or abs(q[1]-r[1])<.5,(net,a,b,q,r)
    graph[ka].append(kb);graph[kb].append(ka);placed.append([ka,kb])
    for k in(ka,kb):
        assert uid[k] in('_',U('net'+net)),('scurt',net,k); uid[k]=U('net'+net);col[k]=c
        L=nets.setdefault(U('net'+net),[]); k in L or L.append(k)
    cached.append(json.dumps(dict(color=c,startPinId=ka,endPinId=kb,rawStartPinId=ka,rawEndPinId=kb,pointPath=json.dumps(dict(listOfPointStrings=[s(q) for q in pts])))))
d=dict(raven_core_version=15,hardware_version=0,pin_to_graph=graph,pin_to_color=col,pin_to_state=st,pin_to_uid=uid,component_id_to_pins=c2p,uid_to_net=nets,uid_to_text_label={},
 next_color_idx=0,wires_placed_in_order=placed,wires_removed_and_placed_in_order=[[[],[x]] for x in placed],arduino_state='arduino_off',all_breadboard_info_list=[],breadboard_info_list=[],
 componentsData=comps,cachedBreadboardPrettyViewWires=cached,holeBoards=[],projectDescription='')
if __name__=='__main__':
    with zipfile.ZipFile('macheta_arduino.ckt','w',zipfile.ZIP_DEFLATED) as z: z.writestr('cirkitFile.json',json.dumps(d))
    print(len(comps),'piese',len(W),'fire',len(nets)-1,'retele')
