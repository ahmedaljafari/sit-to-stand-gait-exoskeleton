% CONSTRUIESTE_SIMULARI  Creeaza modelele Simulink, ruleaza scenariile, salveaza figurile.
clear; p = parametri(); d0 = fileparts(mfilename('fullpath')); cd(d0)
fd = fullfile(d0,'..','figuri');
set(groot,'defaultAxesFontName','Times New Roman','defaultAxesFontSize',11, ...
  'defaultLineLineWidth',1.5,'defaultFigureColor','w','defaultFigureVisible','off');

%% Model 1: ridicare
m='sim_ridicare'; nou(m);
fcn(m,'Controler',fileread('ctrl_ridicare.m'),[330 60 480 260]);
fcn(m,'Actuator_mecanism',fileread('proces_ridicare.m'),[600 60 760 200]);
src={'t_sus','t_jos','t_estop','M_pac'};
add_block('simulink/Sources/Digital Clock',[m '/Timp'],'SampleTime','0.001','Position',[60 60 100 80]);
for k=1:4, add_block('simulink/Sources/Constant',[m '/' src{k}],'Value',src{k},'SampleTime','0.001','Position',[60 60+40*k 110 80+40*k]); end
for q={'s','v','i'}
  bl='Zero-Order Hold'; if q{1}=='i', bl='Unit Delay'; end   % curentul: un esantion intarziere (CAN)
  add_block(['simulink/Discrete/' bl],[m '/Senzor_' q{1}],'SampleTime','0.001','Position',[220 300+40*find('svi'==q{1}) 260 320+40*find('svi'==q{1})]);
end
add_block('simulink/Continuous/Integrator',[m '/Int_v'],'InitialCondition','0','Position',[820 70 850 100]);
add_block('simulink/Continuous/Integrator',[m '/Int_s'],'InitialCondition','0','Position',[900 70 930 100]);
L={'Timp/1','Controler/1';'t_sus/1','Controler/2';'t_jos/1','Controler/3';'t_estop/1','Controler/4';'M_pac/1','Controler/5';
 'Senzor_s/1','Controler/6';'Senzor_v/1','Controler/7';'Senzor_i/1','Controler/8';
 'Controler/1','Actuator_mecanism/1';'Controler/2','Actuator_mecanism/2';'Int_v/1','Actuator_mecanism/3';'Int_s/1','Actuator_mecanism/4';'M_pac/1','Actuator_mecanism/5';
 'Actuator_mecanism/1','Int_v/1';'Int_v/1','Int_s/1';'Int_s/1','Senzor_s/1';'Int_v/1','Senzor_v/1';'Actuator_mecanism/2','Senzor_i/1'};
leg(m,L);
iesiri(m,{'Int_s/1','Int_v/1','Actuator_mecanism/2','Controler/1','Controler/3','Controler/4','Actuator_mecanism/3'});
set_param(m,'Solver','ode15s','MaxStep','0.02','RelTol','1e-5','StopTime','50');
gata(m,fd);

caz={'60 kg',60,1e9;'90 kg',90,1e9;'120 kg',120,1e9;'suprasarcină 150 kg',150,1e9;'oprire de urgență, 120 kg',120,8};
S=struct([]);
for k=1:size(caz,1)
  in=Simulink.SimulationInput(m); in=in.setVariable('t_sus',1); in=in.setVariable('t_jos',26);
  in=in.setVariable('t_estop',caz{k,3}); in=in.setVariable('M_pac',caz{k,2});
  o=sim(in); t=o.tout; Y=o.yout; g=@(n) interp1(Y{n}.Values.Time,double(squeeze(Y{n}.Values.Data)),t,'previous','extrap');
  S(k).nume=caz{k,1}; S(k).t=t; S(k).s=g(1); S(k).v=g(2); S(k).i=g(3); S(k).u=g(4); S(k).st=g(5); S(k).ref=g(6); S(k).h=g(7);
  mer=S(k).st==1|S(k).st==3; R.rid(k).nume=caz{k,1};
  R.rid(k).imax=max(S(k).i); R.rid(k).umax=max(abs(S(k).u));
  R.rid(k).emax_mm=max(abs(S(k).s(mer)-S(k).ref(mer)))*1000; if ~any(mer), R.rid(k).emax_mm=0; end
  R.rid(k).h_max=max(S(k).h)*1000; R.rid(k).stare_fin=S(k).st(end);
  tt=t(S(k).st==1); if ~isempty(tt), R.rid(k).t_rid=tt(end)-tt(1); end
