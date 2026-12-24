function [qh,qk] = mers(ph)
%#codegen
% MERS  Referinta de mers din OpenSim (model Gait2392, subiect 01), serie Fourier cu 6 armonici. ph = 0..1, 0 = contactul calcaiului.
% Generat de opensim/2_referinta_mers.py. Flexia pozitiva.
A = [3.7875 21.1359 -1.7392 -4.2582 -0.9198 -0.7702 2.2916 -0.5490 0.0711 -0.3619 0.4007 0.0956 0.1825];
B = [25.1268 -0.1958 -21.1325 -19.4191 6.6735 -2.0369 6.6833 -1.7189 0.8779 -0.7379 1.2929 0.2178 0.3791];
qh = A(1) + zeros(size(ph)); qk = B(1) + zeros(size(ph));
for k = 1:6
    c = cos(2*pi*k*ph); s = sin(2*pi*k*ph);
    qh = qh + A(2*k)*c + A(2*k+1)*s;  qk = qk + B(2*k)*c + B(2*k+1)*s;
end
qh = deg2rad(qh); qk = deg2rad(qk);
end
