import json,os,re
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_TAB_ALIGNMENT as TA
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
D=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(D,'..','figuri')
r=json.load(open(os.path.join(D,'../matlab/rezultate.json'))); s=json.load(open(os.path.join(D,'../matlab/rezultate_sim.json'),encoding='utf8')); an=json.load(open(os.path.join(D,'../solidworks/ansamblu.json')))
anp=json.load(open(os.path.join(D,'../solidworks/fem/ansamblu_14_piese.json'))); ang=json.load(open(os.path.join(D,'../solidworks/fem/ansamblu_14.json'))); mf=json.load(open(os.path.join(D,'../solidworks/mase.json')))['03_Furca']['masa']
an12=json.load(open(os.path.join(D,'../solidworks/fem/ansamblu_12.json'))); ANF=(120+14.4)*9.81*1.2+mf*9.81*1.2/2
fem=lambda k: json.load(open(os.path.join(D,'../solidworks/fem',k+'.json')))
os_=json.load(open(os.path.join(D,'../opensim/referinta.json'),encoding='utf8'))
dev=json.load(open(os.path.join(D,'deviz.json'),encoding='utf8'))
pcb=json.load(open(os.path.join(D,'../kicad/pcb_info.json')))
n=lambda v,k=1:f'{v:.{k}f}'.replace('.',',')
d=Document(); st=d.styles
def font(x,sz,b=False):
    x.font.name='Times New Roman'; x.font.size=Pt(sz); x.font.bold=b; x.font.color.rgb=RGBColor(0,0,0); rf=x.element.get_or_add_rPr().get_or_add_rFonts()
    for a in('w:ascii','w:hAnsi','w:eastAsia','w:cs'): rf.set(qn(a),'Times New Roman')
    for a in('w:asciiTheme','w:hAnsiTheme','w:eastAsiaTheme','w:cstheme'):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
N=st['Normal']; font(N,12); N.paragraph_format.line_spacing=1.5; N.paragraph_format.space_after=Pt(0)
lg=OxmlElement('w:lang'); lg.set(qn('w:val'),'ro-RO'); N.element.rPr.append(lg)
for i,z in((1,16),(2,13)):
    h=st[f'Heading {i}']; font(h,z,True); h.paragraph_format.space_before=Pt(12 if i==1 else 8); h.paragraph_format.space_after=Pt(6 if i==1 else 3); h.paragraph_format.line_spacing=1.15; h.paragraph_format.keep_with_next=True
def geo(q,land=False):
    q.page_width,q.page_height=(Cm(29.7),Cm(21)) if land else (Cm(21),Cm(29.7)); q.orientation=WD_ORIENT.LANDSCAPE if land else WD_ORIENT.PORTRAIT
    q.left_margin=Cm(2.5); q.right_margin=q.top_margin=q.bottom_margin=Cm(2); q.header_distance=q.footer_distance=Cm(1)
geo(d.sections[0])
def runs(p,t):
    for k,x in enumerate(re.split(r'\*\*(.+?)\*\*',t)):
        for j,y in enumerate(re.split(r'_\{(.+?)\}',x)):
            if y: q=p.add_run(y); q.bold=bool(k%2) or None; q.font.subscript=True if j%2 else None
def P(t,ind=True,al=AL.JUSTIFY):
    p=d.add_paragraph(); p.alignment=al
    if ind: p.paragraph_format.first_line_indent=Cm(1.5)
    runs(p,t); return p
def BL(*t):
    for x in t:
        p=d.add_paragraph(style='List Bullet'); p.alignment=AL.JUSTIFY; p.paragraph_format.line_spacing=1.5; runs(p,x)
H=lambda t,l=1:d.add_heading(t,l)
ch=[0,0,0,0]
def cap(t):
    global ch; H(f'{ch[0]+1}. {t}'); ch=[ch[0]+1,0,0,0]
def fld(p,code,sz=None):
    for ty in('begin',None,'separate','t','end'):
        q=p.add_run(); 
        if sz: q.font.size=Pt(sz)
        if ty is None: e=OxmlElement('w:instrText'); e.set(qn('xml:space'),'preserve'); e.text=code
        elif ty=='t': e=OxmlElement('w:t'); e.text=' '
        else: e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),ty)
        q._r.append(e)
def FIG(f,t,w,h=None,num=None,src=None):
    p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.keep_with_next=True; p.paragraph_format.space_before=Pt(4); p.paragraph_format.line_spacing=1
    p.add_run().add_picture(os.path.join(F,f),width=Cm(w))
    if not num: ch[1]+=1; num=f'{ch[0]}.{ch[1]}'
    p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.space_after=Pt(6); p.paragraph_format.line_spacing=1.15; runs(p,f'Fig. {num} {t}')
    if src: p.paragraph_format.space_after=Pt(0); p.paragraph_format.keep_with_next=True; p=d.add_paragraph(); p.alignment=AL.JUSTIFY; p.paragraph_format.space_after=Pt(6); p.paragraph_format.line_spacing=1; runs(p,'Sursa: '+src); [setattr(z.font,'size',Pt(10)) for z in p.runs]
def FIG2(*fg):
    q=d.add_table(rows=1,cols=len(fg)); q.autofit=False; q.alignment=1; q.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    for c,(f,t,w) in zip(q.rows[0].cells,fg):
        c.width=Cm(w+.3); c.vertical_alignment=1; ch[1]+=1
        p=c.paragraphs[0]; p.alignment=AL.CENTER; p.paragraph_format.line_spacing=1; p.add_run().add_picture(os.path.join(F,f),width=Cm(w))
        p=c.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.line_spacing=1; p.paragraph_format.space_after=Pt(4); runs(p,f'Fig. {ch[0]}.{ch[1]} {t}')
VIDEO=('github.com/ahmedaljafari/sit-to-stand-gait-exoskeleton','https://github.com/ahmedaljafari/sit-to-stand-gait-exoskeleton#demonstrator-video')     # (text, adresa)
def LINK(p,txt,url):
    h=OxmlElement('w:hyperlink'); h.set(qn('r:id'),p.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True))
    q=p.add_run(txt); q.font.underline=True; q.font.color.rgb=RGBColor(5,99,193); h.append(q._r); p._p.append(h)
def TAB(t,rows,w,sz=10.5):
    ch[2]+=1; p=d.add_paragraph(); p.paragraph_format.keep_with_next=True; p.paragraph_format.space_before=Pt(6); p.paragraph_format.line_spacing=1.15; runs(p,f'Tabelul {ch[0]}.{ch[2]} {t}')
    q=d.add_table(rows=len(rows),cols=len(rows[0])); q.style='Table Grid'; q.autofit=False
    for i,R in enumerate(rows):
        tp=q.rows[i]._tr.get_or_add_trPr(); e=OxmlElement('w:cantSplit'); tp.append(e)
        if i==0: tp.append(OxmlElement('w:tblHeader'))
        for j,x in enumerate(R):
            c=q.cell(i,j); c.width=Cm(w[j]); p=c.paragraphs[0]; p.paragraph_format.line_spacing=1.1; runs(p,str(x))
            if i<len(rows)-1: p.paragraph_format.keep_with_next=True
            for z in p.runs: z.font.size=Pt(sz); z.bold=True if i==0 else z.bold
            if i==0: sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),'DCE6F1'); c._tc.get_or_add_tcPr().append(sh)
    p=d.add_paragraph(); p.paragraph_format.line_spacing=.6
