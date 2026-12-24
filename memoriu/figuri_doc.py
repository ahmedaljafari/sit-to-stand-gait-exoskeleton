import os,json,math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image,ImageChops
plt.rcParams['font.family']='Times New Roman'; F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','figuri')
def crop(im):
    im=im.convert('RGB'); b=ImageChops.difference(im,Image.new('RGB',im.size,im.getpixel((2,2)))).getbbox(); m=20
    return im.crop((max(0,b[0]-m),max(0,b[1]-m),min(im.width,b[2]+m),min(im.height,b[3]+m)))
def pair(a,b,o,h=1000):
    A,B=[crop(Image.open(os.path.join(F,x))) for x in(a,b)]; A,B=[i.resize((int(i.width*h/i.height),h)) for i in(A,B)]
    w=Image.new('RGB',(A.width+B.width+60,h),'white'); w.paste(A,(0,0)); w.paste(B,(A.width+60,0)); w.save(os.path.join(F,o))
crop(Image.open(os.path.join(F,'sw_picioare_isometric.png'))).save(os.path.join(F,'cad_picior.png')); pair('sw_sezand_isometric.png','sw_picioare_isometric.png','cad_izo.png'); pair('sw_sezand_front.png','sw_picioare_front.png','cad_lateral.png')
# schema cinematica
f,a=plt.subplots(figsize=(6.2,3.9)); a.set_aspect('equal'); a.plot([-.15,1.05],[.12,.12],'k',lw=4); a.plot([0,0],[.12,1.2],'k',lw=4)
for x in(-.15,1.05): a.add_patch(plt.Circle((x,.045),.045,color='k'))
for s,c,n in((-1,'tab:blue','șezând'),(1,'tab:red','în picioare')):
    t=s*math.asin(1/3); a.plot([0,.75*math.cos(t)],[1.1,1.1+.75*math.sin(t)],c=c,lw=3,label='furcă – '+n); a.plot([.1,.25*math.cos(t)],[.5,1.1+.25*math.sin(t)],c=c,ls='--',lw=2)
    X,Y=.75*math.cos(t),1.1+.75*math.sin(t); a.annotate('',(X,Y-.2),(X,Y),arrowprops=dict(arrowstyle='->',color=c)); a.text(X+.02,Y-.17,'F',color=c,size=12)
    a.plot(.25*math.cos(t),1.1+.25*math.sin(t),'o',c=c)
a.plot([0,.1],[.5,.5],'k',lw=3); a.plot([0,.1],[1.1,.5],'ko',mfc='w'); a.text(-.09,1.1,'P',size=12); a.text(.13,.46,'A',size=12); a.text(.27,1.0,'B',size=12)
a.set_xlabel('x [m]'); a.set_ylabel('y [m]'); a.set_ylim(-.02,1.45); a.set_xlim(-.3,1.3); a.grid(alpha=.3); a.legend(loc='lower right',bbox_to_anchor=(1,.12),fontsize=9); f.tight_layout(); f.savefig(os.path.join(F,'schema_cinematica.png'),dpi=220)
# schema bloc
f,a=plt.subplots(figsize=(7,3.7)); a.axis('off'); a.set_xlim(0,14); a.set_ylim(0,7.4)
def B(x,y,w,h,t,c): a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.05',fc=c,ec='k')); a.text(x+w/2,y+h/2,t,ha='center',va='center',size=9)
def L(*p,c='k',s='->'):
    for i in range(len(p)-1): a.annotate('',p[i+1],p[i],arrowprops=dict(arrowstyle=s if i==len(p)-2 else '-',color=c,lw=1.3,shrinkA=0,shrinkB=0))
g,b,o,r='#dcefdc','#dce6f5','#fdebd0','#f8d7da'
B(.2,5.9,2.4,1.1,'Acumulator\n24 V, 20 Ah',g); B(3.8,5.9,2.6,1.1,'Contactor K1',r); B(7.8,5.9,2.6,1.1,'Driver actuator\n(modul extern)',o); B(11.3,5.9,2.5,1.1,'Actuator liniar\n6 kN',o)
B(7.8,3.9,2.6,1.1,'4 drivere\narticulații',o); B(11.3,3.9,2.5,1.1,'Motoreductoare\nșold, genunchi',o)
B(3.8,1.9,2.6,1.6,'Placa de control\nESP32',b); B(.2,3.9,2.4,1.1,'Oprire de\nurgență NC',r); B(.2,1.9,2.4,1.1,'Butoane,\nlimitatoare',g); B(3.8,.2,2.6,1.0,'LED-uri, buzzer',g); B(7.8,1.0,2.6,1.1,'Celulă de sarcină',g); B(11.3,1.0,2.5,1.1,'Senzor de poziție',g)
L((2.65,6.45),(3.75,6.45),c='tab:red'); L((6.45,6.45),(7.75,6.45),c='tab:red'); L((10.45,6.45),(11.25,6.45),c='tab:red'); L((7.1,6.45),(7.1,4.7),(7.75,4.7),c='tab:red'); L((10.45,4.45),(11.25,4.45),c='tab:red')
L((2.65,4.45),(4.4,4.45),(4.4,5.85)); L((5.4,3.55),(5.4,5.85)); a.text(5.45,4.6,'bobină',size=8)
L((2.65,2.45),(3.75,2.45)); L((5.1,1.85),(5.1,1.25)); L((6.45,3.2),(8.4,3.2),(8.4,3.85)); a.text(6.6,3.3,'CAN',size=8)
L((6.45,2.75),(10.9,2.75),(10.9,5.5),(9.6,5.5),(9.6,5.85)); a.text(9.0,2.85,'PWM, DIR, EN',size=8)
L((9.1,2.15),(9.1,2.4),(6.45,2.4)); L((12.5,.95),(12.5,.5),(7.2,.5),(7.2,2.1),(6.45,2.1))
f.tight_layout(); f.savefig(os.path.join(F,'schema_bloc.png'),dpi=220)
