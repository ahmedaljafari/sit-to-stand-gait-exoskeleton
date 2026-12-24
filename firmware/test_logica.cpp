// Test pe calculator: logica din firmware cu modelul actuatorului din Simulink (proces_ridicare.m)
#include <cstdio>
#ifndef MB
#define MB 14.2   // masa furcii [kg]
#endif
#include "control_msb/logica.h"
struct Rez{ int st,cz; double hmax,imax,tav,h; };
Rez sim(double M,double tStop,double tCan=1e9,bool exo=false,double tCel=1e9){
  Control c; double s=0,v=0,i=0,hm=0,im=0,tav=-1,h=0; const double dt=1e-5;
  double u=0; bool en=false; Rez r;
  for(long n=0;n<5000000;n++){ double t=n*dt;
    double L=.534186+s,a=.25,cc=hypot(.1,.6),g=acos((a*a+cc*cc-L*L)/(2*a*cc)),th=g-atan2(.6,.1),br=a*cc*sin(g)/L;
    double mh=M*fmin(fmax(s/.010,0),1); h=1.1+.75*sin(th);
    if(n%100==0){ Intrari in{}; in.sus=t>1&&t<1.5; in.jos=t>30&&t<30.5; in.mers=exo&&((t>21&&t<21.2)||(t>28&&t<28.2)); in.urgenta=t>=tStop; in.celulaOk=t<tCel; in.canOk=t<tCan;
      in.masa=mh; in.s=s; in.v=v; in.i=i; Iesiri o=c.pas(t,in); u=o.u; en=o.actuator; if(c.st==AVARIE&&tav<0) tav=t; }
    double Kv=24/.018; i=en?(u-Kv*v)/.6:0; double Fa=((mh+14.4)*9.81*.75+MB*9.81*.375)*cos(th)/br, Fr=Fa*(1/.4-1)*tanh(v/1e-5);
    // integrare semi-implicita: frecarea rigida este liniarizata in v
    double k=Kv*(en?Kv/.6:0)+Fa*1.5/1e-5/pow(cosh(fmin(fabs(v)/1e-5,300)),2); v+=dt*(Kv*i-Fa-Fr)/3e4/(1+dt*k/3e4); s+=v*dt;
    hm=fmax(hm,h); im=fmax(im,i); }
  r={c.st,c.cauza,hm*1000,im,tav,h*1000}; return r; }
int main(){ int ok=0,tot=0;
  auto T=[&](const char*n,Rez r,int st,int cz){ bool b=r.st==st&&r.cz==cz; ok+=b; tot++; printf("%-34s stare %d cauza %d hmax %.1f mm hfinal %.1f mm Imax %.2f A tAvarie %.2f %s\n",n,r.st,r.cz,r.hmax,r.h,r.imax,r.tav,b?"OK":"GRESIT"); };
  T("60 kg",sim(60,1e9),REPAUS,C_NICIUNA); T("90 kg",sim(90,1e9),REPAUS,C_NICIUNA); T("120 kg",sim(120,1e9),REPAUS,C_NICIUNA);
  T("150 kg suprasarcina",sim(150,1e9),AVARIE,C_SUPRASARCINA); T("urgenta la 8 s",sim(120,8),AVARIE,C_URGENTA);
  T("exoschelet pornit si oprit",sim(120,1e9,1e9,true),REPAUS,C_NICIUNA); T("pierdere CAN in mers",sim(120,1e9,24,true),AVARIE,C_CAN);
  T("celula defecta la ridicare",sim(120,1e9,1e9,false,6),AVARIE,C_SENZOR); printf("%d/%d\n",ok,tot); return ok!=tot; }