M='http://schemas.openxmlformats.org/officeDocument/2006/math'
def om(t):
    o='';i=0;esc=lambda x:x.replace('&','&amp;').replace('<','&lt;'); R=lambda x:f'<m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{esc(x)}</m:t></m:r>'
    def br(i):
        k=i+1;z=1
        while z: z+=(t[k]=='{')-(t[k]=='}'); k+=1
        return t[i+1:k-1],k
    buf=''
    while i<len(t):
        if t.startswith('\\f{',i):
            if buf:o+=R(buf);buf=''
            a,i=br(i+2);b,i=br(i); o+=f'<m:f><m:num>{om(a)}</m:num><m:den>{om(b)}</m:den></m:f>'
        elif t.startswith('_{',i) or t.startswith('^{',i):
            m=re.search(r'[A-Za-zα-ωΑ-Ω)0-9]+$',buf); pre=buf[:m.start()] if m else buf; ba=m.group() if m else ''
            if ba.endswith(')'): pre,ba=buf[:-1],')'
            if pre:o+=R(pre)
            u=t[i]; x,i=br(i+1); g,l=('sSub','sub') if u=='_' else ('sSup','sup'); o+=f'<m:{g}><m:e>{R(ba)}</m:e><m:{l}>{om(x)}</m:{l}></m:{g}>'; buf=''
        else: buf+=t[i]; i+=1
    return o+(R(buf) if buf else '')
def EQ(t):
    ch[3]+=1; p=d.add_paragraph(); p.paragraph_format.line_spacing=1.3; p.paragraph_format.tab_stops.add_tab_stop(Cm(8.25),TA.CENTER); p.paragraph_format.tab_stops.add_tab_stop(Cm(16.4),TA.RIGHT)
    p.add_run('\t'); p._p.append(parse_xml(f'<m:oMath xmlns:m="{M}" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">{om(t)}</m:oMath>')); p.add_run(f'\t({ch[0]}.{ch[3]})')
# ================= coperta
def C(t,z,b=False,sp=0,col=None):
    p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.space_before=Pt(sp); q=p.add_run(t); q.font.size=Pt(z); q.bold=b
    if col: q.font.color.rgb=RGBColor(*col)
TIT='Sistem kinetoterapeutic pentru exerciții de mers cu funcția de transfer din poziția șezând în picioare a persoanelor cu dizabilități locomotorii'
def ILU(p,f,w):
    p.alignment=AL.CENTER; p.paragraph_format.line_spacing=1; p.add_run().add_picture(os.path.join(F,f),width=Cm(w))
q0=d.sections[0]; ILU(q0.header.paragraphs[0],'ghid_antet.png',16); ILU(q0.footer.paragraphs[0],'ghid_subsol.png',16); q0.header_distance=Cm(.6); q0.footer_distance=Cm(.8)
C('UNIVERSITATEA TEHNICĂ DIN CLUJ-NAPOCA',18,True,40); C('FACULTATEA DE AUTOVEHICULE RUTIERE,',16,True); C('MECATRONICĂ ȘI MECANICĂ',16,True)
C('Memoriu Tehnic',36,True,34,(178,0,0)); C(TIT,17,True,14)
C('Proiect de semestru la disciplina',13,False,16); C('Mecatronica sistemelor biomedicale, tema nr. 4',13,True)
p=d.add_paragraph(); p.paragraph_format.space_before=Pt(30); runs(p,'**Coordonator:** Șef lucr. dr. ing. Alexandru IANOSI-ANDREEVA-DIMITROVA')
p=d.add_paragraph(); runs(p,'**Studenți:** Osama Mohamed Ibrahim AHMED'); p=d.add_paragraph(); p.paragraph_format.left_indent=Cm(2.05); runs(p,'Stefan ROȘCA')
C('Cluj-Napoca, anul universitar 2026–2027',12,False,22)
q=d.add_section(WD_SECTION.NEW_PAGE); geo(q); q.header.is_linked_to_previous=q.footer.is_linked_to_previous=False
def T0(t):
    p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.space_after=Pt(6); q=p.add_run(t); q.bold=True; q.font.size=Pt(14)
T0('Rezumat')
P(f'Proiectul tratează un sistem care ridică o persoană cu dizabilități locomotorii din șezând în picioare și îi susține apoi exercițiile de mers. Soluția combină un cadru mobil cu furcă acționată de un actuator liniar și un exoschelet cu patru articulații active (șold și genunchi). Pentru un pacient de 120 kg, forța maximă calculată în actuator este de {n(r["Fa_max"],0)} N, iar coeficientul de siguranță nominal minim al structurii este {n(r["c_min"],2)}. Au fost realizate modelul 3D și analiza FEM în SolidWorks, analiza mersului în OpenSim, simularea comenzii în Simulink, placa de control în KiCad și programele Arduino. În simulare, ridicarea durează 18 s, iar oprirea de urgență blochează mișcarea în mai puțin de 1 mm.')
T0('Abstract')
P('**Physiotherapy system for gait training with sit-to-stand transfer for people with locomotor disabilities.** '+f'The project covers a device that lifts a person with a locomotor disability from sitting to standing and then supports gait exercises. It combines a mobile frame, whose fork is driven by a linear actuator, with an exoskeleton that has four active joints (hips and knees). For a 120 kg patient the maximum computed actuator force is {n(r["Fa_max"],0).replace(",",".")} N and the minimum nominal structural safety factor is {n(r["c_min"],2).replace(",",".")}. The work includes a SolidWorks 3D model with finite element analysis, an OpenSim gait analysis, a Simulink simulation of the control system, a control board designed in KiCad and the Arduino firmware. In simulation the lift takes 18 s and an emergency stop halts the motion within 1 mm.')
T0('Cuprins'); d.paragraphs[-1].paragraph_format.page_break_before=True; fld(d.add_paragraph(),'TOC \\o "1-1" \\h \\z \\u')
# ================= sectiunea 2
q=d.add_section(WD_SECTION.NEW_PAGE); geo(q); q.header.is_linked_to_previous=q.footer.is_linked_to_previous=False
def antet(q,w):
    p=q.header.paragraphs[0]; p.paragraph_format.line_spacing=1
    for t in list(p.paragraph_format.tab_stops): pass
    pp=p._p.get_or_add_pPr(); tb=OxmlElement('w:tabs')
    for v,pos in(('clear',4680),('clear',9360),('right',int(w*567))): e=OxmlElement('w:tab'); e.set(qn('w:val'),v); e.set(qn('w:pos'),str(pos)); tb.append(e)
    pp.append(tb); z=p.add_run('Osama M. I. Ahmed, Stefan Roșca\t'); z.font.size=Pt(10); fld(p,'STYLEREF "Heading 1"',10)
    bd=OxmlElement('w:pBdr'); e=OxmlElement('w:bottom'); [e.set(qn('w:'+a),b) for a,b in(('val','single'),('sz','4'),('space','1'),('color','808080'))]; bd.append(e); pp.insert(1,bd)
    p=q.footer.paragraphs[0]; p.alignment=AL.CENTER; fld(p,'PAGE',11)
