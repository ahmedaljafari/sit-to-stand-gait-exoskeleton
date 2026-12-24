# Figuri adaugate: fotografii, NeuroGait, macheta Arduino, schema electrica pe o singura plansa
import os
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageChops,ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(D,'..','figuri'); N=os.path.join(D,'..','..','NeuroGait'); f=lambda *a: os.path.join(F,*a)
def alb(p):
    q=Image.open(p).convert('RGBA'); w=Image.new('RGBA',q.size,'white'); return Image.alpha_composite(w,q).convert('RGB')
def tund(q,m=15,prag=12):
    b=ImageChops.difference(q,Image.new('RGB',q.size,'white')).convert('L').point(lambda v:255*(v>prag)).getbbox(); return q.crop((max(0,b[0]-m),max(0,b[1]-m),min(q.width,b[2]+m),min(q.height,b[3]+m)))
def rand(L,h,out,gap=40):
    T=ImageFont.truetype('times.ttf',46); L=[q.resize((round(q.width*h/q.height),h),Image.LANCZOS) for q in L]; W=Image.new('RGB',(sum(q.width for q in L)+gap*(len(L)-1),h+64),'white'); g=ImageDraw.Draw(W); x=0
    for q,c in zip(L,'abcd'): W.paste(q,(x,0)); g.text((x+q.width/2,h+8),f'({c})',font=T,fill='black',anchor='ma'); x+=q.width+gap
    W.save(f(out)); print(out,W.size)
rand([alb(f('surse','foto_lokomat.webp')),tund(alb(f('surse','foto_exoschelet.png')))],900,'foto_reale.png',120)
rand([alb(os.path.join(N,'NeuroGait.png')).crop((560,30,1300,1050)),tund(Image.open(f('sw_neurogait_7.bmp')).convert('RGB')),tund(Image.open(f('sw_neurogait_1.bmp')).convert('RGB'))],900,'neurogait.png',60)
import pymupdf
d=pymupdf.open(os.path.join(D,'..','kicad','placa_control_schema_anexa.pdf'))[0]; k=.72; C=pymupdf.Rect(48*k,92*k,2248*k,1164*k); x=d.get_pixmap(dpi=300,clip=C); q=Image.frombytes('RGB',(x.width,x.height),x.samples).filter(ImageFilter.MinFilter(3)).convert('RGB'); z=300/100; ImageDraw.Draw(q).rectangle((int((1855-48)*z),int((1115-92)*z),q.width,q.height),fill='white'); q.save(f('schema_electrica.png'))   # fara coltul cartusului
# ---- schema de conexiuni a machetei
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle as R
plt.rcParams['font.family']='Times New Roman'; fig,ax=plt.subplots(figsize=(11,5.6)); ax.set_xlim(0,110); ax.set_ylim(0,56); ax.axis('off')
def cut(x,y,w,h,t,c,s=12): ax.add_patch(R((x,y),w,h,fc=c,ec='k',lw=1.2,zorder=3)); ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=s,zorder=4)
fir=lambda P,c,lw=1.4: ax.plot(*zip(*P),color=c,lw=lw,zorder=2,solid_joinstyle='miter')
nod=lambda x,y,c: ax.plot(x,y,'o',ms=5,color=c,zorder=3)
V,G='#c00000','#202020'; ax.add_patch(R((42,6),22,46,fc='#cfe6ea',ec='k',lw=1.5,zorder=3)); ax.text(53,29,'Arduino\nUNO',ha='center',va='center',fontsize=16,weight='bold',zorder=4)
dr=[('D3','Servo furcă',47),('D5','Servo șold dreapta',40),('D6','Servo genunchi dreapta',33),('D9','Servo șold stânga',26),('D10','Servo genunchi stânga',19)]
for p,t,y in dr:
    ax.text(63.5,y,p,ha='right',va='center',fontsize=11,zorder=4); fir([(64,y),(84,y)],'#d98200'); cut(84,y-2.4,22,4.8,t,'#fdeccb')
    fir([(84,y+1.4),(78,y+1.4)],V); nod(78,y+1.4,V); fir([(84,y-1.4),(74,y-1.4)],G); nod(74,y-1.4,G)
fir([(78,48.4),(78,8.5),(84,8.5)],V,2); fir([(74,45.6),(74,5.5),(84,5.5)],G,2); cut(84,3.5,22,7,'Sursă externă\n5 V, 5 A','#e4e4e4'); ax.text(82.6,9.1,'+',fontsize=12,color=V,ha='center'); ax.text(82.6,3.2,'–',fontsize=12,ha='center')
ax.text(63.5,11.5,'GND',ha='right',va='center',fontsize=11,zorder=4); fir([(64,11.5),(74,11.5)],G); nod(74,11.5,G)
st=[('D2','Oprire urgență (NC)',49,'#f6c9c9'),('D4','Buton Sus',44,'#e7efda'),('D7','Buton Jos',39,'#e7efda'),('D8','Buton Mers',34,'#e7efda'),('D11','Buzzer activ 5 V',29,'#e3ddf0'),('D12','220 Ω + LED verde',24,'#e3ddf0'),('D13','220 Ω + LED roșu',19,'#e3ddf0'),('A0','Potențiometru 10 kΩ',13,'#fdeccb')]
for p,t,y,c in st: ax.text(42.6,y,p,ha='left',va='center',fontsize=11,zorder=4); fir([(28,y),(42,y)],'#1f5fa8'); cut(8,y-1.9,20,3.8,t,c); fir([(8,y),(4,y)],G); nod(4,y,G)
fir([(4,49),(4,4),(35,4),(35,8),(42,8)],G,2); ax.text(42.6,8,'GND',ha='left',va='center',fontsize=11,zorder=4); ax.text(42.6,11,'5V',ha='left',va='center',fontsize=11,zorder=4); fir([(42,11),(31,11),(31,9.4),(18,9.4),(18,11.1)],V)
fig.savefig(f('macheta_arduino_veche.png'),dpi=200,bbox_inches='tight',pad_inches=.05); print('ok')
rand([Image.open(f('pcb_3d.png')).convert('RGB'),Image.open(f('pcb_straturi.png')).convert('RGB')],700,'pcb_complet.png',50)
