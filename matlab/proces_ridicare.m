function [dv,i,h] = proces_ridicare(u,en,v,s,Mpac)
% Motor c.c. + surub cu autoblocare + furca. Valori identice cu parametri.m
R=0.60; Kv=24/0.018; eta=0.40; g=9.81; meq=3e4;       % meq: inertia rotorului, redusa (asumata)
Lb=0.75; a=0.25; yP=1.10; xA=0.10; yA=0.50; mb=14.2; mexo=14.4;
i=en*(u-Kv*v)/R;                                      % en=0: circuit deschis
L=0.534186+s;                                         % lungimea actuatorului
c=hypot(xA,yP-yA); gam=acos((a^2+c^2-L^2)/(2*a*c));   % teorema cosinusului
th=gam-atan2(yP-yA,xA);                               % unghiul furcii
br=a*c*sin(gam)/L;
Mh=Mpac*min(max(s/0.010,0),1);                               % hamul preia greutatea pe primii 10 mm de tija
Fa=((Mh+mexo)*g*Lb+mb*g*Lb/2)*cos(th)/br;                  % sarcina reala, fara coef. dinamic
Fr=Fa*(1/eta-1)*tanh(v/1e-5);                         % frecare in surub
dv=(Kv*i-Fa-Fr)/meq;
h=yP+Lb*sin(th);
