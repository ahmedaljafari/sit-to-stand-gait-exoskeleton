// Machetă demonstrativă pe Arduino UNO: ridicare + mers cu 5 servomotoare de modelism (Tema 4, MSB).
// Folosește aceeași referință de mers din OpenSim ca placa ESP32. NU se folosește cu pacient.
//   D3 servo furcă | D5 șold dr. | D6 genunchi dr. | D9 șold st. | D10 genunchi st. | D11 buzzer
//   D2 oprire de urgență (contact NC la GND) | D4 Sus | D7 Jos | D8 Mers (butoane la GND) | D12 LED verde | D13 LED roșu | A0 viteza mersului
// Referinta de mers din OpenSim (Gait2392, subiect 01), serie Fourier cu 6 armonici. Generat de opensim/2_referinta_mers.py
#include <math.h>
inline void mersRef(float ph, float &sold, float &genunchi) {        // ph = 0..1, 0 = contactul calcaiului; grade
  static const float A[13] = {3.7875f, 21.1359f, -1.7392f, -4.2582f, -0.9198f, -0.7702f, 2.2916f, -0.5490f, 0.0711f, -0.3619f, 0.4007f, 0.0956f, 0.1825f};
  static const float B[13] = {25.1268f, -0.1958f, -21.1325f, -19.4191f, 6.6735f, -2.0369f, 6.6833f, -1.7189f, 0.8779f, -0.7379f, 1.2929f, 0.2178f, 0.3791f};
  ph -= floorf(ph); sold = A[0]; genunchi = B[0];
  for (int k = 1; k <= 6; k++) {
    const float c = cosf(2 * (float)M_PI * k * ph), s = sinf(2 * (float)M_PI * k * ph);
    sold += A[2*k-1] * c + A[2*k] * s; genunchi += B[2*k-1] * c + B[2*k] * s;
  }
}
enum Stare : uint8_t { REPAUS, RIDICARE, MERS, COBORARE, AVARIE };
constexpr uint8_t P_FURCA=3, P_ART[4]={5,6,9,10}, P_BUZ=11, P_URG=2, P_SUS=4, P_JOS=7, P_MERS=8, P_VERDE=12, P_ROSU=13, P_VIT=A0;
constexpr float T_RIDICARE=6.0f, A_JOS=70, A_SUS=110;     // s; unghiurile servomotorului furcii: 90 ± 20 grade
uint16_t us[5]; Stare st=REPAUS; float k=0, faza=0, amp=0; bool merge=false; uint32_t t0=0, tSerial=0;
volatile bool urgenta=false;
void isrUrgenta(){ urgenta=true; }                        // firul rupt sau butonul apăsat ridică pinul la 1

bool apasat(uint8_t i,uint8_t pin){                       // front, cu antirebond de 30 ms
  static uint32_t t[3]; static bool v[3]; const bool x=!digitalRead(pin);
  if(x!=v[i] && millis()-t[i]>30){ t[i]=millis(); v[i]=x; return x; } return false;
}
float neted(float x){ return x*x*(3-2*x); }               // pornire și oprire line
uint16_t puls(float grade){ return 500+(uint16_t)(constrain(grade,0,180)*2000.0f/180); }   // 0,5..2,5 ms
void impulsuri(){                                         // fără bibliotecă: 5 impulsuri succesive, maximum 12,5 ms din 20 ms
  const uint8_t p[5]={P_FURCA,5,6,9,10};
  for(uint8_t i=0;i<5;i++){ digitalWrite(p[i],1); delayMicroseconds(us[i]); digitalWrite(p[i],0); }
}
void scrie(){
  us[0]=puls(A_JOS+(A_SUS-A_JOS)*neted(k));
  for(uint8_t l=0;l<2;l++){ float h,g; mersRef(faza+0.5f*l,h,g);
    const float az=1-neted(k);                            // șezând: șold și genunchi la 90 grade
    h=az*90+amp*h; g=az*90+amp*g; const int8_t s=l?-1:1;  // piciorul stâng este montat în oglindă
    us[1+2*l]=puls(90+s*h); us[2+2*l]=puls(90+s*(g-45)); }
}
void setup(){
  Serial.begin(115200); pinMode(P_URG,INPUT_PULLUP); pinMode(P_SUS,INPUT_PULLUP); pinMode(P_JOS,INPUT_PULLUP); pinMode(P_MERS,INPUT_PULLUP);
  pinMode(P_BUZ,OUTPUT); pinMode(P_VERDE,OUTPUT); pinMode(P_ROSU,OUTPUT);
  pinMode(P_FURCA,OUTPUT); for(uint8_t p:P_ART) pinMode(p,OUTPUT); scrie();
  urgenta=digitalRead(P_URG); attachInterrupt(digitalPinToInterrupt(P_URG),isrUrgenta,RISING); t0=millis();
}
void loop(){
  if(millis()-t0<20) return; const float dt=(millis()-t0)*1e-3f; t0=millis();        // 50 Hz
  const bool sus=apasat(0,P_SUS), jos=apasat(1,P_JOS), mers=apasat(2,P_MERS);
  if(urgenta && st!=AVARIE){ st=AVARIE; }                                            // pozițiile rămân înghețate
  switch(st){
    case REPAUS:   if(sus) st=RIDICARE; break;
    case RIDICARE: k=min(1.0f,k+dt/T_RIDICARE); if(k>=1){ st=MERS; merge=false; faza=0; } break;
    case MERS: {   if(mers) merge=!merge; if(jos) merge=false;
      amp=constrain(amp+(merge?dt:-dt)/2,0.0f,1.0f);                                 // amplitudinea crește lin
      const float T=2.0f+4.0f*analogRead(P_VIT)/1023.0f; if(amp>0) faza+=dt/T; if(faza>=1) faza-=1;
      static bool cob=false; if(jos) cob=true; if(cob && amp<=0){ cob=false; st=COBORARE; } break; }
    case COBORARE: k=max(0.0f,k-dt/T_RIDICARE); if(k<=0) st=REPAUS; break;
    case AVARIE:   break;                                                            // ieșire numai prin RESET
  }
  if(st!=AVARIE) scrie(); impulsuri();                                               // în avarie servomotoarele mențin poziția
  digitalWrite(P_VERDE,st!=AVARIE); digitalWrite(P_ROSU,st==AVARIE); digitalWrite(P_BUZ,st==AVARIE && (millis()/250)%2);
  if(millis()-tSerial>=50){ tSerial=millis(); float h,g; mersRef(faza,h,g);          // Serial Plotter
    Serial.print("stare:"); Serial.print(st*10); Serial.print(",sold:"); Serial.print(amp*h); Serial.print(",genunchi:"); Serial.println(amp*g); }
}
