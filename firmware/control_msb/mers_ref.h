// Referinta de mers din OpenSim (Gait2392, subiect 01), serie Fourier cu 6 armonici. Generat de opensim/2_referinta_mers.py
#pragma once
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
