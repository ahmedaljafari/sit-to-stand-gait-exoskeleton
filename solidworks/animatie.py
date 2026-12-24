"""Animatie sezand -> ridicare -> mers -> coborare: deplaseaza componentele ansamblului SolidWorks (fara salvare) si exporta cadre.
Utilizare: python animatie.py cadre <folder> [i0 i1] | video <folder>"""
import sys,os,math,subprocess,time,json
D=os.path.dirname(os.path.abspath(__file__)); L1,L2,YG=465.5,467.4,74.0; TH=math.asin(250/750); FPS=15
REF=json.load(open(os.path.join(D,'..','opensim','referinta.json')))['coef']
def profil(x):                      # cursa relativa 0..1, trapezoidal (rampe 2/18)
    r=2/18; v=1/(1-r); x=min(max(x,0),1)
    return v*x*x/(2*r) if x<r else v*(x-r/2) if x<1-r else 1-v*(1-x)**2/(2*r)
def ik(hx,hy,ax,ay):                # unghiuri coapsa/gamba fata de verticala, genunchiul spre -x
    dx,dy=hx-ax,hy-ay; d=min(math.hypot(dx,dy),L1+L2-1e-6); f=math.atan2(dx,dy); a=math.acos((L1*L1+d*d-L2*L2)/(2*L1*d)); b=math.acos((L2*L2+d*d-L1*L1)/(2*L2*d)); return f+a,f-b
def stare(t):                       # t [s] in animatie: 1 s pauza, 6 s ridicare (x3), 7.2 s mers (3 cicluri), 6 s coborare, 1 s
    # cursa actuatorului -> unghiul furcii
    def furca(k):
        l=lambda th: math.hypot(250*math.cos(th)-100,1100+250*math.sin(th)-500); L=l(-TH)+k*(l(TH)-l(-TH)); lo,hi=-TH,TH
        for _ in range(40):
            m=(lo+hi)/2; lo,hi=(m,hi) if l(m)<L else (lo,m)
        return lo
    k=profil((t-1)/6) if t<7.5 else profil(1-(t-15.2)/6); th=furca(k); tx,ty=750*math.cos(th),1100+750*math.sin(th); hx,hy=tx,ty-343.0
    if 7.5<=t<15.2 and k>.999:      # mers pe loc: talpile raman orizontale
        u=(t-7.5)/2.4; amp=min(1,(t-7.5)/1.2,(15.2-t)/1.2); P=[]
        for o in(0,.5):
            ph=(u+o)%1; h,g=[z[0]+sum(z[2*j-1]*math.cos(2*math.pi*j*ph)+z[2*j]*math.sin(2*math.pi*j*ph) for j in range(1,7)) for z in(REF['sold'],REF['genunchi'])]   # OpenSim
            P.append((math.radians(h*amp),math.radians((h-g)*amp)))
        return th,(hx,hy),P,'MERS'
    a0=243.0; hx0=750*math.cos(TH); w=(hy-507)/500; w=min(max(w,0),1); s=math.sin(w*math.pi/2)
    q=ik(hx,hy,hx0-464.2*(1-s)-0,YG); n='SEZAND' if k<.001 else 'IN PICIOARE' if k>.999 else 'RIDICARE' if t<8 else 'COBORARE'; return th,(hx,hy),[q,q],n
def pozitii(th,hip,P):              # (instanta, x, y, z, unghi, oglindit)
    Bx,By=250*math.cos(th),1100+250*math.sin(th); a=math.atan2(By-500,Bx-100)-math.pi/2; hx,hy=hip; tx,ty=750*math.cos(th),1100+750*math.sin(th)
    r=[('03_Furca-1',0,1100,0,th,0),('04_Actuator_corp-1',100,500,0,a,0),('05_Actuator_tija-1',Bx,By,0,a,0),('06_Bolt_actuator-1',Bx,By,0,a,0),('10_Centura_pelviana-1',hx,hy,0,0,0)]
    for i,(s,l) in enumerate(((1,'dr'),(-1,'st'))):
        A,B=P[i]; kx,ky=hx-L1*math.sin(A),hy-L1*math.cos(A); ax,ay=kx-L2*math.sin(B),ky-L2*math.cos(B)
        r+=[('11_Coapsa_%s-1'%l,hx,hy,s*215,-A,0),('12_Gamba_%s-1'%l,kx,ky,s*207,-B,0),('13_Talpa_%s-1'%l,ax,ay,s*205,0,0),('14_Motoreductor-%d'%(2*i+1),hx,hy,s*231,0,s<0),('14_Motoreductor-%d'%(2*i+2),kx,ky,s*224,0,s<0),('15_Chinga-%d'%(i+1),tx,ty,236 if s>0 else -240,0,0)]
    return r
