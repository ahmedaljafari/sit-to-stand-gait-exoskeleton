function T = pid_exo(qr,wr,q,w)
% PD cu compensarea gravitatiei si limitare de cuplu (sold 60, genunchi 45 N.m)
e=qr-q; T=[1500;900].*e+[90;45].*(wr-w);
M=120;H=1.9;g=9.81;l1=.245*H;l2=.246*H;m1=.1*M+1;m2=.061*M+1;c1=.433*l1;c2=.606*l2;mk=2;
G2=m2*g*c2*sin(q(1)-q(2)); G1=(m1*c1+(m2+mk)*l1)*g*sin(q(1));
T=T+[G1+G2;-G2]; T=min(max(T,[-60;-45]),[60;45]);
