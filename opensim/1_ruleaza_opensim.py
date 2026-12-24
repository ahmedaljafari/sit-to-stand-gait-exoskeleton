"""OpenSim 4.6: cinematica inversa si dinamica inversa pentru mersul subiectului 01 (model Gait2392).
Date si model: github.com/opensim-org/opensim-models. Instalare: pip install opensim"""
import opensim as o,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'date'))
m=o.Model('subject01_simbody.osim'); s=m.initSystem()
print('OpenSim',o.GetVersion(),'masa',m.getTotalMass(s),'coordonate',m.getCoordinateSet().getSize(),'muschi',m.getMuscles().getSize(),'markeri',m.getMarkerSet().getSize())
ik=o.InverseKinematicsTool('subject01_Setup_IK.xml'); ik.setModel(m); ik.setMarkerDataFileName('subject01_walk1.trc'); ik.setOutputMotionFileName('ik_rezultat.mot'); print('IK',ik.run())
i=o.InverseDynamicsTool('subject01_Setup_InverseDynamics.xml'); i.setModelFileName('subject01_simbody.osim'); i.setCoordinatesFileName('ik_rezultat.mot'); i.setResultsDir('.'); i.setOutputGenForceFileName('id_rezultat.sto'); print('ID',i.run())
# pozitiile muschilor si ale corpurilor in 5 instante ale ciclului, pentru figura
import json
t=o.TimeSeriesTable('ik_rezultat.mot'); T=list(t.getIndependentColumn()); L=list(t.getColumnLabels()); m=o.Model('subject01_simbody.osim'); s=m.initSystem(); C=m.getCoordinateSet(); R=[]
v3=lambda v:[v.get(k) for k in range(3)]
for ph in (0,.12,.35,.62,.8):
    tt=.6183+ph*(1.8533-.6183); k=min(range(len(T)),key=lambda j:abs(T[j]-tt)); row=t.getRowAtIndex(k)
    for j,n in enumerate(L):
        c=C.get(n); c.setValue(s,row[j]*(0.017453292519943295 if c.getMotionType()==1 else 1),False)
    m.realizePosition(s); B=[]; M=[]
    for j in range(m.getBodySet().getSize()):
        b=m.getBodySet().get(j); X=b.getTransformInGround(s); q=X.R(); p=X.p(); g=[]
        for a in range(b.getPropertyByName('attached_geometry').size()):
            G=o.Mesh.safeDownCast(b.get_attached_geometry(a))
            if G: g.append((G.get_mesh_file(),v3(G.get_scale_factors())))
        B.append(dict(n=b.getName(),R=[[q.get(x,y) for y in range(3)] for x in range(3)],p=v3(p),g=g))
    for j in range(m.getMuscles().getSize()):
        z=m.getMuscles().get(j); pp=z.getGeometryPath().getCurrentPath(s); M.append((z.getName(),[v3(pp.get(a).getLocationInGround(s)) for a in range(pp.getSize())]))
    K=[v3(m.getMarkerSet().get(j).getLocationInGround(s)) for j in range(m.getMarkerSet().getSize())]
    R.append(dict(ph=ph,t=T[k],corpuri=B,muschi=M,markeri=K))
json.dump(R,open('pozitii.json','w')); print('pozitii',len(R))