antet(q,16.5)
cap('Introducere și caiet de sarcini')
P('Trecerea din șezând în picioare și mersul sunt primele activități afectate de leziunile medulare, de accidentul vascular cerebral sau de slăbirea musculară. În recuperare, ele sunt exersate separat: un elevator ridică pacientul, apoi un alt echipament îl susține la mers. Fiecare mutare între echipamente cere efort din partea terapeutului și crește riscul de cădere.')
P('Tema cere un singur sistem care să realizeze ambele funcții. Scopul proiectului este dimensionarea mecanică, modelarea 3D, proiectarea electronicii și verificarea prin simulare a comenzii. Rezultatul este un proiect de concept: nu a fost construit un prototip și nu s-au făcut încercări cu persoane.')
TAB('Caietul de sarcini',[['Cerință','Valoare','Motiv'],['Masa maximă a pacientului','120 kg','acoperă majoritatea adulților'],['Înălțimea de calcul','1,90 m','segmente lungi, cupluri mari'],['Cursa verticală','500 mm (850–1350 mm)','șezând – în picioare'],['Durata ridicării','15–20 s','mișcare lentă, fără șocuri'],['Susținerea greutății la mers','minimum 30%','descarcă membrele inferioare'],['Alimentare','24 V, acumulator','tensiune redusă, fără cablu la mers'],['Coeficient de siguranță','≥ 2,5 față de curgere','structură care susține o persoană'],['Lățimea liberă între longeroane','≥ 700 mm','acces în jurul scaunului']],[5.5,5,6])
cap('Biomecanica ridicării și a mersului')
P('Ridicarea din șezând are patru faze [11]: aplecarea trunchiului, transferul impulsului la desprinderea de scaun, extensia și stabilizarea (figura 2.1a). O persoană cu forță musculară redusă se blochează de obicei la desprindere, când genunchii sunt puternic flexați și cuplurile articulare sunt mari. De aceea, cadrul preia aici întreaga greutate.')
P('Ciclul de mers al unui picior cuprinde sprijinul (aproximativ 60%) și balansul (aproximativ 40%) [12], ca în figura 2.1b. În sprijin contează descărcarea de greutate, iar în balans ghidarea șoldului și a genunchiului. Cele două nevoi corespund cadrului, respectiv exoscheletului.')
FIG('biomecanica.png','Fazele ridicării din șezând (a) și ale ciclului de mers (b)',13.5)
P('Din geometria modelului rezultă o condiție importantă: în poziția șezând, gleznele sunt cu 0,46 m în fața bazinului, iar furca ridică bazinul aproape vertical. Prin urmare, picioarele descărcate trebuie să alunece sub corp în timpul ridicării. Tălpile exoscheletului vor avea o suprafață cu frecare redusă, iar terapeutul supraveghează mișcarea.')
cap('Stadiul actual și alegerea soluției')
H('3.1. Stadiul actual',2)
P('Elevatoarele mobile pentru transfer ridică pacientul cu un braț acționat electric; cerințele lor sunt tratate în ISO 10535 [6]. Ele rezolvă transferul, dar nu ghidează mersul. Exoscheletele ghidează mersul, însă pun problema echilibrului pacientului.')
P('Tabelul 3.1 compară un dispozitiv comercial, un brevet și exoscheletele studiate. Figura 3.1 arată două soluții folosite în practică: un robot de mers fix, cu bandă și suspendarea greutății, și un exoschelet purtabil. Primul este sigur, dar legat de clinică; al doilea este mobil, dar lasă pacientul să își asigure echilibrul.')
FIG('foto_reale.png','Robotul Hocoma Lokomat (a) și un exoschelet purtabil (b)',12,src='fotografii externe, omise din versiunea publică.')
TAB('Lucrări și dispozitive existente',[['Lucrare','Soluția','Reglare','Observații'],['LiteGait [17]','dispozitiv comercial','–','greutate descărcată'],['Brevet US 9649243 [8]','cadru mobil, costum presurizat','cilindru pneumatic','ridicare și mers'],['Munadi ș.a. [9]','exoschelet, 6 grade de libertate','PID, acordat în Simulink','paraplegici, max. 80 kg'],['Sapiee ș.a. [20]','aluminiu, 3 articulații/picior','ref. sinusoidale și polinomiale','11,9 kg fără actuatoare'],['Gong ș.a. [16]','gleznă pasivă','PID și PID fuzzy','abatere maximă 0,7° / 0,6°'],['Chang ș.a. [14]','motoare și stimulare electrică','în buclă închisă, pe bandă','3 persoane sănătoase'],['**Proiectul nostru**','cadru mobil și exoschelet','PI la ridicare, PD la mers','ridicare și mers, 120 kg']],[3.7,4.4,4.5,3.9],9.5)
P('**Modelul NeuroGait** [18] este un model CAD extern, analizat în SolidWorks. Importul conține 304 componente, din care fac parte patru motoare cu encoder, la șolduri și la genunchi, gleznă pasivă și tije cu fante de reglare. Au fost măsurate 431 mm între genunchi și gleznă, dar 676 și 587 mm între șold și genunchi, la cele două picioare. Pentru un pacient de 1,90 m sunt necesari circa 466 mm, deci tijele coapsei trebuie scurtate. Modelul a fost apoi așezat pe cadrul nostru (figura 3.2): încape între brațele furcii și longeroane, fără interferențe. Prinderea de furcă nu este proiectată, iar piesele exoscheletului propriu au fost modelate separat.')
FIG('neurogait.png','Modelul NeuroGait (a) și montarea lui de probă pe cadrul proiectat (b, c)',12.5,src='(a) randare din pachetul NeuroGait [18]; (b), (c) prelucrare proprie după fișierul STEP [18].')
P('Din lucrările despre exoschelete au fost reținute trei idei: mișcarea în plan sagital, acționarea activă doar la șold și genunchi și reglarea cu reacție de poziție.')
H('3.2. Compararea variantelor',2)
FIG('variante.png','Schițele celor trei variante',10)
P('Cele trei variante sunt schițate în figura 3.3. Notele de la 1 la 5 sunt aprecierea autorilor, iar ponderile reflectă prioritatea dată siguranței și celor două funcții cerute.')
TAB('Compararea variantelor',[['Criteriu (pondere)','A. Cadru cu ham','B. Exoschelet','C. Cadru + exoschelet'],['Siguranța la cădere (0,30)','5','2','5'],['Transferul (0,25)','5','2','5'],['Ghidarea mersului (0,25)','2','4','5'],['Simplitate (0,10)','4','2','2'],['Cost (0,10)','4','2','2'],['**Total**','**4,05**','**2,50**','**4,40**']],[5.5,3.6,3.6,3.8])
P('S-a ales **varianta C**. Sarcinile sunt separate: cadrul preia integral ridicarea și asigurarea împotriva căderii, iar exoscheletul doar ghidează membrele la mers.')
H('3.3. Principiul de funcționare',2)
P('Sistemul se apropie de scaun cu longeroanele de o parte și de alta. Pacientul poartă hamul și exoscheletul, prinse de capetele furcii. Actuatorul rotește furca și ridică pacientul, apoi furca rămâne blocată, iar exoscheletul execută ciclul de mers în timp ce cadrul rulează. Schema de conexiuni este prezentată în figura 3.4: placa de control este alimentată direct din acumulator, iar motoarele numai prin contactorul K1.')
FIG('schema_conexiuni.png','Schema de conexiuni a sistemului (cu roșu: 24 V; masa este comună)',16)
cap('Proiectarea mecanică')
H('4.1. Cinematica mecanismului de ridicare',2)
P(f'Furca, de lungime L_{{b}} = 750 mm, este articulată în P la 1100 mm de podea. Actuatorul este prins în A (100; 500) mm și în B, la a = 250 mm de P (figura 4.1). Cursa de 500 mm este simetrică față de orizontală, deci furca se rotește cu ±{n(r["th_max"],2)}°, iar pacientul se deplasează orizontal numai {n(r["dx"]*1000,0)} mm.')
FIG('schema_cinematica.png','Schema cinematică a mecanismului de ridicare',8.8)
EQ('y = y_{P} + L_{b}·sin θ')
EQ('L = √[(a·cos θ − x_{A})^{2} + (y_{P} + a·sin θ − y_{A})^{2}]')
P(f'Lungimea actuatorului variază între {n(r["Lmin"]*1000,1)} și {n(r["Lmax"]*1000,1)} mm, deci cursa necesară este {n(r["cursa_nec"]*1000,1)} mm. Se alege o cursă de **200 mm**.')
H('4.2. Forța din actuator',2)
P('Furca ridică pacientul (M = 120 kg) și exoscheletul (m_{e} = 14,4 kg). Se aplică un coeficient dinamic k_{d} = 1,2:')
EQ(f'F = (M + m_{{e}})·g·k_{{d}} = (120 + 14,4)·9,81·1,2 = {n(r["F"],0)} N')
P(f'Din echilibrul momentelor față de P, cu G_{{f}} greutatea furcii ({n(mf)} kg, cu același coeficient) și b_{{a}} brațul forței actuatorului:')
EQ('F_{a} = \\f{F·L_{b}·cos θ + G_{f}·0,5·L_{b}·cos θ}{b_{a}}')
FIG('forta_actuator.png','Forța din actuator și lungimea lui pe durata ridicării',13)
P(f'Forța crește de la {n(r["Fa_min"],0)} N la maximum **{n(r["Fa_max"],0)} N**, în poziția în picioare. Verificarea independentă prin lucru mecanic virtual dă aceleași valori (figura 4.2). Se alege un actuator de **6000 N**; rezerva este de {n((r["c_act"]-1)*100,0)}% peste sarcina care include deja coeficientul dinamic. Cu rampe de 2 s și o durată de 18 s, viteza tijei este {n(r["v_act"]*1000,1)} mm/s, iar puterea mecanică {n(r["P_mec"],0)} W.')
H('4.3. Verificarea de rezistență',2)
P('Structura se execută din țeavă rectangulară S235 (R_{e} = 235 MPa). Tensiunea de încovoiere se calculează cu relația:')
EQ('σ = \\f{M_{i}}{W},   W = \\f{b·h^{3} − (b − 2t)·(h − 2t)^{3}}{6·h}')
P('Calculul analitic a fost verificat cu un model propriu de cadru plan, cu elemente de tip bară Euler–Bernoulli, scris în MATLAB. Modelul include și efectul forțelor axiale. Concentrările de tensiune din îmbinări sunt tratate separat, prin FEM (secțiunea 4.8).')
z=lambda v:n(235/v,2)
TAB('Tensiuni și coeficienți de siguranță (furcă orizontală)',[['Element','Secțiune [mm]','Analitic [MPa]','Model cu bare [MPa]','Coeficient minim'],
 ['Brațele furcii','2 × 50×30×3',n(r['s_f']),n(r['fe_s_f']),z(max(r['s_f'],r['fe_s_f']))],['Plăcile furcii','2 × 60×8',n(r['s_pl']),n(r['fe_s_pl']),z(max(r['s_pl'],r['fe_s_pl']))],['Traversa furcii','50×50×4',n(r['s_tr_ech']),'–',z(r['s_tr_ech'])],['Coloana','80×60×4',n(r['s_c']),n(r['fe_s_c']),z(max(r['s_c'],r['fe_s_c']))],['Longeroanele','2 × 60×40×3','–',n(r['fe_s_b']),z(r['fe_s_b'])]],[4.3,3.2,2.8,3.4,2.8])
