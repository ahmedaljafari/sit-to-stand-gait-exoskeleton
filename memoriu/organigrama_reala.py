"""Organigrama programului ESP32 (fig. 6.1), dupa firmware/control_msb: setup(), loop() la 1 ms si Control::pas() din logica.h."""
import os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Polygon,Rectangle
D=os.path.dirname(os.path.abspath(__file__)); AL,VE,RO_,GA,PO='#dce6f5','#dcefdc','#f8d7da','#fff3cd','#fdebd0'
RO=dict(da='DA',nu='NU',start='START',init='K1 deschis, ieșiri oprite\nPWM, CAN, tara celulei',ms='A trecut\n1 ms?',io='Citește: poziție, curent,\ngreutate, CAN, butoane,\nlimitatoare, urgență',f='Urgență, I > 15 A,\nsenzor defect sau\nmasă > 132 kg?',fa='stare = AVARIE\nexoschelet oprit',sw='Care este starea?',s=['REPAUS','RIDICARE','MERS','COBORÂRE','AVARIE'],
 r1='Sus apăsat,\ncelulă OK și\ns < 5 mm?',l1='Limitator sus\nsau au trecut\n18,5 s?',l2='Ajuns la\n±5 mm?',c1='Limitator jos\nsau au trecut\n18,5 s?',m1='Buton Mers?',m2='pornește / oprește\nexoscheletul',m3='Exo. pornit și\nCAN pierdut?',m4='Jos apăsat și\nexo. oprit?',av='Motoare oprite.\nIeșire numai\nprin repornire.',st='stare =\n',q='Ridicare sau\ncoborâre?',pi='Profil trapezoidal, PI de viteză,\nlimitare ±24 V, anti-windup',o='Scrie: K1, EN, DIR, PWM,\nLED-uri, buzzer',can='La fiecare 10 ms: referințe\nCAN pentru 4 articulații')
EN=dict(da='YES',nu='NO',start='START',init='K1 open, outputs off\nPWM, CAN, load cell tare',ms='1 ms\nelapsed?',io='Read: position, current,\nweight, CAN, buttons,\nlimit switches, E-stop',f='E-stop, I > 15 A,\nsensor fault or\nmass > 132 kg?',fa='state = FAULT\nexoskeleton off',sw='Which state?',s=['IDLE','LIFTING','WALKING','LOWERING','FAULT'],
 r1='Up pressed,\ncell OK and\ns < 5 mm?',l1='Upper limit\nswitch or\n18.5 s?',l2='Within\n±5 mm?',c1='Lower limit\nswitch or\n18.5 s?',m1='Walk button?',m2='toggle the\nexoskeleton',m3='Exo. on and\nCAN lost?',m4='Down pressed,\nexo. off?',av='Motors off.\nExit only by\na restart.',st='state =\n',q='Lifting or\nlowering?',pi='Trapezoidal profile, speed PI,\n±24 V limit, anti-windup',o='Write: K1, EN, DIR, PWM,\nLEDs, buzzer',can='Every 10 ms: CAN\nreferences for 4 joints')
