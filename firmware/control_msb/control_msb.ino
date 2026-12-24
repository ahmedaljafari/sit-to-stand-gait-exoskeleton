// Sistem kinetoterapeutic pentru mers cu transfer sezand - in picioare. Placa de control ESP32-WROOM-32E (Tema 4, MSB).
// NEINCERCAT PE HARDWARE. Constantele de calibrare si protocolul CAN al driverelor sunt presupuse.
#include <Arduino.h>
#include "driver/twai.h"
#include "logica.h"

// Pinii corespund schemei electrice (Anexa 1)
constexpr int P_LIM_SUS=36, P_LIM_JOS=39, P_LED_G=4, P_BUZ=13, P_LED_R=14, P_CAN_RX=16, P_CAN_TX=17, P_HX_SCK=18, P_HX_DT=19,
  P_ESTOP=21, P_K=22, P_MERS=23, P_PWM=25, P_DIR=26, P_EN=27, P_SUS=32, P_JOS=33, P_IS=34, P_POZ=35;

// Calibrare (de masurat pe prototip)
constexpr float CURSA_POT=0.200f;                 // m, potentiometrul acopera cursa de 200 mm
constexpr float V_PE_A=0.10f;                     // V/A la iesirea IS a driverului
constexpr float KG_PE_UNITATE=1.0f/21000.0f;      // celula de sarcina
constexpr uint32_t ID_CMD=0x100, ID_STARE=0x180;  // articulatii 1..4: sold dr, genunchi dr, sold st, genunchi st

Control c; Intrari in; volatile bool hxGata=false;
float tara=0, masaBruta=0; uint32_t tHx=0, tCan[4]={0,0,0,0};