TT=22.2; N=round(TT*FPS)
def unice():                        # cadrul i -> primul cadru cu aceeasi pozitie (coborarea = ridicarea invers, ciclurile se repeta)
    d={}; return [d.setdefault(tuple((n,)+tuple(round(v,3) for v in q)  for n,*q in pozitii(*stare(i/FPS)[:3])),i) for i in range(N)]
if __name__=='__main__' and sys.argv[1]=='cadre':
    import pythoncom,win32com.client as wc,win32com.client.dynamic as dy
    from win32com.client import VARIANT
    O=sys.argv[2]; os.makedirs(O,exist_ok=True); i0,i1=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,N)
    sw=dy.Dispatch(pythoncom.GetActiveObject('SldWorks.Application').QueryInterface(pythoncom.IID_IDispatch)); e=lambda:VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0); NUL=VARIANT(pythoncom.VT_DISPATCH,None)
    def call(o,n,*a): v=getattr(o,n); return v if type(v).__name__=='CDispatch' else v(*a) if callable(v) else v
    m=sw.OpenDoc6(os.path.join(D,'Ansamblu_sezand.SLDASM'),2,1,'',e(),e()); sw.ActivateDoc3('Ansamblu_sezand.SLDASM',False,0,e())
    mu=call(sw,'GetMathUtility'); mu._FlagAsMethod('CreateTransform'); C={c.Name2:c for c in m.GetComponents(True)}; R8=pythoncom.VT_ARRAY|pythoncom.VT_R8
    for n,*_ in pozitii(*stare(0)[:3]): C[n].Select4(False,NUL,False); m.UnfixComponent()
    m.ClearSelection2(True); T0=time.time()
    def aseaza(t):
        for n,x,y,z,a,o in pozitii(*stare(t)[:3]):
            c,s=math.cos(a),math.sin(a); k=-1 if o else 1
            C[n].Transform2=mu.CreateTransform(VARIANT(R8,[k*c,k*s,0.,-s,c,0.,0.,0.,k,x/1000,y/1000,z/1000,1.,0.,0.,0.]))
    m.ShowNamedView2('*Isometric',7); aseaza(7.3); call(m,'ViewZoomtofit2')
    U=unice()
    for i in range(i0,i1):
        if U[i]!=i or os.path.exists(os.path.join(O,'c%04d.bmp'%i)): continue
        aseaza(i/FPS); call(m,'GraphicsRedraw2'); m.SaveBMP(os.path.join(O,'c%04d.bmp'%i),1280,960)
    print('cadre',i1-i0,'timp',round(time.time()-T0,1)); aseaza(0)
elif __name__=='__main__' and sys.argv[1]=='video':
    import numpy as np,imageio_ffmpeg; from PIL import Image,ImageDraw,ImageFont
    O=sys.argv[2]; ff=imageio_ffmpeg.get_ffmpeg_exe(); out=os.path.join(D,'..','prezentare','animatie_functionare.mp4'); os.makedirs(os.path.dirname(out),exist_ok=True); f=ImageFont.truetype('arialbd.ttf',34); g=ImageFont.truetype('arial.ttf',22)
    T={'SEZAND':'Șezând','RIDICARE':'Ridicare (redare ×3)','IN PICIOARE':'În picioare','MERS':'Exerciții de mers','COBORARE':'Coborâre (redare ×3)'}
    p=subprocess.Popen([ff,'-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x960','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20',out],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    from PIL import ImageChops
    U=unice(); B=[ImageChops.difference(q,Image.new('RGB',q.size,'white')).getbbox() for q in (Image.open(os.path.join(O,'c%04d.bmp'%i)).convert('RGB') for i in sorted(set(U)))]
    x0,y0,x1,y1=min(b[0] for b in B)-20,min(b[1] for b in B)-80,max(b[2] for b in B)+20,max(b[3] for b in B)+60; h=max(y1-y0,(x1-x0)*.75); w=h/.75; cx,cy=(x0+x1)/2,(y0+y1)/2; BX=tuple(int(v) for v in(cx-w/2,cy-h/2,cx+w/2,cy+h/2)); print('decupaj',BX)
    for i in range(N):
        q=Image.open(os.path.join(O,'c%04d.bmp'%U[i])).convert('RGB'); im=Image.new('RGB',(BX[2]-BX[0],BX[3]-BX[1]),'white'); im.paste(q,(-BX[0],-BX[1])); im=im.resize((1280,960),Image.LANCZOS); d=ImageDraw.Draw(im); d.text((40,30),T[stare(i/FPS)[3]],fill=(20,40,90),font=f); d.text((40,915),'Animație cinematică a modelului SolidWorks',fill=(90,90,90),font=g); p.stdin.write(np.asarray(im).tobytes())
    p.stdin.close(); p.wait(); print(out,os.path.getsize(out))
