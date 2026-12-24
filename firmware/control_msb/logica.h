// Logica sistemului, fara dependente hardware: aceleasi relatii ca in modelul Simulink (ctrl_ridicare.m, mers.m).
// Se poate compila si pe calculator, pentru testare.
#pragma once
#include <math.h>
#include <stdint.h>

enum Stare : uint8_t { REPAUS, RIDICARE, MERS, COBORARE, AVARIE };
enum Cauza : uint8_t { C_NICIUNA, C_URGENTA, C_SUPRASARCINA, C_CURENT, C_SENZOR, C_CAN, C_TIMP };

struct Intrari {
  bool sus, jos, mers;      // butoane (apasat = true); mers = porneste/opreste exoscheletul
  bool limSus, limJos;      // limitatoare de cursa atinse
  bool urgenta;             // lantul de oprire de urgenta este intrerupt
  bool celulaOk, canOk;     // celula de sarcina si driverele articulare raspund
  float masa;               // kg, dupa tara hamului si a exoscheletului
  float s, v, i;            // pozitia tijei [m], viteza [m/s], curentul [A]
};
struct Iesiri { float u; bool actuator, contactor, exo; };   // u in [-24, 24] V

struct Control {
  static constexpr float S = 0.162505f, TR = 18.0f, TA = 2.0f, T = 1e-3f;
  static constexpr float MASA_MAX = 132.0f, I_MAX = 15.0f, VM = S / (TR - TA);
  Stare st = REPAUS; Cauza cauza = C_NICIUNA;
  float t0 = 0, I = 0, tm = 0; bool exo = false, mersAnt = false;

  void avarie(Cauza c) { if (st != AVARIE) { st = AVARIE; cauza = c; } exo = false; }

  static void profil(float x, float &d, float &w) {          // profil trapezoidal de viteza
    x = fminf(fmaxf(x, 0), TR);
    if (x < TA)           { d = VM * x * x / (2 * TA); w = VM * x / TA; }
    else if (x < TR - TA) { d = VM * (x - TA / 2);     w = VM; }
    else                  { d = S - VM * (TR - x) * (TR - x) / (2 * TA); w = VM * (TR - x) / TA; }
  }

  Iesiri pas(float t, const Intrari &in) {                    // apelat la fiecare 1 ms
    if (in.urgenta)                                avarie(C_URGENTA);
    else if (fabsf(in.i) > I_MAX)                  avarie(C_CURENT);
    else if (!in.celulaOk && st != REPAUS)         avarie(C_SENZOR);
    else if (in.s < -0.010f || in.s > S + 0.010f)  avarie(C_SENZOR);
    else if (in.masa > MASA_MAX && st != REPAUS)   avarie(C_SUPRASARCINA);

    const bool frontMers = in.mers && !mersAnt; mersAnt = in.mers;
    switch (st) {
      case REPAUS:   if (in.sus && !in.jos && in.celulaOk && in.s < 0.005f) { st = RIDICARE; t0 = t; I = 0; } break;
      case RIDICARE:
        if (in.limSus || t - t0 >= TR + 0.5f) { if (fabsf(S - in.s) > 0.005f) avarie(C_TIMP); else st = MERS; } break;
      case MERS:
        if (frontMers) { exo = !exo && in.canOk; tm = t; }
        if (exo && !in.canOk) avarie(C_CAN);
        if (in.jos && !in.sus && !exo) { st = COBORARE; t0 = t; I = 0; } break;   // coborarea numai cu exoscheletul oprit
      case COBORARE:
        if (in.limJos || t - t0 >= TR + 0.5f) { if (fabsf(in.s) > 0.005f) avarie(C_TIMP); else st = REPAUS; } break;
      case AVARIE: break;                                     // iesire numai prin repornire
    }
    Iesiri o{0, false, st != AVARIE, st == MERS && exo};
    if (st == RIDICARE || st == COBORARE) {
      float d, w; profil(t - t0, d, w);
      const float sref = st == RIDICARE ? d : S - d, vr = st == RIDICARE ? w : -w;
      const float e = vr + 4 * (sref - in.s) - in.v, I0 = I + T * 8000 * e;
      const float un = 1333.3f * vr + 2000 * e + I0;
      o.u = fminf(fmaxf(un, -24), 24); if (o.u == un) I = I0; // anti-windup
      o.actuator = true;
    }
    return o;
  }
};

#include "mers_ref.h"   // referinta de mers din OpenSim
// Limite articulare software [grade]
inline float limiteaza(float x, float lo, float hi) { return fminf(fmaxf(x, lo), hi); }