end
j=find(S(5).t>=8,1); R.estop_mm=(max(S(5).h(j:end))-S(5).h(j))*1000; R.estop_drift_mm=(S(5).h(end)-S(5).h(find(S(5).t>=9,1)))*1000;
f=figure('Position',[0 0 900 760]); c=lines(5);
subplot(4,1,1); hold on; for k=1:5, plot(S(k).t,S(k).h*1000,'Color',c(k,:)); end; grid on; ylabel('Înălțime [mm]'); legend({S.nume},'Location','eastoutside')
subplot(4,1,2); hold on; for k=1:5, plot(S(k).t,S(k).v*1000,'Color',c(k,:)); end; grid on; ylabel('Viteza tijei [mm/s]'); legend({S.nume},'Location','eastoutside')
subplot(4,1,3); hold on; for k=1:5, plot(S(k).t,S(k).i,'Color',c(k,:)); end; grid on; ylabel('Curent [A]'); legend({S.nume},'Location','eastoutside')
subplot(4,1,4); hold on; for k=1:5, plot(S(k).t,S(k).st,'Color',c(k,:)); end; grid on; ylabel('Stare'); yticks(0:4); yticklabels({'Repaus','Ridicare','Mers','Coborâre','Avarie'}); ylim([-.3 4.3]); xlabel('Timp [s]'); legend({S.nume},'Location','eastoutside')
exportgraphics(f,fullfile(fd,'sim_ridicare.png'),'Resolution',220);

%% Model 2: urmarirea mersului
m='sim_exoschelet'; nou(m);
fcn(m,'Referinta',fileread('ref_mers.m'),[140 60 260 140]);
fcn(m,'PID_articulatii',fileread('pid_exo.m'),[360 60 500 200]);
fcn(m,'Dinamica_picior',fileread('dinamica_picior.m'),[600 60 740 160]);
add_block('simulink/Sources/Clock',[m '/Timp'],'Position',[50 85 80 105]);
[q0,k0]=mers(0);
add_block('simulink/Continuous/Integrator',[m '/Int_w'],'InitialCondition','[0;0]','Position',[800 80 830 110]);
add_block('simulink/Continuous/Integrator',[m '/Int_q'],'InitialCondition',mat2str([q0;k0],8),'Position',[880 80 910 110]);
leg(m,{'Timp/1','Referinta/1';'Referinta/1','PID_articulatii/1';'Referinta/2','PID_articulatii/2';'Int_q/1','PID_articulatii/3';'Int_w/1','PID_articulatii/4';
 'PID_articulatii/1','Dinamica_picior/1';'Int_q/1','Dinamica_picior/2';'Int_w/1','Dinamica_picior/3';'Dinamica_picior/1','Int_w/1';'Int_w/1','Int_q/1'});
iesiri(m,{'Int_q/1','Referinta/1','PID_articulatii/1'});
set_param(m,'Solver','ode45','MaxStep','0.002','StopTime','9.6'); gata(m,fd);
o=sim(m); t=o.yout{1}.Values.Time; q=reshape(o.yout{1}.Values.Data,2,[])'; rf=reshape(o.yout{2}.Values.Data,2,[])'; T=reshape(o.yout{3}.Values.Data,2,[])';
if size(q,1)~=numel(t), error('dimensiuni'); end
z=t>=2.4; e=rad2deg(q-rf);
R.exo.rms=[rms(e(z,1)) rms(e(z,2))]; R.exo.emax=[max(abs(e(z,1))) max(abs(e(z,2)))]; R.exo.Tmax=[max(abs(T(z,1))) max(abs(T(z,2)))];
f=figure('Position',[0 0 900 480]);
subplot(2,1,1); plot(t,rad2deg(rf),'k--'); hold on; plot(t,rad2deg(q(:,1)),'b',t,rad2deg(q(:,2)),'r'); grid on; ylabel('Unghi [°]'); legend('ref. șold','ref. genunchi','șold','genunchi','Location','eastoutside')
subplot(2,1,2); plot(t,T(:,1),'b',t,T(:,2),'r'); grid on; ylabel('Cuplu [N·m]'); xlabel('Timp [s]'); legend('șold','genunchi','Location','eastoutside')
exportgraphics(f,fullfile(fd,'sim_exoschelet.png'),'Resolution',220);
fid=fopen('rezultate_sim.json','w'); fprintf(fid,'%s',jsonencode(R,'PrettyPrint',true)); fclose(fid); disp(fileread('rezultate_sim.json'))

function nou(m), if bdIsLoaded(m), close_system(m,0); end, new_system(m); end
function fcn(m,n,txt,pos)
add_block('simulink/User-Defined Functions/MATLAB Function',[m '/' n],'Position',pos);
c=get_param([m '/' n],'MATLABFunctionConfiguration'); c.FunctionScript=txt; end
function leg(m,L), for k=1:size(L,1), add_line(m,L{k,1},L{k,2},'autorouting','smart'); end, end
function iesiri(m,c), for k=1:numel(c)
 add_block('simulink/Sinks/Out1',[m '/Out' num2str(k)],'Position',[1000 40+45*k 1030 54+45*k]); add_line(m,c{k},['Out' num2str(k) '/1'],'autorouting','smart'); end, end
function gata(m,fd), set_param(m,'SaveFormat','Dataset','SaveOutput','on','ReturnWorkspaceOutputs','on');
save_system(m,[m '.slx']); print(['-s' m],'-dpng','-r200',fullfile(fd,[m '_schema.png'])); end
