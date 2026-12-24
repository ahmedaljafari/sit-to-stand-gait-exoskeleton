function s = cadru_bare(p,F)
% CADRU_BARE  Cadru plan cu elemente Euler-Bernoulli, furca orizontala.
% Furca si longeroanele sunt perechi: sectiune dubla. Actuatorul = bara articulata.
yb = 0.12;
% noduri: 1 roata spate,2 baza coloanei,3 roata fata,4 col. la actuator,
% 5 articulatie (coloana),6 articulatie (furca),7 prindere actuator,8 capat furca,9 consola
X = [p.xr yb;0 yb;p.xf yb;0 p.yA;0 p.yP;0 p.yP;p.a p.yP;p.Lb p.yP;p.xA p.yA];
A = @(q)q(1)*q(2)-(q(1)-2*q(3))*(q(2)-2*q(3));
I = @(q)(q(2)*q(1)^3-(q(2)-2*q(3))*(q(1)-2*q(3))^3)/12;
b=[2*A(p.baza) 2*I(p.baza) p.baza(1)]; c=[A(p.col) I(p.col) p.col(1)];
f=[2*A(p.furca) 2*I(p.furca) p.furca(1)]; pl=[2*p.plac(1)*p.plac(2) 2*p.plac(2)*p.plac(1)^3/12 p.plac(1)]; k9=[c(1) 20*c(2) p.col(1)];
el=[1 2;2 3;2 4;4 5;6 7;7 8;4 9]; pr=[b;b;c;c;pl;f;k9]; gr='bbccpfk';
K=zeros(27);
for e=1:size(el,1)
    [k,T,d]=elem(X,el(e,:),p.E,pr(e,:)); K(d,d)=K(d,d)+T'*k*T;
end
% actuator, tija ca element axial intre nodurile 9 si 7
v=X(7,:)-X(9,:); La=norm(v); n=v/La; ka=p.E*pi*p.dt^2/4/La;
d=[25 26 19 20]; K(d,d)=K(d,d)+ka*[n'*n -n'*n;-n'*n n'*n];
Q=zeros(27,1); Q(23)=-F;
% articulatia: aceleasi translatii in 5 si 6 (penalizare)
kp=1e12; for j=1:2, d=[12+j 15+j]; K(d,d)=K(d,d)+kp*[1 -1;-1 1]; end
fix=[1 2 8]; lib=setdiff(1:27,fix); u=zeros(27,1); u(lib)=K(lib,lib)\Q(lib);
sg=zeros(1,7);
for e=1:7
    [k,T,d]=elem(X,el(e,:),p.E,pr(e,:)); q=k*T*u(d);
    sg(e)=(abs(q(1))/pr(e,1)+max(abs(q([3 6])))*pr(e,3)/2/pr(e,2))/1e6;
end
s.s_b=max(sg(gr=='b')); s.s_c=max(sg(gr=='c')); s.s_f=max(sg(gr=='f')); s.s_p=max(sg(gr=='p'));
s.u=-u(23)*1000; s.Fa=-ka*n*(u(19:20)-u(25:26));
end
function [k,T,d]=elem(X,n,E,q)
v=X(n(2),:)-X(n(1),:); L=norm(v); c=v(1)/L; s=v(2)/L; a=E*q(1)/L; b=E*q(2)/L^3;
k=[a 0 0 -a 0 0;0 12*b 6*b*L 0 -12*b 6*b*L;0 6*b*L 4*b*L^2 0 -6*b*L 2*b*L^2;
  -a 0 0 a 0 0;0 -12*b -6*b*L 0 12*b -6*b*L;0 6*b*L 2*b*L^2 0 -6*b*L 4*b*L^2];
t=[c s 0;-s c 0;0 0 1]; T=blkdiag(t,t); d=[3*n(1)-2:3*n(1) 3*n(2)-2:3*n(2)];
end
