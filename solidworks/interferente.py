"""Verificarea interferentelor: python interferente.py Ansamblu_sezand ..."""
import sys; A=sys.argv[1:]; sys.argv=['x']; from desene2d import *
for a in A:
    m=sw.OpenDoc6(os.path.join(D,a+'.SLDASM'),2,1,'',e(),e()); sw.ActivateDoc3(a+'.SLDASM',False,0,e()); call(m,'ForceRebuild3',False)
    I=call(m,'InterferenceDetectionManager'); I.TreatCoincidenceAsInterference=False; I.TreatSubAssembliesAsComponents=False; I.IncludeMultibodyPartInterferences=False
    n=call(I,'GetInterferenceCount'); print(a,'componente',len(m.GetComponents(False)),'interferente',n,flush=True)
    for q in (call(I,'GetInterferences') or []) if n else []:
        print('   ',[c.Name2 for c in q.Components],'%.1f mm3'%(call(q,'Volume')*1e9))
    call(I,'Done'); sw.CloseDoc(a+'.SLDASM')
