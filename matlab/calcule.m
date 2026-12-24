% CALCULE  Dimensionarea sistemului. Ruleaza si salveaza rezultate.json + figuri.
clear; close all
p = parametri(); r = struct();
fd = fullfile(fileparts(mfilename('fullpath')),'..','figuri');
set(groot,'defaultAxesFontName','Times New Roman','defaultAxesFontSize',11, ...
    'defaultLineLineWidth',1.6,'defaultFigureColor','w','defaultFigureVisible','off');

%% 1. Cinematica si forta din actuator
F = (p.M+p.mexo)*p.g*p.kd;  Gb = p.mb*p.g*p.kd;
th = linspace(asin((p.hs-p.yP)/p.Lb), asin((p.hd-p.yP)/p.Lb), 401);
y = p.yP + p.Lb*sin(th);
Bx = p.a*cos(th);  By = p.yP + p.a*sin(th);
L = hypot(Bx-p.xA, By-p.yA);
ux = (Bx-p.xA)./L;  uy = (By-p.yA)./L;
br = Bx.*uy - (By-p.yP).*ux;                 % bratul fortei actuatorului
Fa = (F*p.Lb*cos(th) + Gb*p.Lb/2*cos(th))./br;
[r.Fa_max,i] = max(Fa);  r.th_Fmax = rad2deg(th(i)); r.y_Fmax = y(i);
r.F = F; r.th_max = rad2deg(th(end)); r.Fa_min = min(Fa);
r.Lmin = L(1); r.Lmax = L(end); r.cursa_nec = L(end)-L(1);
r.dx = p.Lb*(1-cos(th(end)));  r.c_act = p.Fn/r.Fa_max;
% verificare independenta prin lucru mecanic virtual
Flv = (F*gradient(y) + Gb*gradient(y)/2)./gradient(L);
r.err_plv = 100*max(abs(Flv(3:end-2)-Fa(3:end-2))./Fa(3:end-2));

r.v_act = r.cursa_nec/(p.Tr-p.ta);
r.I_max = r.Fa_max/p.Kf;  r.U_max = p.R*r.I_max + p.Kv*r.v_act;
r.P_mec = r.Fa_max*r.v_act; r.P_el = r.U_max*r.I_max;

f = figure('Position',[0 0 900 340]);
subplot(1,2,1); plot(y*1000,Fa/1000,'b',y(i)*1000,r.Fa_max/1000,'ro'); grid on
yline(p.Fn/1000,'k--','F_n = 6 kN'); ylim([0 7])
xlabel('Înălțimea prinderii [mm]'); ylabel('Forța din actuator [kN]')
subplot(1,2,2); plot(y*1000,L*1000,'b'); grid on
xlabel('Înălțimea prinderii [mm]'); ylabel('Lungimea actuatorului [mm]')
exportgraphics(f,fullfile(fd,'forta_actuator.png'),'Resolution',220);

%% 2. Rezistenta (sarcina la varf include greutatea furcii, redusa: Gb/2)
Ft = F+Gb/2; r.Ft = Ft;
W = @(s)(s(2)*s(1)^3-(s(2)-2*s(3))*(s(1)-2*s(3))^3)/(6*s(1));
r.W_f = W(p.furca)*1e6; r.W_c = W(p.col)*1e6; r.W_b = W(p.baza)*1e6;
r.s_f = Ft/2*(p.Lb-p.a)/W(p.furca)/1e6;               % un brat, in dreptul actuatorului
r.s_pl = Ft*(p.Lb-p.a)/(2*p.plac(2)*p.plac(1)^2/6)/1e6;   % placile, langa actuator
Tt = Ft/2*(p.Lb-p.a); Mt = Ft/2*(p.zb-0.046); Am=(p.trav(1)-p.trav(3))^2;
r.tau_tr = Tt/(2*Am*p.trav(3))/1e6; r.s_tr = Mt/W(p.trav)/1e6; r.s_tr_ech = sqrt(r.s_tr^2+3*r.tau_tr^2);
Mc = Ft*p.Lb;  r.M_c = Mc;
r.s_c = Mc/W(p.col)/1e6;
At = pi*p.db^2/4;
r.tau_a = r.Fa_max/(2*At)/1e6;                       % bolt actuator, forfecare dubla
Rpx = Fa.*ux; Rpy = Fa.*uy-F-Gb; r.Rp = max(hypot(Rpx,Rpy));
r.tau_p = r.Rp/(2*At)/1e6;                           % 2 bolturi, forfecare simpla
r.tau_adm = 0.6*p.Reb/1e6/2.5;
r.sig_cr = 310-1.14*p.Lt/(p.dt/4);  % Tetmajer, S235, lambda < 105
r.Fcr = r.sig_cr*1e6*pi*p.dt^2/4; r.c_fl = r.Fcr/r.Fa_max;
r.lambda = p.Lt/(p.dt/4);

