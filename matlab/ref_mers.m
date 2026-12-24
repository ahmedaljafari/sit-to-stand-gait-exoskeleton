function [q,w] = ref_mers(t)
Tc=2.4; h=1e-4; [a,b]=mers(t/Tc); [a1,b1]=mers((t+h)/Tc); [a0,b0]=mers((t-h)/Tc);
q=[a;b]; w=[(a1-a0);(b1-b0)]/(2*h);
