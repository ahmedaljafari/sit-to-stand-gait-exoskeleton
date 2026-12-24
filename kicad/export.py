"""Dupa DRC: pcb_info.json, imaginea straturilor."""
import json,os,re,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
import matplotlib.transforms as mt
d=json.load(open('drc.json',encoding='utf8')); a=d['violations']+d['schematic_parity']+d['unconnected_items']; n=json.load(open('nets.json'))
t=open('placa_control.kicad_pcb',encoding='utf8').read(); m3=0; lip=[]
for b in re.split(r'\n\t\(footprint ',t)[1:]:
    r=re.search(r'"Reference" "([^"]+)"',b)[1]
    if r[0]=='H': continue
    p=[x.replace('${KICAD10_3DMODEL_DIR}',r'C:/Program Files/KiCad/10.0/share/kicad/3dmodels') for x in re.findall(r'\(model "([^"]+)"',b)]
    if p and all(os.path.exists(x) for x in p): m3+=1
    else: lip.append((r,p))
i=dict(comp=len(n['fps']),nets=len(n['nets']),unc=len(d['unconnected_items']),par=len(d['schematic_parity']),err=sum(v['severity']=='error' for v in a),warn=sum(v['severity']=='warning' for v in a),m3d=m3)
json.dump(i,open('pcb_info.json','w')); print(i,'fara model:',lip)
I=json.load(open('rutare_in.json')); O=json.load(open('rutare_out.json')); f,ax=plt.subplots(1,2,figsize=(12,4.7))
for l in (0,1):
    x=ax[l]; x.set_aspect('equal'); x.set_xlim(-1,I['W']+1); x.set_ylim(I['H']+1,-6); x.axis('off'); x.add_patch(Rectangle((0,0),I['W'],I['H'],fill=False,lw=1))
    for p in I['pads']:
        if p['L'][l]: x.add_patch(Rectangle((p['x']-p['w']/2,p['y']-p['h']/2),p['w'],p['h'],color='0.55',transform=mt.Affine2D().rotate_deg_around(p['x'],p['y'],-p['a'])+x.transData))
    for q in O['tracks']:
        if q[4]==l: x.plot(q[0:3:2],q[1:4:2],c=('#c0392b','#1f4e9c')[l],lw=q[5]*3.3,solid_capstyle='round')
    for v in O['vias']: x.add_patch(Circle(v[:2],.35,color='#2e7d32'))
f.tight_layout(); f.savefig('../figuri/pcb_straturi.png',dpi=200)
