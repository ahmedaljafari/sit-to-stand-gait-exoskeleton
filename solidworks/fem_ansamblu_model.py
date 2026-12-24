"""Ansamblul pentru FEM: cadru (baza+coloana), furca si actuator blocat, furca orizontala -> fem/ANS.SLDASM
Fata de modelul 3D: coloana are gauri in locul boltului P (boltul e conector), actuatorul e un singur corp."""
import math,os,json,shutil,pythoncom
import model3d as M
from win32com.client import VARIANT
P,R,C,S,W=M.P,M.R,M.C,M.S,M.W
baza=list(M.parts['01_Baza'][2]); reaz=[P('y',60,90,R(x-15,x+15,s*400-15,s*400+15)) for x in(-150,1050) for s in S]
col=[M.tub('y',150,1060,-40,40,-30,30,4),M.tub('y',1140,1200,-40,40,-30,30,4)]
for s in S: col+=[P('z',*W(s,26,30),R(-40,40,1060,1140),C(0,1100,6.05)),P('x',*W(s,36,40),R(-30,30,1060,1140)),P('z',*W(s,30,38),R(-40,130,440,560),C(100,500,6.05)),P('z',*W(s,17,25),R(40,118,440,510),C(100,500,6.05))]
L=math.hypot(150,600)
act=[P('z',-15,15,C(0,0,20),C(0,0,6.05)),P('y',18,340,C(0,0,29)),P('z',-29,29,R(25,95,40,160)),P('y',330,L-10,C(0,0,10)),P('z',-15,15,C(0,L,16),C(0,L,6.05))]
if __name__=='__main__':
    for t in list(M.call(M.sw,'GetDocuments') or []): M.sw.CloseDoc(M.call(t,'GetTitle'))
    M.parts['fem/ANS_Cadru']=(M.OTEL,(.15,.3,.6),(*baza,*col,*reaz)); M.parts['fem/ANS_Actuator']=(M.OTEL,(.4,.4,.42),act)
    M.make('fem/ANS_Cadru'); M.make('fem/ANS_Actuator'); shutil.copy('03_Furca.SLDPRT','fem/ANS_Furca.SLDPRT')
    print('corpuri',[(q,len(M.call(M.sw,'GetOpenDocumentByName',os.path.join(M.D,'fem',q+'.SLDPRT')).GetBodies2(0,False))) for q in('ANS_Cadru','ANS_Actuator')])
    e=lambda:VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0); f=lambda n:os.path.join(M.D,'fem',n)
    M.sw.OpenDoc6(f('ANS_Furca.SLDPRT'),1,1,'',e(),e())
    m=M.sw.NewDocument(M.sw.GetUserPreferenceStringValue(9),0,0,0); mu=M.call(M.sw,'GetMathUtility'); mu._FlagAsMethod('CreateTransform'); a=-math.atan2(150,600)
    for n,x,y,r in(('ANS_Cadru',0,0,0),('ANS_Furca',0,1100,0),('ANS_Actuator',100,500,a)):
        c=m.AddComponent5(f(n+'.SLDPRT'),0,'',False,'',0,0,0); c.Select4(False,M.NUL,False); m.UnfixComponent(); k,s=math.cos(r),math.sin(r)
        c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[k,s,0,-s,k,0,0,0,1,x/1000,y/1000,0,1,0,0,0])); c.Select4(False,M.NUL,False); m.FixComponent()
    M.call(m,'ForceRebuild3',False); m.ShowNamedView2('*Isometric',7); M.call(m,'ViewZoomtofit2'); m.SaveAs3(f('ANS.SLDASM'),0,1); m.SaveBMP(f('ANS.bmp'),1200,900); print('gata',len(m.GetComponents(True)))