void IRAM_ATTR hxIsr(){ hxGata=true; }
long citesteHx(){                                  // 24 biti + 1 impuls: canal A, castig 128
  uint32_t v=0; portDISABLE_INTERRUPTS();
  for(int k=0;k<25;k++){ digitalWrite(P_HX_SCK,1); delayMicroseconds(1); if(k<24) v=(v<<1)|digitalRead(P_HX_DT); digitalWrite(P_HX_SCK,0); delayMicroseconds(1); }
  portENABLE_INTERRUPTS(); return (long)(v<<8)>>8;
}
bool filtru(int k,bool x){                         // antirebond 20 ms
  static uint8_t n[8]={0}; static bool y[8]={0};
  if(x==y[k]) n[k]=0; else if(++n[k]>=20){ y[k]=x; n[k]=0; } return y[k];
}
void trimiteCan(uint8_t id,float grade,float cuplu,bool activ){
  twai_message_t m={}; m.identifier=ID_CMD+id; m.data_length_code=5;
  const int16_t a=lroundf(grade*100), q=lroundf(cuplu*100);
  m.data[0]=activ; m.data[1]=a>>8; m.data[2]=a&255; m.data[3]=q>>8; m.data[4]=q&255; twai_transmit(&m,0);
}
void setup(){
  pinMode(P_K,OUTPUT); digitalWrite(P_K,0); pinMode(P_EN,OUTPUT); digitalWrite(P_EN,0);   // intai starea sigura
  pinMode(P_DIR,OUTPUT); pinMode(P_BUZ,OUTPUT); pinMode(P_LED_G,OUTPUT); pinMode(P_LED_R,OUTPUT); pinMode(P_HX_SCK,OUTPUT); digitalWrite(P_HX_SCK,0);
  for(int p:{P_LIM_SUS,P_LIM_JOS,P_HX_DT,P_ESTOP,P_MERS,P_SUS,P_JOS}) pinMode(p,INPUT);   // rezistente externe pe placa
  Serial.begin(115200); ledcAttach(P_PWM,20000,10); ledcWrite(P_PWM,0); analogSetAttenuation(ADC_11db);
  twai_general_config_t g=TWAI_GENERAL_CONFIG_DEFAULT((gpio_num_t)P_CAN_TX,(gpio_num_t)P_CAN_RX,TWAI_MODE_NORMAL);
  twai_timing_config_t b=TWAI_TIMING_CONFIG_500KBITS(); twai_filter_config_t f=TWAI_FILTER_CONFIG_ACCEPT_ALL();
  if(twai_driver_install(&g,&b,&f)==ESP_OK) twai_start();
  // Tara: hamul si exoscheletul atarnate de furca, fara pacient
  int n=0; double suma=0; const uint32_t t=millis();
  while(n<40 && millis()-t<2000) if(!digitalRead(P_HX_DT)){ suma+=citesteHx(); n++; }
  if(n==40){ tara=suma/n; tHx=millis(); }
  attachInterrupt(digitalPinToInterrupt(P_HX_DT),hxIsr,FALLING);
}
void loop(){
  static uint32_t urm=micros(); if((int32_t)(micros()-urm)<0) return; urm+=1000;          // perioada 1 ms
  const uint32_t ms=millis(); const float t=ms*1e-3f; static uint32_t k=0; k++;
  if(hxGata && !digitalRead(P_HX_DT)){ hxGata=false; masaBruta=(citesteHx()-tara)*KG_PE_UNITATE; tHx=ms; hxGata=false; }
  static float sf=-1, vf=0, fi=0; const float s=analogReadMilliVolts(P_POZ)/3300.0f*CURSA_POT;
  if(sf<0) sf=s; const float s1=sf+0.05f*(s-sf); vf+=0.05f*((s1-sf)/1e-3f-vf); sf=s1;
  fi+=0.1f*(analogReadMilliVolts(P_IS)*1e-3f/V_PE_A-fi);
  twai_message_t r; while(twai_receive(&r,0)==ESP_OK) if(r.identifier>=ID_STARE && r.identifier<ID_STARE+4) tCan[r.identifier-ID_STARE]=ms;

  in.sus=filtru(0,!digitalRead(P_SUS)); in.jos=filtru(1,!digitalRead(P_JOS)); in.mers=filtru(2,!digitalRead(P_MERS));
  in.limSus=filtru(3,!digitalRead(P_LIM_SUS)); in.limJos=filtru(4,!digitalRead(P_LIM_JOS));
  in.urgenta=digitalRead(P_ESTOP);                 // optocuplorul conduce (0) cat timp lantul este inchis
  in.celulaOk=tHx && ms-tHx<200; in.canOk=true; for(uint32_t x:tCan) in.canOk&= x && ms-x<100;
  in.masa=masaBruta; in.s=sf; in.v=vf; in.i=fi;

  const Iesiri o=c.pas(t,in);
  digitalWrite(P_K,o.contactor); digitalWrite(P_EN,o.actuator); digitalWrite(P_DIR,o.u>=0);
  ledcWrite(P_PWM,o.actuator?(uint32_t)(fabsf(o.u)/24.0f*1023):0);
  if(k%10==0){                                     // 100 Hz: articulatiile exoscheletului, picioarele in antifaza
    const float ph=(t-c.tm)/2.4f, a=fminf((t-c.tm)/3.0f,1.0f);                            // amplitudinea creste lin in 3 s
    for(int l=0;l<2;l++){ float h,g; mersRef(ph+0.5f*l,h,g);
      trimiteCan(2*l,  limiteaza(a*h,-25,35),60,o.exo); trimiteCan(2*l+1,limiteaza(a*g,0,75),45,o.exo); }
  }
  digitalWrite(P_LED_G,c.st!=AVARIE); digitalWrite(P_LED_R,c.st==AVARIE); digitalWrite(P_BUZ,c.st==AVARIE && (ms/250)%2);
  if(k%200==0) Serial.printf("%u,%u,%.1f,%.1f,%.2f\n",c.st,c.cauza,in.masa,in.s*1000,in.i);
}
