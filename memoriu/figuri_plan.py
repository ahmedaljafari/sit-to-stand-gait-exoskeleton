"""Figuri cerute de planul de lucru: variante, biomecanica, organigrama."""
import os,math,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Polygon,Circle
plt.rcParams['font.family']='Times New Roman'; F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','figuri')
def om(a,p,c='0.35',lw=5):           # p: glezna, genunchi, sold, umar
    a.plot(*zip(*p),c=c,lw=lw,solid_capstyle='round',solid_joinstyle='round'); (x0,y0),(x1,y1)=p[2],p[3]; d=math.hypot(x1-x0,y1-y0)
    a.add_patch(Circle((x1+.19*(x1-x0)/d,y1+.19*(y1-y0)/d),.11,color=c)); a.plot([p[0][0],p[0][0]+.2],[p[0][1]-.05]*2,c=c,lw=lw,solid_capstyle='round')
def roti(a,*x):
    for i in x: a.add_patch(Circle((i,.05),.05,color='k'))
# --- variante
f,ax=plt.subplots(1,3,figsize=(9.2,3.5)); sta=[(0.05,.1),(.1,.5),(.05,.95),(.05,1.45)]
T=('A. Cadru cu ham','B. Exoschelet autonom','C. Cadru + exoschelet')
for k,a in enumerate(ax):
    a.set_aspect('equal'); a.axis('off'); a.set_xlim(-1.05,.75); a.set_ylim(-.12,2.05); a.plot([-1,.7],[0,0],'0.6',lw=1); om(a,sta); a.set_title(T[k],y=-.1,fontsize=12)
    if k!=1:
        a.plot([-.85,.45],[.14,.14],'#26508f',lw=5); a.plot([-.75,-.75],[.14,1.3],'#26508f',lw=6); roti(a,-.85,.45); a.plot([-.75,.05],[1.25,1.75],c='#d9731a',lw=5); a.plot([-.68,-.45],[.5,1.44],'k',lw=3)
        a.plot([.05,.05],[1.75,1.2],c='#a22',lw=2.5); a.plot([-.08,.18],[1.05,1.05],c='#a22',lw=6)
    if k:
        a.plot([.13,.18,.13],[.14,.5,.95],c='k',lw=2.5)
        for x,y in((.13,.95),(.18,.5)): a.add_patch(Circle((x,y),.065,fc='#ffd27f',ec='k',zorder=5))
    if k==1: a.plot([-.2,-.2],[.72,1.42],c='0.2',lw=9); a.plot([-.2,.13],[.95,.95],'k',lw=2.5); a.plot([.05,.42],[1.3,1.0],'0.35',lw=3); a.plot([.42,.5],[1.0,0],'0.5',lw=3)
f.tight_layout(); f.savefig(os.path.join(F,'variante.png'),dpi=220)
# --- biomecanica
f,a=plt.subplots(figsize=(9.2,2.7)); a.set_aspect('equal'); a.axis('off'); a.set_xlim(-.45,6.6); a.set_ylim(-.42,1.95); a.plot([-.45,6.6],[0,0],'0.6',lw=1)
P=[([(.35,.1),(.35,.52),(-.08,.56),(-.1,1.08)],'inițial'),([(.35,.1),(.4,.52),(-.05,.56),(.25,.99)],'1. aplecare'),([(.35,.1),(.5,.5),(.08,.68),(.45,1.05)],'2. desprindere'),([(.35,.1),(.45,.52),(.25,.9),(.42,1.4)],'3. extensie'),([(.35,.1),(.35,.54),(.35,.99),(.35,1.52)],'4. stabilizare')]
for k,(p,t) in enumerate(P):
    q=[(x+k*.95,y) for x,y in p]
    if k<3: a.plot([k*.95-.3,k*.95+.12],[.45,.45],'#b5651d',lw=5); a.plot([k*.95-.25]*2,[0,.45],'#b5651d',lw=3)
    om(a,q,lw=4); a.text(k*.95+.2,-.17,t,ha='center',fontsize=10)