P(f'Coeficientul minim al profilelor este {n(r["c_min"],2)}, peste valoarea impusă de 2,5, iar săgeata la capătul furcii este {n(r["fe_u"],1)} mm. Tabelul 4.2 conține verificările îmbinărilor și ale exoscheletului. Bolțurile se calculează la încovoiere după EN 1993-1-8 [2]:')
EQ('M = \\f{F_{a}}{8}·(b + 4c + 2a),   σ = \\f{32·M}{π·d^{3}}')
P(f'unde b = 30 mm este lățimea ochiului actuatorului, a = 8 mm grosimea plăcii, iar c jocul dintre ele. În prima variantă, jocul de 27 mm la bolțul superior dădea {n(r["sig_b0"],0)} MPa, aproape de limita de curgere a clasei 8.8 (640 MPa). S-au adăugat urechi interioare la furcă și la coloană, care reduc jocul la 2 mm, și s-a ales clasa 10.9 (900 MPa), astfel încât bolțul să reziste și dacă sarcina trece numai prin plăcile exterioare. Tija (λ = {n(r["lambda"],0)}) se verifică la flambaj cu relația Tetmajer, σ_{{cr}} = 310 − 1,14·λ.')
Z=lambda q,w,a:[q,w,n(a[0],0),n(a[1],0),n(a[1]/a[0],1)]
TAB('Verificarea îmbinărilor, a tijei și a exoscheletului',[['Element','Solicitare','Calculat','Admis','Raport'],Z('Bolț actuator M12, 10.9','forfecare dublă [MPa]',(r['tau_a'],r['tau_adm'])),Z('Același, cu urechile interioare','încovoiere [MPa]',(r['sig_b'],900)),Z('Același, numai plăcile exterioare','încovoiere [MPa]',(r['sig_b0'],900)),Z('Bolț articulație P','încovoiere [MPa]',(r['sig_bp'],900)),Z('Ureche de 8 mm','strivire [MPa]',(r['sig_str_pl'],235)),Z('Sudură braț – traversă, a = 3 mm','încovoiere și forfecare [MPa]',(r['sud_br'],r['sud_adm'])),Z('Sudură coloană – bază, a = 3 mm','încovoiere și compresiune [MPa]',(r['sud_col'],r['sud_adm'])),Z('Plăcile furcii','oboseală, 40 000 de cicluri [MPa]',(max(r['s_pl'],r['fe_s_pl']),r['ob_adm36'])),Z('Tija actuatorului Ø20','flambaj [N]',(r['Fa_max'],r['Fcr'])),Z('Coapsa exoscheletului 44×6','încovoiere, 60 N·m [MPa]',(r['s_coapsa'],276)),Z('Gamba exoscheletului 40×6','încovoiere, 45 N·m [MPa]',(r['s_gamba'],276))],[5.2,5.3,2,2,2],10)
P('La suduri, valoarea admisă este cea din metoda simplificată [2]. La oboseală s-au considerat 10 ani de folosire, cu 16 curse pe zi, și cea mai slabă categorie de detaliu, 36, cu coeficientul parțial 1,35 [3]. Exoscheletul este din aluminiu 6061-T6 (276 MPa).')
H('4.4. Stabilitatea, roțile și frânele',2)
P('Unghiul de răsturnare rezultă din poziția centrului de greutate comun (x_{G}, y_{G}) și distanța d până la muchia de sprijin: β = arctg(d / y_{G}). Centrul de greutate al pacientului a fost considerat la 0,80 m (șezând) și 1,05 m (în picioare).')
TAB('Unghiuri limită de răsturnare',[['Poziția','y_{G} [m]','Lateral [°]','Spre pacient [°]','Spre coloană [°]'],['Șezând',n(r['yg_sez'],2),n(r['lat_sez']),n(r['fata_sez']),n(r['spate_sez'])],['În picioare',n(r['yg_pic'],2),n(r['lat_pic']),n(r['fata_pic']),n(r['spate_pic'])]],[3.5,2.6,3.3,3.6,3.5])
P(f'Cazul cel mai defavorabil este cel lateral, în picioare: {n(r["lat_pic"])}°. Decelerația limită la frânare este {n(r["a_fr"])} m/s², fără a include balansul pacientului.')
P(f'Pe o roată din față revin {n(r["R_f"],0)} N, iar pe una din spate {n(r["R_s"],0)} N. Cu un coeficient de 1,2 pentru denivelări, roata cea mai încărcată cere o capacitate de {n(r["cap_r"],0)} kg; se aleg roți pivotante Ø75 mm, de 75 kg, toate cu frână. Pe o rampă de 5°, frânele trebuie să rețină {n(r["F_rampa"],0)} N, adică un coeficient de aderență de numai {n(r["mu_nec"],2)}. Frânele se blochează înainte de ridicare.')
H('4.5. Cinematica mersului în OpenSim',2)
Mo=os_['M']; Li=os_['lim']; G_=lambda a:f'{n(Li[a][0])}…{n(Li[a][1])}'; Q_=lambda a:f'{n(Mo[a][0],2)}…{n(Mo[a][1],2)}'; mx=lambda a:max(map(abs,Mo[a]))*120*.7
P('Referința de mers a fost obținută cu OpenSim 4.6, pe modelul musculo-scheletic Gait2392 [1], cu 23 de coordonate și 92 de actuatoare musculare. S-au folosit datele publice ale unui subiect sănătos de 72,6 kg [19]: traiectoriile a 39 de markeri și forțele de reacțiune cu solul. Modelul este furnizat gata scalat la acest subiect; în proiect au fost rulați trei pași:')
BL('**cinematica inversă** (IK): unghiurile care minimizează suma ponderată a pătratelor distanțelor dintre markerii măsurați și cei ai modelului (figura 4.3);','**dinamica inversă** (ID): momentele articulare, din unghiuri și din forțele cu solul (figura 4.4);',f'**referința**: un ciclu complet ({n(os_["T"],3)} s, sprijin {n(os_["sprijin"]*100,0)}%), aproximat cu o serie Fourier de șase armonici și încetinit la 2,4 s.')
FIG('opensim_model.png','Modelul Gait2392 în cinci momente ale ciclului, după cinematica inversă',14,src='prelucrare proprie; model Delp ș.a. [1], date opensim-models [19].')
FIG('opensim_unghiuri.png','Unghiurile și momentele articulare calculate în OpenSim',13.5)
TAB('Rezultatele OpenSim pentru piciorul drept',[['Articulația','Unghi [°]','Moment [N·m/kg]','Abaterea seriei Fourier [°]'],['Șold (flexie +)',G_('sold'),Q_('sold'),n(os_['rms_fourier']['sold'],2)],['Genunchi (flexie +)',G_('genunchi'),Q_('genunchi'),n(os_['rms_fourier']['genunchi'],2)],['Gleznă (dorsiflexie +)',G_('glezna'),Q_('glezna'),'–, pasivă în proiect']],[4.2,3.7,4.1,4.5],10)
P(f'Abaterea medie pătratică a markerilor este {n(os_["rms_markeri_mm"],0)} mm, iar cea maximă {n(os_["max_markeri_mm"],0)} mm. Față de soluția publicată împreună cu modelul, unghiurile diferă cu cel mult 1,2°. Aceeași serie Fourier este folosită în MATLAB, în Simulink, în programele Arduino și în animația din SolidWorks. Datele provin de la un singur subiect sănătos, deci amplitudinea trebuie adaptată fiecărui pacient.')
H('4.6. Dimensionarea exoscheletului',2)
P('Fiecare picior este tratat ca un pendul dublu în plan sagital. Masele și lungimile segmentelor provin din proporțiile antropometrice ale lui Winter [12], pentru M = 120 kg și H = 1,90 m. Mișcarea este referința din OpenSim, cu ciclul de 2,4 s.')
P(f'În sprijin, cu 30% din greutate susținută de cadru, reacțiunea este N = 0,7·M·g = {n(r["N"],0)} N. S-a presupus că ea trece la 50 mm de șold și la 40 mm de genunchi.')
TAB('Cuplurile articulare [N·m]',[['Articulația','Balans','Sprijin','Necesar (×1,25)','Ales','Turație max. [rot/min]'],['Șold',n(r['Mh_bal']),n(r['Mh_spr']),n(r['Mh']),'60',n(r['wh'])],['Genunchi',n(r['Mk_bal']),n(r['Mk_spr']),n(r['Mk']),'45',n(r['wk'])]],[2.7,2.2,2.2,3.3,1.8,4.3])
P(f'Pentru comparație, momentele din OpenSim, raportate la 120 kg cu 30% descărcare, ar fi de cel mult {n(mx("sold"),0)} N·m la șold și {n(mx("genunchi"),0)} N·m la genunchi, la viteza normală de mers. Motoarele alese acoperă {n(6000/mx("sold"),0)}%, respectiv {n(4500/mx("genunchi"),0)}% din ele. Exoscheletul asistă deci mersul și nu înlocuiește complet forța pacientului; pentru o persoană fără forță musculară trebuie mărită descărcarea de greutate.')
H('4.7. Modelul 3D',2)
P(f'Modelul a fost realizat în SolidWorks din 18 piese distincte și cuprinde două ansambluri, câte unul pentru fiecare poziție, cu {an["sezand"]["n"]} de componente (figura 4.5). Verificarea de interferență nu a găsit suprapuneri în niciuna dintre poziții. Cadrul cântărește {n(an["sezand"]["m_cadru"])} kg, iar exoscheletul {n(an["sezand"]["m_exo"])} kg, din care 8 kg sunt cele patru motoreductoare, cu masa presupusă de 2 kg fiecare. Aceste mase au fost reintroduse în calculele de mai sus.')
P('Desenul de ansamblu, cu vederile și cotele principale, este în Anexa 2, iar desenele de execuție pentru bază, coloană și furcă sunt livrate ca fișiere separate. Animația ciclului șezând – ridicare – mers – coborâre însoțește proiectul.')
FIG('cad_izo.png','Ansamblul 3D: șezând (stânga) și în picioare (dreapta)',10.5)
H('4.8. Analiza cu elemente finite și optimizarea',2)
ff,fc,f0,c0,f7=fem('furca_10'),fem('coloana_10'),fem('furca_initial_10'),fem('coloana_initial_10'),fem('furca_12')
fb,b0=fem('baza_14'),fem('baza_initial_14')
P(f'Furca, coloana și baza au fost analizate static în SolidWorks Simulation, cu elemente tetraedrice de ordinul doi, de 10 mm (14 mm la bază), și forțele din secțiunea 4.2 pentru furca orizontală, inclusiv greutatea furcii. Furca este articulată în P și rezemată vertical la bolțul actuatorului; coloana este încastrată la partea de jos; baza, sudată cu coloana, este rezemată la cele patru roți. Constantele elastice sunt cele ale oțelului AISI 1020 din bibliotecă, iar rezultatele se compară cu limita de curgere a oțelului S235, 235 MPa.')
P(f'Prima variantă a furcii avea vârfuri de {n(f0["vm_max"],0)} MPa, peste limita de curgere, la îmbinările traversei cu brațele și cu plăcile. Furca a fost întărită cu diafragme sudate în traversă, plăci la colțuri și bucșe la bolțul actuatorului, iar coloana cu bolț străpuns și urechi mai înalte. La bază, traversa de sub coloană a fost lățită de la 40 la 80 mm, astfel încât pereții coloanei să se sprijine pe pereții ei.')
TAB('Rezultatele FEM înainte și după optimizare',[['Piesă','σ_{max} inițial [MPa]','σ_{max} final [MPa]','Deplasare finală [mm]','c local'],['Furca',n(f0['vm_max'],0),n(ff['vm_max'],0),n(ff['u_max'],1),n(235/ff['vm_max'],2)],['Coloana',n(c0['vm_max'],0),n(fc['vm_max'],0),n(fc['u_max'],1),n(235/fc['vm_max'],2)],['Baza cu coloana',n(b0['vm_max'],0),n(fb['vm_max'],0),n(fb['u_max'],1),n(235/fb['vm_max'],2)]],[3,3.6,3.5,3.7,2.7])
P(f'Vârfurile rămase sunt locale, la bolțuri și la colțurile sudurilor. Cu o rețea de 12 mm în loc de 10 mm, maximul furcii este {n(f7["vm_max"],0)} MPa.')
P(f'Structura a fost apoi analizată ca **ansamblu**: cadrul (baza sudată cu coloana), furca și actuatorul, blocat de șurubul cu autofrânare, în poziția cu furca orizontală. Articulația P și cele două prinderi ale actuatorului sunt modelate cu conectori de tip bolț, iar cadrul se sprijină pe cele patru roți. Forța de {n(ANF,0)} N, care include exoscheletul, coeficientul dinamic și partea din greutatea furcii care revine capătului, acționează la prinderile hamului. Rețeaua are {f'{ang["noduri"]:,}'.replace(',','.')} de noduri.')
TAB('Analiza ansamblului cu furca orizontală',[['Componentă','σ_{max} [MPa]','99,9% din noduri sub [MPa]','c = 235/σ_{max}']]+[[a,n(anp[k]['vm'],0),n(anp[k]['p999'],0),n(235/anp[k]['vm'],2)] for a,k in(('Baza cu coloana','baza+coloana'),('Furca','furca'),('Actuatorul','actuator'))],[4.5,3.5,5,3.5])
FIG('fem_ansamblu.png','Tensiunea von Mises în ansamblu: (a) vedere izometrică; (b) vedere laterală',11.5)
P(f'Suma reacțiunilor la roți este egală cu forța aplicată, iar conectorii dau în actuator {n(ang["Fa_A"],0)} N la ambele capete, adică exact valoarea din calculul analitic ({n(r["fe_Fa"],0)} N). Maximul de {n(ang["vm_max"],0)} MPa ({n(an12["vm_max"],0)} MPa cu elemente de 12 mm în loc de 14 mm) este un vârf local, dependent de rețea, sub limita de 235 MPa; la 14 mm apare la prinderea roților din spate; coeficientul de 2,5 este atins nominal, nu și în acest punct. Capătul furcii coboară cu {n(ang["u_max"],1)} mm, mai mult decât în modelul plan ({n(r["fe_u"],1)} mm), care nu include torsiunea traverselor. Exoscheletul intră în model numai ca sarcină, iar suporturile, bateria și carcasele nu sunt incluse. La bolțul superior, plăcile exterioare preiau {n(100*(ang["conectori"]["B 48"][1]+ang["conectori"]["B -48"][1])/sum(v[1] for k,v in ang["conectori"].items() if k[0]=="B"),0)}% din sarcina verticală, deci cazul defavorabil din tabelul 4.2 este cel realist, iar clasa 10.9 este necesară.')
cap('Acționarea, senzorii și electronica')
H('5.1. Structura plăcii de control',2)
P('Placa conține numai comanda. Driverele de putere sunt module externe, astfel încât curenții mari nu trec prin cablaj. Schema completă este în Anexa 1: toate componentele sunt legate prin fire, iar masa este reprezentată prin simboluri GND. Componentele principale sunt modulul ESP32-WROOM-32E [15], convertorul LM2596 [21], transceiverul SN65HVD230 [22] și amplificatorul HX711 [13].')
TAB('Blocurile plăcii și pinii folosiți în programul Arduino',[['Bloc','Componente','Pini ESP32 (GPIO)','Rol'],['Alimentare','F1, D1, D2, LM2596S-5, AMS1117-3.3','–','24 V → 5 V → 3,3 V, protecții'],['Comunicație','SN65HVD230, NUP2105L','16 RX, 17 TX','CAN către 4 drivere articulare'],['Greutate','HX711, conector celulă','18 SCK, 19 DT','greutate, suprasarcină'],['Urgență','PC817, IRLML0060, D5','21 citire, 22 contactor','lanțul de oprire K1'],['Actuator','J4, J5, filtre RC','25 PWM, 26 DIR, 27 EN, 34 curent, 35 poziție','comanda și reacția ridicării'],['Limitatoare, butoane','J6, J7','36, 39; 32 Sus, 33 Jos, 23 Mers','capete de cursă, comenzi'],['Semnalizare','LED-uri, buzzer','4 verde, 14 roșu, 13 sunet','starea sistemului']],[2.7,4.7,4.9,4.2],10)
P('Comunicația CAN a fost aleasă deoarece cinci motoare cu semnale PWM, sens și encoder ar depăși numărul de pini ai microcontrolerului. Amplificatorul HX711 lucrează la 80 de eșantioane pe secundă, pentru detectarea rapidă a suprasarcinii.')
H('5.2. Lanțul de siguranță',2)
P('Butonul de urgență, normal închis, este înseriat cu bobina contactorului K1. La apăsare, alimentarea motoarelor se întrerupe **prin hardware**, indiferent de starea programului. Microcontrolerul doar citește starea prin optocuplor. El poate și deschide contactorul, iar o rezistență la masă ține tranzistorul blocat în timpul resetării. Lanțul are un singur canal; pentru un produs medical ar fi necesar unul redundant, conform analizei de risc. Pentru certificare s-ar aplica Regulamentul (UE) 2017/745 [10], cerințele generale din IEC 60601-1 [4] și cele pentru roboți de reabilitare din IEC 80601-2-78 [5].')
H('5.3. Cablajul imprimat',2)
P(f'Cablajul are două straturi și 120 × 92 mm, cu plan de masă pe ambele fețe. Conține {pcb["comp"]} de componente și {pcb["nets"]} de rețele. Traseele de 24 V și 5 V au 0,9 mm, cele de 3,3 V au 0,45 mm, iar cele de semnal 0,25 mm. Antena modulului ESP32 depășește marginea plăcii, pentru a nu fi ecranată de cupru. Găurile termice de sub modul au 0,2 mm, deci producătorul plăcii trebuie să accepte acest diametru; celelalte găuri au cel puțin 0,3 mm. Placa asamblată și traseele sunt prezentate în figura 5.1.')
FIG('pcb_complet.png','Placa de control: vedere 3D (a) și traseele de pe cele două fețe (b)',16)
P(f'Verificările din KiCad sunt curate: {pcb["err"]} erori și {pcb["warn"]} avertismente la regulile electrice (ERC) și de proiectare (DRC), {pcb["unc"]} conexiuni nerutate, {pcb["par"]} diferențe între schemă și cablaj, {pcb["m3d"]} din {pcb["comp"]} componente cu model 3D.')
H('5.4. Bilanțul energetic',2)
P(f'Parametrii actuatorului sunt echivalenți și presupuși: 18 mm/s în gol la 24 V, randament 0,40, R = 0,60 Ω. Ei trebuie înlocuiți cu fișa tehnică a modelului cumpărat. La sarcina maximă rezultă {n(r["I_max"])} A și {n(r["U_max"])} V, adică {n(r["P_el"],0)} W, valoare acoperită de o siguranță de 15 A și un driver de minimum 20 A. O cursă consumă aproximativ {n(r["E_rid"],1)} Wh.')
P(f'Exoscheletul consumă estimativ {n(r["P_exo"],0)} W la mers. O ședință cu două curse și 30 de minute de mers cere {n(r["E_sed"],0)} Wh. Acumulatorul de 24 V, 20 Ah oferă {n(r["E_b"],0)} Wh utilizabili, deci **{r["n_sed"]} ședințe** la o încărcare.')
cap('Controlul și simularea')
H('6.1. Algoritmul și programul',2)
P('Automatul are cinci stări: Repaus, Ridicare, Mers, Coborâre și Avarie (figura 6.1). Butoanele Sus și Jos pornesc ridicarea și coborârea, iar capetele de cursă le încheie. Trecerea în Avarie este posibilă din orice stare, la oprire de urgență, suprasarcină sau curent peste 15 A, iar ieșirea din ea se face numai prin repornire, după verificarea de către terapeut. Greutatea și celula de sarcină se verifică numai în afara stării Repaus.')
FIG('organigrama_reala.png','Organigrama programului ESP32 (s – poziția tijei, I – curentul actuatorului, exo. – exoscheletul)',16.4)
P('Programul plăcii este un sketch Arduino (C++) pentru ESP32, cu aceleași relații ca modelul Simulink; el ocupă 23% din memorie. Logica, separată de partea hardware, a fost testată pe calculator împreună cu modelul actuatorului, în opt scenarii: trei mase de pacient, suprasarcină, oprire de urgență, pornirea exoscheletului, pierderea comunicației CAN și defectarea celulei de sarcină. Toate au avut rezultatul așteptat. Programul nu a fost încercat pe placa reală, iar protocolul driverelor este presupus.')
H('6.2. Macheta Arduino',2)
P('Pentru demonstrarea funcțiilor fără pacient a fost pregătit un al doilea sketch, pentru Arduino UNO, cu cinci servomotoare de modelism (figura 6.2). El păstrează aceleași stări, curba de mers din OpenSim și oprirea de urgență, iar potențiometrul reglează durata ciclului între 2 și 6 s. Servomotoarele au alimentare separată, cu masa comună. Sketch-ul se compilează, ocupă 22% din memorie și a trecut nouă verificări pe calculator; macheta nu a fost încă asamblată.')
FIG('macheta_arduino.png','Schema de conexiuni a machetei cu Arduino UNO, realizată în Cirkit Designer',12)
P('Schema și programul (anexa 3) au fost încercate împreună în simulatorul Cirkit Designer, apăsând butoanele ca pe macheta reală (figura 6.3). Ridicarea și coborârea durează câte 6 s. La mers, genunchiul ajunge la 69,6°, ca în referința din OpenSim, iar ciclul durează 4,0 s, cât impune potențiometrul la jumătatea cursei. La apăsarea opririi de urgență, sistemul trece în Avarie, servomotoarele rămân pe loc, se aprinde LED-ul roșu, iar butonul Sus este ignorat. Simularea confirmă legăturile și logica, dar nu și sarcinile mecanice sau consumul servomotoarelor.')
FIG('sim_macheta.png','Simularea machetei: (a)–(c) starea schemei; jos, unghiurile de mers trimise de program',13.5)
p=d.add_paragraph(); p.alignment=AL.JUSTIFY; runs(p,'Înregistrarea simulării (42 s): '); LINK(p,VIDEO[0],VIDEO[1])
H('6.3. Simularea ridicării',2)
P('Modelul Simulink (figura 6.4) conține regulatorul discret la 1 ms (viteză PI, cu corecție de poziție), motorul cu șurub cu autoblocare și mecanismul cu forța variabilă calculată în capitolul 4. Sarcina din simulare este cea reală, fără coeficientul k_{d}.')
e=s['rid']; P(f'Cât timp pacientul stă pe scaun, celula nu îi poate măsura greutatea. De aceea, suprasarcina se verifică în timpul ridicării, după scăderea masei exoscheletului; s-a presupus că hamul preia greutatea liniar, pe primii 10 mm ai cursei tijei. La 150 kg, limita de 132 kg este depășită după {n(e[3]["t_rid"],1)} s, iar sistemul se oprește cu pacientul ridicat numai {n(e[3]["h_max"]-850,0)} mm (figura 6.5 și tabelul 6.1).')
FIG2(('sim_ridicare_schema.png','Modelul Simulink al ridicării',7.3),('sim_ridicare.png','Răspunsul în cinci scenarii (curbele de înălțime pentru 60, 90 și 120 kg se suprapun)',8.3))
e=s['rid']; g=lambda k:[e[k]['nume'],n(e[k]['imax'],2),n(e[k]['umax'],1),n(e[k]['emax_mm'],2)]
TAB('Rezultatele simulării ridicării',[['Scenariu','Curent maxim [A]','Tensiune maximă [V]','Eroare max. a tijei [mm]','Rezultat'],g(0)+['ciclu complet'],g(1)+['ciclu complet'],g(2)+['ciclu complet'],['Suprasarcină, 150 kg',n(e[3]['imax'],2),n(e[3]['umax'],1),n(e[3]['emax_mm'],2),'oprire, Avarie'],['Urgență la t = 8 s, 120 kg',n(e[4]['imax'],2),n(e[4]['umax'],1),n(e[4]['emax_mm'],2),'oprire, Avarie']],[4.3,2.7,3,3.3,3.2])
P(f'La oprirea de urgență, pacientul se mai deplasează {n(s["estop_mm"],1)} mm, apoi furca este ținută de șurubul cu autoblocare. Modelul arată și o alunecare lentă, de circa 1 mm în 40 s; ea provine din aproximarea continuă a frecării, nu dintr-un efect fizic modelat.')
H('6.4. Simularea exoscheletului',2)
P('Al doilea model urmărește traiectoria de mers cu un regulator PD cu compensarea gravitației și cu limitare la 60, respectiv 45 N·m (figura 6.6). Piciorul este simulat ca pendul dublu liber, fără contact cu solul, deci rezultatul validează urmărirea în balans, nu mersul complet.')
x=s['exo']; P(f'Abaterea medie pătratică este {n(x["rms"][0],2)}° la șold și {n(x["rms"][1],2)}° la genunchi, iar cea maximă {n(x["emax"][0],1)}°, respectiv {n(x["emax"][1],1)}°. Cuplurile maxime, {n(x["Tmax"][0],0)} și {n(x["Tmax"][1],0)} N·m, rămân sub limitele alese.')
FIG('sim_exoschelet.png','Urmărirea traiectoriei de mers și cuplurile de comandă',7.8)
cap('Siguranță, riscuri și costuri')
H('7.1. Analiza riscurilor',2)
P('Analiza este una preliminară, inspirată de abordarea din ISO 14971 [7]. Frânele și opritoarele mecanice nu sunt încă detaliate în modelul 3D.')
TAB('Riscuri și măsuri',[['Pericol','Măsură prevăzută'],['Căderea pacientului','ham prins de furcă, șurub cu autoblocare'],['Mișcare necomandată','oprire de urgență hardware, contactor deschis la resetare'],['Suprasarcină','măsurarea greutății, limită 132 kg, limită de curent 15 A'],['Răsturnare',f'unghi limită {n(r["lat_pic"])}°, roți cu frână în timpul ridicării'],['Pană de curent cu pacientul ridicat','actuator ales obligatoriu cu coborâre manuală de urgență'],['Depășirea amplitudinii articulare','opritoare mecanice la șold și genunchi, limitare de cuplu']],[6,10.5])
H('7.2. Devizul estimativ',2)
P(f'Devizul (tabelul 7.2) cuprinde numai materialele și componentele unui prototip, fără manoperă și certificare. Prețurile marcate cu „ofertă” au fost găsite online în decembrie 2026, celelalte sunt estimări. S-au folosit cursuri aproximative de 5,1 lei/EUR și 4,5 lei/USD.')
lei=lambda v:f'{v:,}'.replace(',','.')
TAB('Deviz estimativ pentru un prototip',[['Reper','Buc.','Preț [lei]','Total [lei]','Sursa']]+[[a,str(b),lei(c),lei(t),q] for a,b,c,t,q in dev['r']]+[['Rezervă 15%','','',lei(dev['rez']),''],['**Total**','','','**'+lei(dev['tot'])+'**','']],[8.9,1.2,1.9,2.1,2.4],9.5)
cap('Concluzii'); d.paragraphs[-1].paragraph_format.page_break_before=True
P('Sistemul proiectat realizează ambele funcții cerute de temă cu un singur echipament. Comparația cu cerințele este următoarea:')
TAB('Cerințe și rezultate',[['Cerință','Impus','Obținut'],['Masa pacientului','120 kg','120 kg, plus exoscheletul de 14,4 kg'],['Cursa verticală','500 mm','500 mm'],['Durata ridicării','15–20 s','18 s'],['Coeficient de siguranță','≥ 2,5',f'{n(r["c_min"],2)} nominal; {n(235/max(ff["vm_max"],fc["vm_max"],fb["vm_max"],ang["vm_max"]),2)} local, la îmbinări; {n(r["c_bolt"],1)} la bolțul actuatorului, dacă lucrează numai plăcile exterioare'],['Lățimea liberă','≥ 700 mm','760 mm'],['Susținerea la mers','≥ 30%','30% în calcul; urmărită cu celula de sarcină']],[5.5,4,7])
P(f'Cea mai importantă observație este că exoscheletul trebuie inclus în sarcina de ridicare: cu masa lui, forța din actuator crește cu {n(r["spor_exo"],1)}%. A doua este că analiza FEM a schimbat proiectul: furca și baza, corecte după calculul cu bare, trebuiau întărite la îmbinări. În opinia noastră, separarea funcțiilor între cadru și exoschelet este principalul avantaj al soluției, deoarece pacientul rămâne susținut chiar dacă exoscheletul se oprește.')
P(f'Proiectul are limite clare: parametrii actuatorului și masa motoreductoarelor sunt presupuse, traiectoriile de mers provin de la un singur subiect sănătos, motoarele acoperă numai {n(6000/mx("sold"),0)}% (șold) și {n(4500/mx("genunchi"),0)}% (genunchi) din momentele unui mers sănătos la 120 kg, modelul de mers nu include contactul cu solul, iar programul nu a fost încercat pe hardware. Ca direcții de continuare propunem alegerea componentelor din cataloage, verificarea detaliată la oboseală a sudurilor, reglarea dinamică a susținerii greutății și încercarea unui prototip cu manechin, înaintea oricărui test cu persoane.')
p=H('Bibliografie'); p.paragraph_format.page_break_before=True
BIB=['Delp, S. L., Loan, J. P., Hoy, M. G., Zajac, F. E., Topp, E. L., Rosen, J. M., An Interactive Graphics-Based Model of the Lower Extremity to Study Orthopaedic Surgical Procedures, IEEE Transactions on Biomedical Engineering, Vol. 37, pag. 757–767, 1990.', 'EN 1993-1-8, Eurocode 3: Design of steel structures – Part 1-8: Design of joints.', 'EN 1993-1-9, Eurocode 3: Design of steel structures – Part 1-9: Fatigue.', 'IEC 60601-1, Medical electrical equipment – General requirements for basic safety and essential performance.', 'IEC 80601-2-78, Medical electrical equipment – Requirements for medical robots for rehabilitation, assessment, compensation or alleviation.', 'ISO 10535, Hoists for the transfer of persons – Requirements and test methods.', 'ISO 14971, Medical devices – Application of risk management to medical devices.', 'Johnson, D. E., Hauck, J. A., Osland, O., Johnson, M. T., Bobgan, P. M., Body Lift-Assist Walker Device, brevet US 9649243 B2, 2017.', 'Munadi, Nasir, M. S., Ariyanto, M., Iskandar, N., Setiawan, J. D., Design and Simulation of PID Controller for Lower Limb Exoskeleton Robot, AIP Conference Proceedings, Vol. 1983, Art. 060008, 2018, doi: 10.1063/1.5046300.', 'Parlamentul European și Consiliul UE, Regulamentul (UE) 2017/745 privind dispozitivele medicale.', 'Schenkman, M., Berger, R. A., Riley, P. O., Mann, R. W., Hodge, W. A., Whole-Body Movements During Rising to Standing from Sitting, Physical Therapy, Vol. 70, Nr. 10, pag. 638–648, 1990.', 'Winter, D. A., Biomechanics and Motor Control of Human Movement, ediția a 4-a, Editura Wiley, Hoboken, SUA, 2009.', 'Avia Semiconductor, HX711 – 24-Bit Analog-to-Digital Converter for Weigh Scales, fișă tehnică.', 'Chang, C.-H., Casas, J., Brose, S. W., Duenas, V. H., Closed-Loop Torque and Kinematic Control of a Hybrid Lower-Limb Exoskeleton for Treadmill Walking, Frontiers in Robotics and AI, Vol. 8, Art. 702860, 2022, doi: 10.3389/frobt.2021.702860.', 'Espressif Systems, ESP32-WROOM-32E Datasheet, fișă tehnică.', 'Gong, R., Li, R., Zuo, S., Design and Control of Lower Limb Rehabilitation Exoskeleton Based on Simulink, Academic Journal of Engineering and Technology Science, Vol. 7, Nr. 4, pag. 53–64, 2024, doi: 10.25236/AJETS.2024.070409.', 'Mobility Research, Inc., LiteGait, înregistrare în baza de date AccessGUDID, cod 00850040235012.', 'NeuroGait, model CAD de exoschelet pentru membrele inferioare, fișier STEP, 2024.', 'OpenSim, opensim-models, modelul și datele Gait2392, github.com/opensim-org/opensim-models.', 'Sapiee, M. R., Marhaban, M. H. M., Miskon, M. F., Ishak, A. J., Walking Simulation Model of Lower Limb Exoskeleton Robot Design, Journal of Mechanical Engineering and Sciences, Vol. 14, Nr. 3, pag. 7071–7081, 2020, doi: 10.15282/jmes.14.3.2020.09.0554.', 'Texas Instruments, LM2596 SIMPLE SWITCHER Power Converter, fișă tehnică.', 'Texas Instruments, SN65HVD230 3.3-V CAN Bus Transceivers, fișă tehnică.']; NT=12
for i,t in enumerate(BIB,1):
    if i in(1,NT+1): z=d.add_paragraph(); z.paragraph_format.space_before=Pt(4); z.paragraph_format.keep_with_next=True; z.paragraph_format.line_spacing=1.15; runs(z,'**'+('Materiale tipărite' if i==1 else 'Surse electronice')+'**')
    p=d.add_paragraph(); p.alignment=AL.JUSTIFY; p.paragraph_format.left_indent=Cm(1); p.paragraph_format.first_line_indent=Cm(-1); p.paragraph_format.line_spacing=1; p.paragraph_format.tab_stops.add_tab_stop(Cm(1)); p.add_run(f'[{i}]\t{t}').font.size=Pt(11)
