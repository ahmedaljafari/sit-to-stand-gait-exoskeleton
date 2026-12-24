function [u,en,stare,sref] = ctrl_ridicare(t,t_sus,t_jos,t_estop,Mpac,s,v,i)
% Automat de stari + PI de viteza cu reactie de pozitie, T = 1 ms.
% 0 Repaus, 1 Ridicare, 2 Mers (furca blocata), 3 Coborare, 4 Avarie
persistent st t0 I
if isempty(st), st=0; t0=0; I=0; end
S=0.162505; Tr=18; ta=2; vm=S/(Tr-ta); T=1e-3;
if t>=t_estop || abs(i)>15, st=4; end
switch st
  case 0
    if t>=t_sus && t<t_jos
      st=1; t0=t; I=0;
    end
  case 1
    mas=Mpac*min(max(s/0.010,0),1);                    % celula de sarcina, dupa tara exoscheletului: hamul preia greutatea pe primii 10 mm de tija
    if mas>132, st=4; elseif t-t0>=Tr+0.5, st=2; end   % limita 110%
  case 2, if t>=t_jos, st=3; t0=t; I=0; end
  case 3, if t-t0>=Tr+0.5, st=0; end
end
x=min(max(t-t0,0),Tr);                                % profil trapezoidal
if x<ta, d=vm*x^2/(2*ta); w=vm*x/ta;
elseif x<Tr-ta, d=vm*(x-ta/2); w=vm;
else, d=S-vm*(Tr-x)^2/(2*ta); w=vm*(Tr-x)/ta; end
u=0; en=0; sref=0;
if st==1 || st==3
  if st==1, sref=d; vr=w; else, sref=S-d; vr=-w; end
  e=vr+4*(sref-s)-v;  I0=I+T*8000*e;
  un=1333.3*vr+2000*e+I0; u=min(max(un,-24),24);
  if u==un, I=I0; end                                 % anti-windup
  en=1;
elseif st==2, sref=S; end
stare=st;