%% 3. Model de cadru cu elemente de bara (verificare independenta)
fe = cadru_bare(p,Ft);
r.fe_s_f = fe.s_f; r.fe_s_c = fe.s_c; r.fe_s_b = fe.s_b; r.fe_u = fe.u; r.fe_s_pl = fe.s_p; r.fe_Fa = fe.Fa;
r.fe_Fa_ref = Ft*p.Lb/( p.a*(p.yP-p.yA)/hypot(p.a-p.xA,p.yP-p.yA) );
r.c_min = p.Re/1e6/max([fe.s_f fe.s_c fe.s_b fe.s_p r.s_f r.s_c r.s_pl r.s_tr_ech]);

%% 3b. Verificari suplimentare: bolturi la strivire, suduri, oboseala, exoschelet
r.sig_str_pl = r.Fa_max/2/(p.db*p.plac(2))/1e6;       % strivire bolt B / placa furcii (8 mm, fara bucsa)
r.sig_str_co = r.Fa_max/2/(p.db*0.008)/1e6;           % strivire bolt A / urechea coloanei (8 mm)
r.Wv = pi*p.db^3/32*1e9;                              % modul de rezistenta bolt [mm^3]
r.sig_b0 = r.Fa_max/8*(0.030+4*0.027+2*0.008)/(r.Wv*1e-9)/1e6; % bolt B, numai placile exterioare (joc 27 mm), EN 1993-1-8
r.sig_b  = r.Fa_max/8*(0.030+4*0.002+2*0.008)/(r.Wv*1e-9)/1e6; % bolturi A si B, cu urechi interioare (joc 2 mm)
r.sig_bp = r.Rp/2*0.018/(r.Wv*1e-9)/1e6; r.c_bolt = p.Reb/1e6/max([r.sig_b0 r.sig_b r.sig_bp]);  % sig_b0 = cazul in care numai placile exterioare preiau sarcina; bolt P, consola 18 mm
aw = 0.003;                                           % cordon de colt a = 3 mm
bx=p.col(2); hx=p.col(1); Aw = 2*aw*(bx+hx); Iw = 2*aw*hx^3/12+2*(bx*aw)*(hx/2)^2;
r.sud_col = (r.M_c/(Iw/(hx/2)) + F/Aw)/1e6;           % baza coloanei: moment + forta axiala
hb=p.furca(1); bb=p.furca(2); Ab = 2*aw*(hb+bb); Ib = 2*aw*hb^3/12+2*(bb*aw)*(hb/2)^2;
Mb = Ft/2*(p.Lb-0.275); r.sud_br = hypot(Mb/(Ib/(hb/2)),Ft/2/Ab)/1e6;  % imbinarea brat - traversa
r.sud_adm = 360/(sqrt(3)*0.8*1.25);                   % EN 1993-1-8, metoda simplificata, S235
% oboseala: EN 1993-1-9, m = 3, gamma = 1.35; amplitudine 0-maxim la fiecare ridicare
r.n_cic = 10*250*8*2;                                 % 10 ani x 250 zile x 8 sedinte x 2 curse
Dl = @(FAT) FAT/1.35*(2e6/r.n_cic)^(1/3);
r.ob_adm71 = Dl(71); r.ob_adm36 = Dl(36);
% exoschelet: placi 6061-T6 (Rp0,2 = 276 MPa), cuplul maxim al motorului
r.s_coapsa = 60/(0.006*0.044^2/6)/1e6; r.s_gamba = 45/(0.006*0.040^2/6)/1e6;
Fh = F/2; r.s_stift = Fh*0.007/(pi*0.012^3/32)/1e6;   % stiftul chingii, consola 7 mm
r.s_lat = Fh*0.150/(0.006*0.165^2/6)/1e6; r.c_exo = 276/max([r.s_coapsa r.s_gamba r.s_stift r.s_lat]);

%% 4. Stabilitate
hg = [0.80 1.05]; nume = {'sez','pic'};
for k = 1:2
    Mt4 = p.M+p.mexo; xg = (Mt4*p.Lb + p.mcadru*p.xc)/(Mt4+p.mcadru);
    yg = (Mt4*hg(k) + p.mcadru*p.yc)/(Mt4+p.mcadru);
    r.(['xg_' nume{k}]) = xg; r.(['yg_' nume{k}]) = yg;
    r.(['lat_' nume{k}]) = atand(p.B/2/yg);
    r.(['fata_' nume{k}]) = atand((p.xf-xg)/yg);
    r.(['spate_' nume{k}]) = atand((xg-p.xr)/yg);