for y,l,w,c in((1.15,'sprijin ≈60%',.6,'#7aa6d8'),(.75,'balans ≈40%',.4,'#f0b67f')):
    x=4.95+(0 if w==.6 else .6*1.5); a.barh(y,w*1.5,left=x,height=.26,color=c); a.text(x+w*.75,y,l,ha='center',va='center',fontsize=9)
a.text(5.7,1.5,'ciclul de mers al unui picior',ha='center',fontsize=10); a.text(5.7,.42,'0%                    100%',ha='center',fontsize=9)
a.text(1.9,-.38,'(a)',ha='center'); a.text(5.7,-.38,'(b)',ha='center'); f.tight_layout(); f.savefig(os.path.join(F,'biomecanica.png'),dpi=220)
# --- organigrama
f,a=plt.subplots(figsize=(8.6,4.5)); a.axis('off'); a.set_xlim(0,17.2); a.set_ylim(0,9)
def B(x,y,w,t,c='#dce6f5',h=.9): a.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=.04',fc=c,ec='k')); a.text(x,y,t,ha='center',va='center',fontsize=9)
def R(x,y,t,w=3.3,h=1.3): a.add_patch(Polygon([(x-w/2,y),(x,y+h/2),(x+w/2,y),(x,y-h/2)],fc='#fff3cd',ec='k')); a.text(x,y,t,ha='center',va='center',fontsize=8.5)
def L(*p,t=None,d=(.1,.1)):
    for i in range(len(p)-1): a.annotate('',p[i+1],p[i],arrowprops=dict(arrowstyle='->' if i==len(p)-2 else '-',lw=1.1,shrinkA=0,shrinkB=0))
    if t: a.text(p[0][0]+d[0],p[0][1]+d[1],t,fontsize=8.5)
B(2.2,8.4,3.6,'Pornire: ieșiri oprite, tară'); B(2.2,6.9,3.6,'Citire senzori (1 ms)'); R(2.2,5.1,'Defect sau\nurgență?'); B(2.2,2.9,3.6,'AVARIE: motoare oprite,\nK1 deschis, alarmă','#f8d7da',1.1); B(2.2,1.2,3.6,'Repornire de către terapeut')
B(6.4,8.0,2.7,'REPAUS','#dcefdc'); B(6.4,5.1,2.7,'RIDICARE\n18 s','#dcefdc',1.1); B(6.4,2.2,2.7,'MERS\nexoschelet opt.','#dcefdc',1.1); B(10.7,2.2,2.6,'COBORÂRE\n18 s','#dcefdc',1.1)
L((2.2,7.95),(2.2,7.35)); L((2.2,6.45),(2.2,5.75)); L((2.2,4.45),(2.2,3.45),t='DA',d=(.1,-.35)); L((2.2,2.35),(2.2,1.65)); L((3.85,5.1),(4.55,5.1),t='NU',d=(.08,.12)); a.add_patch(FancyBboxPatch((4.6,1.35),7.6,7.4,boxstyle='round,pad=.04',fc='none',ec='0.4',ls='--')); a.text(8.4,.85,'automatul de stări',ha='center',fontsize=9,style='italic')
L((6.4,7.55),(6.4,5.65),t='buton Sus',d=(.1,-.95)); L((6.4,4.55),(6.4,2.75),t='capăt de cursă',d=(.1,-.95)); L((7.75,2.2),(9.4,2.2),t='buton Jos',d=(.08,.12)); L((10.7,2.75),(10.7,8.0),(7.75,8.0),t='capăt de cursă',d=(-2.3,2.6))
B(14.6,7.6,4.6,'Referință: profil trapezoidal'); B(14.6,6.1,4.6,'PI viteză + corecție de poziție'); B(14.6,4.6,4.6,'Limitare ±24 V, anti-windup'); B(14.6,3.1,4.6,'PWM, DIR către driver'); 
for y in(7.15,5.65,4.15): L((14.6,y),(14.6,y-.6))
a.text(14.6,8.35,'În RIDICARE și COBORÂRE:',ha='center',fontsize=9.5,style='italic'); B(14.6,1.5,4.6,'În MERS: referințe CAN\nla 100 Hz, 4 articulații','#fdebd0',1.1)
f.tight_layout(); f.savefig(os.path.join(F,'organigrama.png'),dpi=220)
