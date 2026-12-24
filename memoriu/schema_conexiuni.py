"""Schema reala de conexiuni a sistemului (fig. 3.4): placa din KiCad si elementele legate la J1-J8, J10. Pinii sunt cei din kicad/placa_control.net."""
import os,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle,Polygon
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); R_,N,B='#c62828','k','#1f4e9c'
RO=dict(bat='Acumulator\n24 V, 20 Ah',k='Contactor K1',kb='Bobina K1',es='Oprire de\nurgență (NC)',lim='Limitatoare',btn='Butoane',sus='Sus',jos='Jos',mers='Mers',da='Driver actuator\nmin. 20 A',act='Actuator liniar\n24 V, 6 kN',poz='Senzor de\npoziție',cel='Celulă de\nsarcină',m=['șold dreapta','genunchi dreapta','șold stânga','genunchi stânga'],rail='24 V pentru motoare, întrerupt de K1',sig='Siguranță 15 A',drv='Driver')
EN=dict(bat='Battery\n24 V, 20 Ah',k='Contactor K1',kb='K1 coil',es='Emergency\nstop (NC)',lim='Limit switches',btn='Buttons',sus='Up',jos='Down',mers='Walk',da='Actuator driver\nmin. 20 A',act='Linear actuator\n24 V, 6 kN',poz='Position\nsensor',cel='Load\ncell',m=['right hip','right knee','left hip','left knee'],rail='24 V for the motors, switched by K1',sig='15 A fuse',drv='Driver')
def desen(T,out):
    plt.rcParams['font.family']='Times New Roman'; f=plt.figure(figsize=(13,6.95)); a=f.add_axes([0,0,1,1]); a.axis('off'); a.set_xlim(-800,2480); a.set_ylim(1590,-164)
    im=Image.open(os.path.join(D,'..','figuri','pcb_3d_sus.png')).convert('RGB'); a.imshow(im.crop((189,135,1299,986)),extent=(189,1299,986,135),zorder=1); a.imshow(im.crop((678,85,847,136)),extent=(678,847,136,85),zorder=1); a.set_xlim(-800,2480); a.set_ylim(1590,-164); a.set_aspect('auto')
    def W(*p,c=N,w=1.5): a.plot(*zip(*p),c=c,lw=w,solid_joinstyle='miter',solid_capstyle='round',zorder=3)
    def t(x,y,s,z=14,**k): a.text(x,y,s,fontsize=z,**{**dict(ha='center',va='center',zorder=5,linespacing=1.05),**k})
    dot=lambda x,y,c=N: a.add_patch(Circle((x,y),9,color=c,zorder=4))
    def gnd(x,y,s='v'):
        for k,l in((0,30),(12,20),(24,9)): W(*(((x-l,y+k),(x+l,y+k)) if s=='v' else ((x+k,y-l),(x+k,y+l))))
    box=lambda x,y,w,h,c='#fdebd0': a.add_patch(Rectangle((x,y),w,h,fc=c,ec='k',lw=1.4,zorder=4))
    def M(x,y,r=40): a.add_patch(Circle((x,y),r,fc='w',ec='k',lw=1.6,zorder=4)); t(x,y,'M',15,weight='bold')
    def no(x,y0,y1): W((x,y0),(x,1125)); W((x,1125),(x-28,1180)); W((x,1185),(x,y1))          # contact normal deschis
    P=3.2
    # --- putere: acumulator, K1, bara de 24 V
    for y,l,w in((150,55,2),(175,28,4.5),(200,55,2),(225,28,4.5)): W((-640-l,y),(-640+l,y),w=w)
    W((-640,150),(-640,-40),(-330,-40),c=R_,w=P); W((-640,225),(-640,300)); gnd(-640,300); t(-560,185,T['bat'],ha='left'); t(-672,120,'+',16)
    W((-330,-40),(-235,-88),c=R_,w=P); W((-220,-40),(2425,-40),(2425,1290),(1590,1290),c=R_,w=P); W((1440,1290),(1020,1290),c=R_,w=P); t(-275,-128,T['k'])
    t(1000,-85,T['rail'],color=R_); box(1440,1262,150,56,'w'); W((1440,1290),(1590,1290),c=R_,w=1.4); a.lines[-1].set_zorder(5); t(1515,1350,T['sig'])
    # --- J1, J8, J10
    dot(-450,-40,R_); W((-450,-40),(-450,80),(-60,80),(-60,218),(200,218),c=R_,w=1.8); W((200,265),(60,265)); W((60,265),(60,285)); gnd(60,285)
    W((200,394),(-330,394),(-330,441),(-270,441),c=R_,w=1.8); W((-270,441),(-165,455),c=R_,w=1.8); W((-180,441),(-180,453),c=R_,w=1.8); W((-180,441),(200,441),c=R_,w=1.8); W((-222,449),(-222,500)); W((-255,500),(-189,500),w=5); t(-350,450,T['es'],ha='right')
    W((200,560),(-180,560),(-180,640),c=R_,w=1.8); box(-245,640,130,75,'w'); W((-180,715),(-180,770),(60,770),(60,607),(200,607)); t(-265,677,T['kb'],ha='right')
    for n,x,y in(('J1',150,185),('J8',150,361),('J10',142,527),('J2',1345,295),('J3',1345,497)): t(x,y,n,11.5,color='0.35')
    # --- J6 limitatoare, J7 butoane
    Y=914; bus=1245
    W((281,Y),(281,1015),(200,1015),(200,1060)); no(200,1060,bus); W((328,Y),(328,bus)); W((375,Y),(375,1060)); no(375,1060,bus); W((422,Y),(422,bus)); W((200,bus),(422,bus)); t(200,1290,T['sus']); t(375,1290,T['jos']); t(290,1350,T['lim'],weight='bold')
    W((522,Y),(522,1015),(490,1015),(490,1060)); no(490,1060,bus); W((569,Y),(569,1015),(580,1015),(580,1060)); no(580,1060,bus); W((663,Y),(663,1010),(712,1010),(712,bus)); W((616,Y),(616,1040),(665,1040),(665,1060)); no(665,1060,bus); W((490,bus),(712,bus))
    for x,k in((482,'sus'),(576,'jos'),(676,'mers')): t(x,1290,T[k],13 if T is RO else 11)
    t(585,1350,T['btn'],weight='bold')
    for n,x in(('J6',240),('J7',480),('J4',740),('J5',1245)): t(x,1015 if n in('J4','J5') else 975,n,11.5,color='w' if n in('J6','J7') else '0.35') if n in('J4','J5') else None
    # --- J4 driver actuator, J5 senzor de pozitie
    box(745,1110,275,240); [ (W((x,Y),(x,1110)),t(x,1158,s,9.5,rotation=90)) for x,s in zip((762,809,856,903,950,997),('PWM','DIR','EN','IS','5 V','GND')) ]; t(882,1265,T['da'],11.5)
    W((830,1350),(830,1440)); W((935,1350),(935,1440)); W((830,1440),(850,1470)); W((935,1440),(915,1470)); M(882,1500,50); t(960,1515,T['act'],ha='left'); W((790,1350),(790,1400)); gnd(790,1400)
    box(1095,1080,130,90,'w'); [W((x,Y),(x,1080)) for x in(1113,1160,1207)]; W((1110,1150),(1210,1100)); a.lines[-1].set_zorder(5); t(1245,1125,T['poz'],ha='left'); [t(x-17,1032,s,9,rotation=90) for x,s in((1113,'3,3 V' if T is RO else '3.3 V'),(1160,'W'),(1207,'GND'))]
    # --- J2 CAN si driverele articulatiilor
    W((1245,327),(1390,327)); gnd(1390,327,'h'); W((1245,374),(1470,374),(1470,115),c=B,w=1.8); W((1245,421),(1510,421),(1510,90),c=B,w=1.8); W((1595,-40),(1595,382),c=R_,w=P); W((1470,374),(1470,445),c=B,w=1.8); dot(1470,374,B); dot(1595,-40,R_); t(1400,397,'L',11,color=B); t(1400,445,'H',11,color=B); t(1490,40,'CAN',13,color=B)
    for i,n in enumerate(T['m']):
        y=40+110*i; box(1660,y,220,92); t(1770,y+46,f'{T["drv"]} {i+1}'); W((1595,y+22),(1660,y+22),c=R_,w=P)
        for x,k in((1510,50),(1470,75)): W((x,y+k),(1660,y+k),c=B,w=1.8); dot(x,y+k,B)
        W((1880,y+30),(1950,y+30)); W((1880,y+62),(1950,y+62)); M(1975,y+46); t(2035,y+46,n,ha='left')
        if i: dot(1595,y+22,R_)
    # --- J3 celula de sarcina
    box(1560,490,190,220,'w'); [ (W((1245,y),(1560,y)),t(1480,y-19,s,11)) for y,s in((530,'E−'),(577,'A+'),(624,'A−'),(671,'E+')) ]
    q=[(1655,525),(1720,600),(1655,675),(1590,600)]; a.add_patch(Polygon(q,fc='none',ec='k',lw=1.4,zorder=5)); [a.add_patch(Rectangle(((q[i][0]+q[(i+1)%4][0])/2-16,(q[i][1]+q[(i+1)%4][1])/2-9),32,18,fc='w',ec='k',lw=1.2,zorder=6)) for i in range(4)]; t(1775,600,T['cel'],ha='left')
    f.savefig(out,dpi=220); plt.close(f)
desen(RO,os.path.join(D,'..','figuri','schema_conexiuni.png')); desen(EN,os.path.join(D,'..','figuri_en','schema_conexiuni.png'))
