import win32com.client as w,os,sys
D=os.path.dirname(os.path.abspath(__file__)); f=os.path.join(D,sys.argv[2] if len(sys.argv)>2 else 'Memoriu_tehnic_Tema4_v2.docx')
a=w.DispatchEx('Word.Application'); a.Visible=False; a.DisplayAlerts=0
try:
    d=a.Documents.Open(f)
    for k in(-20,-21): q=d.Styles(k).ParagraphFormat; q.LineSpacingRule=0; q.SpaceAfter=4
    for t in d.TablesOfContents: t.Update()
    d.Fields.Update(); d.Repaginate()
    for t in d.TablesOfContents: t.Update()
    print('pagini',d.ComputeStatistics(2)); d.Save(); d.ExportAsFixedFormat(f[:-5]+'.pdf',17); d.Close(0)
finally: a.Quit()
import pymupdf
from PIL import Image
p=pymupdf.open(f[:-5]+'.pdf'); I=[]
for x in p:
    q=x.get_pixmap(dpi=75); I.append(Image.frombytes('RGB',(q.width,q.height),q.samples))
O=sys.argv[1]
for k in range(0,len(I),8):
    W=Image.new('RGB',(4*630,2*890),'gray')
    for j,i in enumerate(I[k:k+8]): i.thumbnail((620,880)); W.paste(i,(j%4*630,j//4*890))
    W.save(f'{O}/{os.path.basename(f)[:3]}{k//8}.png')
