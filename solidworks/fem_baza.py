"""Piesa numai pentru FEM: baza + coloana + reazeme scurte la roti -> fem/SRC_Baza.SLDPRT (nu modifica mase.json)"""
import model3d as M
P,R,S=M.P,M.R,M.S
r=[P('y',60,90,R(x-15,x+15,s*400-15,s*400+15)) for x in(-150,1050) for s in S]
M.parts['fem/SRC_Baza']=(M.OTEL,(.15,.3,.6),(*M.parts['01_Baza'][2],*M.parts['02_Coloana'][2],*r))
M.sw.CloseDoc('SRC_Baza.SLDPRT'); M.make('fem/SRC_Baza'); M.sw.CloseDoc('SRC_Baza.SLDPRT')