q=d.add_section(WD_SECTION.NEW_PAGE); geo(q,True); q.header.is_linked_to_previous=q.footer.is_linked_to_previous=False; antet(q,25.2)
p=H('Anexa 1. Schema electrică a plăcii de control'); p.paragraph_format.space_before=Pt(0)
FIG('schema_electrica.png','Schema electrică completă, cu toate legăturile prin fire (planșa mare: kicad/placa_control_schema.pdf)',25.2,num='A1.1')
q=d.add_section(WD_SECTION.NEW_PAGE); geo(q,True); q.header.is_linked_to_previous=q.footer.is_linked_to_previous=False; antet(q,25.2)
p=H('Anexa 2. Desenul de ansamblu'); p.paragraph_format.space_before=Pt(0)
FIG('desen_ansamblu.png','Desen de ansamblu (format original A3)',21,num='A2.1')
q=d.add_section(WD_SECTION.NEW_PAGE); geo(q); q.header.is_linked_to_previous=q.footer.is_linked_to_previous=False; antet(q,16.5)
p=H('Anexa 3. Programul machetei Arduino UNO'); p.paragraph_format.space_before=Pt(0)
import textwrap
for l in open(os.path.join(D,'..','cirkit','sketch_cirkit.ino'),encoding='utf8').read().rstrip().split('\n'):
    l=re.sub(r' {3,}//','  //',l); ind=len(l)-len(l.lstrip())
    p=d.add_paragraph(); p.paragraph_format.line_spacing=1; p.paragraph_format.space_after=Pt(0); p.paragraph_format.first_line_indent=Cm(-.5); p.paragraph_format.left_indent=Cm(.5+ind*.14); p.alignment=AL.LEFT
    q=p.add_run(l.strip()); q.font.name='Consolas'; q._r.get_or_add_rPr().rFonts.set(qn('w:cs'),'Consolas'); q.font.size=Pt(7.5)
d.core_properties.title=TIT; d.core_properties.author='Osama Mohamed Ibrahim Ahmed, Stefan Roșca'; d.core_properties.comments=''
d.save(os.path.join(D,'Memoriu_tehnic_Tema4_v2.docx'))
