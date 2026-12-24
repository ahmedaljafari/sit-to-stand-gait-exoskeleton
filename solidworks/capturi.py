"""Capturi pentru memoriu din ansamblurile SolidWorks -> figuri/sw_*.png"""
import sys; sys.argv=['x']; from desene2d import *
from PIL import Image
for a,k in(('Ansamblu_sezand','sezand'),('Ansamblu_in_picioare','picioare')):
    m=sw.OpenDoc6(os.path.join(D,a+'.SLDASM'),2,1,'',e(),e()); sw.ActivateDoc3(a+'.SLDASM',False,0,e())
    for v,i,n in(('*Isometric',7,'isometric'),('*Front',1,'front')):
        m.ShowNamedView2(v,i); call(m,'ViewZoomtofit2'); call(m,'GraphicsRedraw2'); b=os.path.join(O,'t.bmp'); print(k,n,m.SaveBMP(b,2000,1500)); Image.open(b).convert('RGB').save(os.path.join(D,'..','figuri',f'sw_{k}_{n}.png')); os.remove(b)
