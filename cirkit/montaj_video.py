"""Monteaza cadrele simularii Cirkit Designer: decupaj, etichete, explicatii. Argumente: folder cadre, iesire, ffmpeg."""
import sys,subprocess,json,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
src,out,ff=sys.argv[1:4]; W,H,B,fps=1920,1080,130,25; X0,Y0,cw,ch=575,212,770,710; z=(H-B)/ch; cwz=int(cw*z)
F=lambda s,b=True: ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),s)
r=json.load(open(src+'/rec.json')); K=np.array([k for k in r['K'] if k[1]>=0]); sim=lambda w: float(np.interp(w,K[:,0],K[:,1])); r['EV']=[[k,sim(v)] for k,v in r['EV']]; r['F']=[[n,sim(v)] for n,v in r['F']];   # totul in timp simulat
T={k:v for k,v in r['EV']}
PAS=[(T['start'],'Pornire','Pacientul stă pe scaun (Repaus). LED-ul verde este aprins.'),
 (T['sus'],'Butonul Sus','Furca se ridică lin, în 6 s, iar șoldurile și genunchii se întind.'),
 (T['mers'],'Butonul Mers','Șoldurile și genunchii urmează curba de mers din OpenSim.'),
 (T['jos'],'Butonul Jos','Mersul se oprește, apoi furca coboară până la Repaus.'),
 (T['sus2'],'Butonul Sus','Începe o nouă ridicare.'),
 (T['urg'],'Oprire de urgență','Avarie: servomotoarele rămân pe loc, se aprinde LED-ul roșu.'),
 (T['sus3'],'Butonul Sus, în Avarie','Comanda este ignorată. Ieșirea se face numai prin RESET.')]
SERVO=[('Genunchi stâng (D10)',455),('Șold stâng (D9)',535),('Genunchi drept (D6)',615),('Șold drept (D5)',695),('Furcă de ridicare (D3)',775)]
def fundal(p):
    im=Image.new('RGB',(W,H),(238,238,238)); d=ImageDraw.Draw(im); d.rectangle((0,0,W,B),fill=(31,45,92))
    d.text((40,B//2),p[1],font=F(46),fill='white',anchor='lm'); w=d.textlength(p[1],font=F(46))
    d.text((80+w,B//2),p[2],font=F(34,False),fill=(215,222,245),anchor='lm')
    for t,y in SERVO: d.text((cwz+20,B+(y-Y0)*z),t,font=F(40),fill=(20,20,20),anchor='lm')
    d.text((cwz+20,945),'Timp simulat [s]',font=F(26,False),fill=(90,90,90),anchor='lm')
    d.text((W-30,B+35),'Macheta Arduino UNO, simulată în Cirkit Designer',font=F(26,False),fill=(90,90,90),anchor='rm')
    return np.array(im)[:,:,::-1].copy()
BG=[fundal(p) for p in PAS]; fr=r['F']; t0,t1=T['start']+.8,T['gata']; j=0; last=None
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(int((t1-t0)*fps)):
    t=t0+i/fps; j0=j
    while j+1<len(fr) and fr[j+1][1]<=t: j+=1
    k=max(q for q in range(len(PAS)) if t>=PAS[q][0])
    if (j,k)!=last:
        f=cv2.imread(f'{src}/{fr[j][0]}'); g=BG[k].copy(); g[B:H,:cwz]=cv2.resize(f[Y0:Y0+ch,X0:X0+cw],(cwz,H-B),interpolation=cv2.INTER_AREA)
        q=f[118:172,30:166]; g[970:970+54,cwz+15:cwz+15+136]=q; last=(j,k); b=g.tobytes()
    p.stdin.write(b)
p.stdin.close(); p.wait(); print('durata',round(t1-t0,1))
