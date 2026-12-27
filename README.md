# Sit-to-stand and gait training system (frame + exoskeleton)

Semester project for *Mechatronics of Biomedical Systems*, Technical University of Cluj-Napoca, topic no. 4.
A mobile frame lifts a patient (up to 120 kg) from sitting to standing, and an exoskeleton with four active joints assists walking.

> **Concept design.** No prototype was built, nothing was tested with people, and the firmware has not run on the real board. Not a medical device.

![Wiring diagram](figuri_en/schema_conexiuni.png)

## Documents
- [Technical report, English (PDF)](memoriu/Technical_Report_Topic4.pdf)
- [Memoriu tehnic, română (PDF)](memoriu/Memoriu_tehnic_Tema4_v4.pdf)

## Demonstrator video
The Arduino UNO demonstrator simulated in Cirkit Designer (42 s, captions in Romanian). [Download the MP4](video/simulare_macheta_cirkit.mp4) for full quality.

![Simulation of the Arduino demonstrator](video/simulare_macheta_cirkit.gif)

## Project overview video
Animated overview of the lift, the actuator force, the gait exercises and the safety stops (76 s, no sound, captions in Romanian). The interface is an animation, not a working application. [Download the MP4](https://github.com/ahmedaljafari/sit-to-stand-gait-exoskeleton/raw/main/video/prezentare_animata_tema4.mp4) for full quality.

![Animated overview of the project](video/prezentare_animata_tema4.gif)

## Main results
| Item | Value |
|---|---|
| Maximum actuator force (calculated) | 5480 N, 6000 N actuator chosen |
| Minimum nominal safety factor | 2.67 (local FEM peak at joints: 1.43) |
| Lift time, vertical travel | 18 s, 500 mm |
| Motion after emergency stop (simulated) | 0.4 mm |

## Folders
| Folder | Content |
|---|---|
| `matlab/` | sizing calculations, Simulink models of the lift and of the exoskeleton |
| `solidworks/` | parts, assemblies, STEP, drawings, FEM scripts and results |
| `opensim/` | gait analysis (inverse kinematics and dynamics), Fourier gait reference |
| `kicad/` | ESP32 control board: schematic, PCB, Gerber files |
| `firmware/` | ESP32 program and Arduino UNO demonstrator |
| `cirkit/` | Cirkit Designer project of the demonstrator |
| `figuri/`, `figuri_en/`, `memoriu/` | figures (Romanian, English) and report sources |

The names of files and the comments in the code are in Romanian.

## Third-party material
- The Gait2392 model and the subject 01 data in `opensim/date/` come from [opensim-models](https://github.com/opensim-org/opensim-models): Delp, Loan, Hoy, Zajac, Topp, Rosen, Thelen, Anderson, Seth; CC BY 3.0.
- The external NeuroGait CAD model and the photographs of commercial devices used in the original report are not included here.

## Authors
Osama Mohamed Ibrahim Ahmed, Stefan Roșca
