# Antetul si subsolul oficial, decupate din format.pdf (coperta ghidului ARMM)
import pymupdf,os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); p=pymupdf.open(os.path.join(os.path.expanduser('~'),'Desktop','format.pdf'))[0]
for n,r in dict(antet=(60,17,550,100),subsol=(60,783,550,810)).items():
    x=p.get_pixmap(dpi=500,clip=pymupdf.Rect(*r)); x.save(os.path.join(D,'..','figuri',f'ghid_{n}.png')); print(n,x.width,x.height)
