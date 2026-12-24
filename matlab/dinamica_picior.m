function dw = dinamica_picior(T,q,w)
% Pendul dublu (coapsa, gamba+talpa), soldul fix; q=[sold; flexie genunchi]
M=120;H=1.9;g=9.81;l1=.245*H;l2=.246*H;m1=.1*M+1;m2=.061*M+1;c1=.433*l1;c2=.606*l2;mk=2;
J1=.1*M*(.323*l1)^2;J2=.061*M*(.416*l2)^2;
a1=q(1);a2=q(1)-q(2);w1=w(1);w2=w(1)-w(2);d=a1-a2;
A=[J1+m1*c1^2+(m2+mk)*l1^2, m2*l1*c2*cos(d); m2*l1*c2*cos(d), J2+m2*c2^2];
T2=-T(2);T1=T(1)-T2;
b=[T1-m2*l1*c2*w2^2*sin(d)-(m1*c1+(m2+mk)*l1)*g*sin(a1); T2+m2*l1*c2*w1^2*sin(d)-m2*g*c2*sin(a2)];
z=A\b; dw=[z(1);z(1)-z(2)];
