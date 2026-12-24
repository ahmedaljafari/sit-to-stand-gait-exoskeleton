function p = parametri()
% PARAMETRI  Sursa unica de date pentru calcule, model 3D si simulare (SI).
% x = orizontal, de la coloana spre pacient; y = vertical, de la podea.

% --- Pacient si cerinte
p.g = 9.81;  p.M = 120;  p.H = 1.90;  p.kd = 1.2;
p.mexo = 14.4;                    % exoscheletul atarna de furca (SolidWorks) [kg]
p.Tr = 18;   p.ta = 2;            % durata ridicarii / rampei [s]
p.BWS = 0.30;                     % sustinerea minima a greutatii la mers

% --- Mecanismul de ridicare
p.Lb = 0.75;  p.yP = 1.10;        % lungimea furcii, inaltimea articulatiei
p.hs = 0.85;  p.hd = 1.35;        % inaltimea prinderii: sezand / in picioare
p.a  = 0.25;                      % articulatie furca - prindere actuator
p.xA = 0.10;  p.yA = 0.50;        % prinderea inferioara a actuatorului
p.mb = 14.2;                      % masa furcii (SolidWorks) [kg]

% --- Actuator: parametri echivalenti ASUMATI, de inlocuit cu fisa tehnica
p.Fn = 6000;  p.cursa = 0.200;  p.U = 24;
p.v0 = 0.018; p.eta = 0.40;  p.R = 0.60;
p.Kv = p.U/p.v0;                  % [V s/m]
p.Kf = p.eta*p.Kv;                % [N/A], la ridicare
p.dt = 0.020; p.Lt = 0.40;        % tija: diametru, lungime libera

% --- Sectiuni [m]: inaltime, latime, grosime
p.furca = [0.050 0.030 0.003];    % x2 brate
p.plac  = [0.060 0.008];          % x2 placi articulatie-actuator
p.trav  = [0.050 0.050 0.004]; p.zb = 0.29;  % traversa furcii, semidistanta bratelor
p.col   = [0.080 0.060 0.004];
p.baza  = [0.060 0.040 0.003];    % x2 longeroane
p.db = 0.012;                     % diametrul bolturilor
p.Re = 235e6; p.E = 210e9; p.Reb = 900e6;  % S235; bolt grupa 10.9

% --- Baza
p.xr = -0.15; p.xf = 1.05; p.B = 0.80;     % axe roti, ecartament
p.mcadru = 62.1; p.xc = 0.159; p.yc = 0.572; % din SolidWorks (yc: furca sus)

% --- Exoschelet (per picior)
p.mk = 2.0; p.mlt = 1.0; p.mls = 1.0;      % motor genunchi, coapsa, gamba
p.Tc = 2.4;                                % durata ciclului de mers
p.dh = 0.05; p.dk = 0.04;                  % brate ale reactiunii (ipoteza)

% --- Baterie
p.Cb = 20; p.DoD = 0.8; p.eb = 0.9;        % [Ah]
end
