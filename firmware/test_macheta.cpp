// Test pe calculator al machetei Arduino UNO: rulează chiar fișierul .ino, cu funcțiile Arduino simulate
#include <cstdio>
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <map>
using std::min; using std::max;
#define constrain(x,a,b) std::min<double>(std::max<double>(x,a),b)
#define pinMode(p,m)
#define INPUT_PULLUP 2
#define OUTPUT 1
#define RISING 3
#define digitalPinToInterrupt(p) (p)
#define PROGMEM
#define pgm_read_float(p) (*(p))
const int A0=14; double tus=0; std::map<int,int> in{{2,0},{4,1},{7,1},{8,1}}; std::map<int,int> out; std::map<int,double> latime, sus0; void (*isr)()=nullptr;
uint32_t millis(){ return (uint32_t)(tus/1000); } void delayMicroseconds(int u){ tus+=u; }
int digitalRead(int p){ return in[p]; } int analogRead(int){ return 512; }
void digitalWrite(int p,int v){ if(v&&!out[p]) sus0[p]=tus; if(!v&&out[p]) latime[p]=tus-sus0[p]; out[p]=v; }
void attachInterrupt(int,void(*f)(),int){ isr=f; }
struct S{ void begin(long){} template<class T> void print(T){} template<class T> void println(T){} } Serial;
#include "demo_arduino_uno/demo_arduino_uno.ino"
void timp(double s){ const double e=tus+s*1e6; while(tus<e){ loop(); tus+=200; } }
void buton(int p){ in[p]=0; timp(.1); in[p]=1; timp(.1); }
int ok=0,tot=0; void V(const char*n,bool c){ tot++; ok+=c; printf("%-52s %s\n",n,c?"OK":"EROARE"); }
int main(){
  tus=1e6; setup(); timp(1); V("pornire: repaus, furca jos",st==REPAUS&&fabs(latime[3]-puls(70))<2);
  buton(P_MERS); V("Mers ignorat cat timp pacientul sta jos",st==REPAUS&&!merge);
  buton(P_SUS); timp(3); V("Sus: ridicare in curs",st==RIDICARE); timp(4); V("ridicare terminata, furca sus",st==MERS&&fabs(latime[3]-puls(110))<2);
  buton(P_MERS); timp(3); double a=1e9,b=0; for(int i=0;i<500;i++){ timp(.02); a=min(a,latime[6]); b=max(b,latime[6]); }
  const double rom=(b-a)*180/2000; printf("   amplitudine genunchi %.1f grade\n",rom); V("mers: amplitudinea genunchiului din OpenSim (70 +/- 3)",fabs(rom-70)<3);
  buton(P_JOS); timp(1); V("Jos in mers: intai se opreste mersul",st==MERS); timp(9); V("apoi coborare pana la repaus",st==REPAUS);
  buton(P_SUS); timp(2); in[2]=1; isr(); timp(.1); const double w=latime[3]; timp(3); V("oprire de urgenta: Avarie, pozitie inghetata",st==AVARIE&&latime[3]==w&&out[P_ROSU]);
  buton(P_SUS); V("din Avarie nu se iese cu butonul Sus",st==AVARIE); printf("%d/%d\n",ok,tot); return ok!=tot;
}