def desen(T,out):
    plt.rcParams['font.family']='Times New Roman'; f=plt.figure(figsize=(10.9,6.9)); a=f.add_axes([0,0,1,1]); a.axis('off'); a.set_xlim(-2.5,170.5); a.set_ylim(-.5,105)
    tx=lambda x,y,s,z=10.5,**k: a.text(x,y,s,fontsize=z,**{**dict(ha='center',va='center',linespacing=1.02,zorder=4),**k})
    def B(x,y,w,h,s,c=AL,z=10.5,r=0,b=None): a.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle=f'round,pad=0,rounding_size={r}' if r else 'square,pad=0',fc=c,ec='k',lw=1.2,zorder=3)); tx(x,y,s,z,weight=b)
    def Q(x,y,w,h,s,z=10): a.add_patch(Polygon([(x-w/2,y),(x,y+h/2),(x+w/2,y),(x,y-h/2)],fc=GA,ec='k',lw=1.2,zorder=3)); tx(x,y,s,z)
    def IO(x,y,w,h,s): a.add_patch(Polygon([(x-w/2,y-h/2),(x-w/2+3,y+h/2),(x+w/2,y+h/2),(x+w/2-3,y-h/2)],fc=PO,ec='k',lw=1.2,zorder=3)); tx(x,y,s)
    def L(*p,s=True,t=None,d=(1,-2)):
        a.plot(*zip(*p),c='k',lw=1.2,zorder=2,solid_joinstyle='miter')
        if s: a.annotate('',p[-1],p[-2],arrowprops=dict(arrowstyle='-|>',color='k',lw=1.2,shrinkA=0,shrinkB=0,mutation_scale=11),zorder=2)
        if t: tx(p[0][0]+d[0],p[0][1]+d[1],T[t],9.5,ha='left',color='#444')
    # setup si inceputul buclei
    X=18; B(X,101.5,16,5,T['start'],VE,r=2.5); L((X,99),(X,95.5)); B(X,91,33,9,T['init']); L((X,86.5),(X,80.5)); Q(X,73.5,24,14,T['ms']); L((30,73.5),(33,73.5),(33,83),(X,83),t='nu',d=(3.6,1.6))
    L((X,66.5),(X,62.5),t='da'); IO(X,56,36,13,T['io']); L((X,49.5),(X,46.5)); Q(X,34.5,37,24,T['f'],9.8); L((X,22.5),(X,20.5),s=False); L((X,22.5),(X,19.8),t='da',d=(1,-1.2)); B(X,15.6,25,8.4,T['fa'],RO_)
    L((36.5,34.5),(39,34.5),s=False,t='nu',d=(3.1,1.6)); L((30.5,15.6),(39,15.6),(39,101.5),(157,101.5),s=False); tx(41,103.3,T['sw'],10.5,ha='left',style='italic')
    xs=[53,79.5,106,132.5,157]; M=27; R=36
    for x,n in zip(xs,T['s']): L((x,101.5),(x,97.5)); B(x,94.8,20,5.2,n,RO_ if x==xs[4] else VE,r=2.4,b='bold')
    def F(x,n,no=False,w=12,dx=0): B(x+dx,R,w,8,T['st']+T['s'][n],RO_ if n==4 else VE,9.5); L((x+dx if no else x,R-4),(x+dx if no else x,M),s=False)
    by=lambda x,y,w=12: L((x+w,y),(x+w+.6,y),(x+w+.6,M),s=False,t='nu',d=(-1.7,3.1))
    x=xs[0]; L((x,92.2),(x,84.5)); Q(x,75,24,19,T['r1']); by(x,75); L((x,65.5),(x,40),t='da'); F(x,1,w=16)
    for x,k,n in((xs[1],'l1',2),(xs[3],'c1',0)):
        L((x,92.2),(x,84.5)); Q(x,75,24,19,T[k]); by(x,75); L((x,65.5),(x,61.5),t='da',d=(1,-1.8)); Q(x,54.5,21,14,T['l2']); L((x-10.5,54.5),(x-10.5,40),t='nu',d=(.6,-7)); F(x,4,True,11.5,-6.8); L((x,47.5),(x,40),t='da',d=(1,-2.6)); F(x,n,w=11.5,dx=5)
    x=xs[2]; L((x,92.2),(x,89.5)); Q(x,84.2,24,10.6,T['m1']); L((x,78.9),(x,76.8),t='da',d=(1,-1)); B(x,73,22,7.6,T['m2'],z=10); L((x+12,84.2),(x+12.3,84.2),(x+12.3,67.6),(x,67.6),s=False,t='nu',d=(-1.6,2.7)); L((x,69.2),(x,66)); Q(x,60,24,12,T['m3'],9.5)
    L((x-12,60),(x-12,40),t='da',d=(.5,-9.5)); L((x,54),(x,52.6),s=False,t='nu',d=(1,-.7)); Q(x,46.8,18.5,11.6,T['m4'],8.2); L((x+9.25,46.8),(x+12.6,46.8),(x+12.6,M),s=False,t='nu',d=(-.8,1.6)); L((x,41),(x,40),s=False,t='da',d=(-5.5,.4)); F(x,4,True,11.5,-6.8); F(x,3,w=12.4,dx=5.4)
    x=xs[4]; L((x,92.2),(x,81.5)); B(x,75,20.5,13,T['av'],z=10); L((x,68.5),(x,M),s=False)
    # iesirile si inapoi la bucla
    L((xs[0],M),(157,M),s=False); L((157,M),(157,17.5)); Q(157,10.5,24,14,T['q']); L((144.5,10.5),(140,10.5),t='da',d=(-3.6,1.8)); B(119.5,10.5,41,8.6,T['pi']); L((99,10.5),(93.6,10.5)); L((157,3.5),(157,1.5),(95.8,1.5),(95.8,10.5),s=False,t='nu',d=(1,-1)); IO(78.5,10.5,33,8.6,T['o'])
    L((63.5,10.5),(59.3,10.5),(59.3,5.6),(56,5.6)); B(39,5.6,34,7.8,T['can']); L((22,5.6),(-.8,5.6),(-.8,83),(X,83))
    f.savefig(out,dpi=220); plt.close(f)
desen(RO,os.path.join(D,'..','figuri','organigrama_reala.png')); desen(EN,os.path.join(D,'..','figuri_en','organigrama_reala.png'))
