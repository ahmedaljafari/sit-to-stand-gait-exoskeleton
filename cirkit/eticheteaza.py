"""Mareste etichetele capturii din Cirkit Designer si o pune in figuri/."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
M=np.array(Image.open('schema_cirkit.png').convert('RGB'))[:,:1662]; bg=M[3,3].copy()
M[1025:1058,590:760]=M[1015:1016,590:760]           # reface firele de sub eticheta potentiometrului
M[1439:1465,925:1070]=bg
im=Image.fromarray(M); d=ImageDraw.Draw(im); rosu=tuple(int(v) for v in M[1447,1120])
d.line([(1072,1447),(997,1447),(997,1480)],fill=rosu,width=3)
F=lambda s: ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',s)
def et(t,x,y,s=33,an='ms',vechi=None):
    if vechi: d.rectangle(vechi,fill=tuple(int(v) for v in bg))
    d.multiline_text((x,y),t,font=F(s),fill=(15,15,15),anchor=an,align='center',spacing=2)
et('Oprire de urgență, contact NC (D2)',1079,34,vechi=(970,12,1190,38))
et('Buzzer (D11)',360,214,vechi=(300,194,420,219))
for t,x in(('LED roșu\n(D13)',60),('LED verde\n(D12)',182)): et(t,x,258,22,vechi=(x-50,265,x+54,289))
for t,x in(('Mers\n(D8)',605),('Jos\n(D7)',719),('Sus\n(D4)',833)): et(t,x,344,29,vechi=(x-32,353,x+32,378))
for t,y in(('Servo genunchi stâng (D10)',451),('Servo șold stâng (D9)',638),('Servo genunchi drept (D6)',825),('Servo șold drept (D5)',1011),('Servo furcă (D3)',1197)): et(t,1433,y+10,vechi=(1345,y-14,1521,y+13))
et('Potențiometru\n10 kΩ (A0)',470,1080)
et('Sursă externă\n5 V, 5 A',800,1530)
A=np.array(im); A=np.vstack([A[:1365],A[1435:]])     # scurteaza portiunea goala dintre servomotoare si sursa
A=np.where((np.abs(A.astype(int)-bg).sum(2,keepdims=True)<=12),255,A).astype('uint8')
Image.fromarray(A).save('../figuri/macheta_arduino.png',dpi=(300,300)); print(A.shape)