end
r.a_fr = p.g*(p.xf-r.xg_pic)/r.yg_pic;               % deceleratia limita
% roti si frane
Gt = (p.M+p.mexo+p.mcadru)*p.g; r.R_f = Gt*(r.xg_pic-p.xr)/(p.xf-p.xr)/2; r.R_s = Gt/2-r.R_f;
r.cap_r = 1.2*max(r.R_f,r.R_s)/p.g; r.F_rampa = Gt*sind(5); r.mu_nec = tand(5);
r.spor_exo = 100*(((p.M+p.mexo)*p.Lb+p.mb*p.Lb/2)/(p.M*p.Lb+p.mb*p.Lb/2)-1);

%% 5. Mersul: dinamica inversa in balans + sprijin cvasistatic
t = linspace(0,p.Tc,1001); ph = t/p.Tc; [qh,qk] = mers(ph);
d = t(2)-t(1); per=@(q)[q(1:end-1) q(1:end-1) q(1:end-1)];
D = @(q) der(q,d); qhd=D(qh); qkd=D(qk); qhdd=D(qhd); qkdd=D(qkd);
l1 = 0.245*p.H; l2 = 0.246*p.H;
m1 = 0.100*p.M+p.mlt; m2 = (0.0465+0.0145)*p.M+p.mls;
c1 = 0.433*l1; c2 = 0.606*l2;                        % gamba+talpa
J1 = 0.100*p.M*(0.323*l1)^2; J2 = 0.061*p.M*(0.416*l2)^2;
a1 = qh; a2 = qh-qk; w1=qhd; w2=qhd-qkd; e1=qhdd; e2=qhdd-qkdd; dl=a1-a2;
T2 = (J2+m2*c2^2)*e2 + m2*l1*c2*(e1.*cos(dl)-w1.^2.*sin(dl)) + m2*p.g*c2*sin(a2);
T1 = (J1+m1*c1^2+(m2+p.mk)*l1^2)*e1 + m2*l1*c2*(e2.*cos(dl)+w2.^2.*sin(dl)) ...
     + (m1*c1+(m2+p.mk)*l1)*p.g*sin(a1);
sw = ph>=0.64;  Th = T1+T2; Tk = -T2;
r.Mh_bal = max(abs(Th(sw))); r.Mk_bal = max(abs(Tk(sw)));
N = (1-p.BWS)*p.M*p.g; r.N = N; r.Mh_spr = N*p.dh; r.Mk_spr = N*p.dk;
r.Mh = 1.25*max(r.Mh_bal,r.Mh_spr); r.Mk = 1.25*max(r.Mk_bal,r.Mk_spr);
r.wh = max(abs(qhd))*30/pi; r.wk = max(abs(qkd))*30/pi;
f = figure('Position',[0 0 900 340]);
subplot(1,2,1); plot(ph*100,rad2deg(qh),'b',ph*100,rad2deg(qk),'r'); grid on
xlabel('Ciclul de mers [%]'); ylabel('Unghi [°]'); legend('șold','genunchi','Location','northwest')
subplot(1,2,2); plot(ph(sw)*100,Th(sw),'b',ph(sw)*100,Tk(sw),'r'); grid on
xlabel('Ciclul de mers [%]'); ylabel('Cuplu în balans [N·m]'); legend('șold','genunchi')
exportgraphics(f,fullfile(fd,'mers.png'),'Resolution',220);

%% 6. Energie
r.E_rid = r.P_el*p.Tr/3600;                          % acoperitor, putere maxima constanta
Pj = mean(abs(T1+T2).*abs(qhd)+abs(T2).*abs(qkd));
Pj = Pj + 0.6*mean(r.Mh_spr*abs(qhd)+r.Mk_spr*abs(qkd));
r.P_exo = 2*Pj/0.6;                                  % 2 picioare, randament 0.6
r.P_ctrl = 5;  r.E_b = p.U*p.Cb*p.DoD*p.eb;
r.E_sed = 2*r.E_rid + (r.P_exo+r.P_ctrl)*0.5;        % sedinta: 2 curse + 30 min mers
r.n_sed = floor(r.E_b/r.E_sed);

fid=fopen(fullfile(fileparts(mfilename('fullpath')),'rezultate.json'),'w');
fprintf(fid,'%s',jsonencode(r,'PrettyPrint',true)); fclose(fid); disp(r)

function q = der(x,d)
x = x(1:end-1); q = (circshift(x,-1)-circshift(x,1))/(2*d); q(end+1)=q(1);
end
