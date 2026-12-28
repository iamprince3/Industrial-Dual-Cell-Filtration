# Industrial Dual-Cell Automatic Filtration

**Prince Kumar | B.Tech Electrical Engineering | Sandip University, Nashik**

Native IEC 61131-3 **Ladder Diagram** project for condition-triggered regeneration of two parallel process-water filters, exclusive shared-pump reservation, independent route feedback, priority-based arbitration and fault lockout. Isolated educational software simulation only; not deployed hardware, certified protection, or potable-water process.

## Verified status

| Item | Actual outcome |
|---|---|
| CODESYS | V3.5 SP22 Patch 5 |
| Native application | 134 Ladder networks; one LD body and zero ST application bodies |
| Parallel contacts | 29 native branch objects |
| Variables | 46 global tags, 93 local variables/instances |
| Native compile | 0 errors, 0 warnings; additional code checks 0 errors |
| Native simulation | 22/22 tests passed; elapsed 174.88 s |
| Native Visualization | 77 Main_HMI elements created |
| Trace | 8 variables configured; native Trace UI acquisition not independently captured |
| WebVisu | Retained native manager; live browser controls not independently verified |
| Native GUI screenshots | Four authentic native CODESYS editor/runtime captures (28 December 2026). [Gallery](#native-screenshot-gallery). |
| Public restore source | Exact native .project and PLCopen export included; fresh restore not independently executed |

## Architecture
```mermaid
flowchart LR
  I[Simulated feed] --> A[Filter A]
  I --> B[Filter B]
  A --> H[Product header]
  B --> H
  A -. independent DP and proof .-> L[Native Ladder sequence]
  B -. independent DP and proof .-> L
  L --> T[Exclusive owner token]
  T --> P[Shared wash pump]
  L --> M[Native HMI and diagnostics]
```

Separate service, isolation, wash and rinse feedback inputs are not copied from command outputs. Highest differential pressure wins; ties alternate from the last grant. The first-fault code remains held until a qualified explicit reset.

## Native sequence
- 0 Service: available cells serve; queue pressure/manual requests.
- 10 Isolate: prove owner product route closed and wash/rinse closed.
- 20 Backwash: exclusive wash route and shared pump; native TON 6 seconds of proved wash.
- 30 Settle: native TON 2 seconds with independently verified isolation and closed regeneration routes.
- 40 Rinse: native TON 4 seconds of proved rinse.
- 45 Close rinse: verify route closed.
- 50 Reconnect: quality flag and DP <= 10 kPa permit return; independent service proof before CTU count.
- 90 Fault lockout: all route/pump commands disabled; explicit qualified reset.

100 ms cyclic MainTask. Input validity 0–100 kPa. DP >= 30 kPa requests backwash; DP >= 65 kPa inhibits cell service. Stage watchdog 12 seconds resets on committed-state change.

## Actual acceptance evidence

- 29.9 kPa remained idle; 30.0 kPa triggered grant A.
- B selected at 50 versus 40 kPa; equal pressure alternated to A after last B grant.
- Pump enabled only after matching independent wash proof; peer B stayed proved in service during A regeneration.
- Observed wash 6.21 s, rinse 3.97 s, watchdog 12.16 s.
- Successful count A advanced 0 to 1 only after qualified return and independent proof.
- Fault codes 101, 103–110 tested; external fault 102 included in simultaneous priority/reset test.
- Simulation mode verified before login; actual virtual application RUN; runtime stopped and logged out after testing.

[Technical report](Documentation/Dual_Cell_Filtration_Native_Technical_Report.pdf) | [test JSON](Testing/Native_Functional_Tests.json) | [actual sampled trace](Testing/Native_Simulator_Trace.csv) | [native PLCopen XML](Source/Native_Export.plcopen.xml) | [network register](Documentation/Native_Ladder_Network_Register.csv) | [variables](Documentation/PLC_Variables.csv) | [alarm matrix](Documentation/Alarm_Matrix.csv)

![Actual native simulator data](Documentation/Native_Observed_Cycle_Trace.png)

This graph uses actual PLC variable samples read by the CODESYS native scripting API. It is not a runtime screenshot or native Trace capture.

## Native screenshot gallery

Actual CODESYS V3.5 SP22 Patch 5 editor and Main_HMI captures on 28 December 2026, using an isolated copy of the exact native project. START at 12.0 kPa resulted in Run TRUE and both service states TRUE. Simulated E-STOP produced state 90, fault 101, Run FALSE and all route/pump commands FALSE. The simulation was stopped and logged out. These focused observations supplement, not rerun or replace, the historical 22-case native simulator test suite. These images are not WebVisu or physical equipment. The captured JPEG bytes are unchanged.

| Native editor | Native HMI |
|---|---|
| [![LD state recognition](Documentation/Native_GUI_Evidence/Native_Ladder_01.jpg)](Documentation/Native_GUI_Evidence/Native_Ladder_01.jpg) | [![Healthy run](Documentation/Native_GUI_Evidence/Native_HMI_Healthy_Run.jpg)](Documentation/Native_GUI_Evidence/Native_HMI_Healthy_Run.jpg) |
| [![LD permissive and run latch](Documentation/Native_GUI_Evidence/Native_Ladder_Interlocks.jpg)](Documentation/Native_GUI_Evidence/Native_Ladder_Interlocks.jpg) | [![Simulated E-STOP fault 101](Documentation/Native_GUI_Evidence/Native_HMI_Estop_101.jpg)](Documentation/Native_GUI_Evidence/Native_HMI_Estop_101.jpg) |

## Opening and running safely

1. Open the native project in CODESYS V3.5 SP22 Patch 5 with matching device/library versions; install matching CODESYS Control Win V3 x64 device (3.5.22.50), Standard library 3.5.22.0, and Visualization 4.10.0.0 packages via official CODESYS channels, then select [Dual_Cell_Automatic_Filtration.project](CODESYS_Project/Dual_Cell_Automatic_Filtration.project) via File > Open Project.
2. Verify the offline build, inspect PRG_Filter LD and GVL_Filter.
3. Select Online > Simulation and confirm the simulation target. Never connect real PLC hardware or change communication paths.
4. Log in and Run the virtual application only. Open Main_HMI. Toggle START/STOP/RESET back to released state before a fresh command edge.
5. Set simulated DP and independent feedback tags from watchlist/HMI. Do not force commands as proof.
6. Stop and log out when finished.

Native Alarm Manager event-history and live browser WebVisu interaction remain verification items. HMI fault status is native PLC-coded diagnostic logic, not claimed as recorded alarm history.

## Package contents

The exact native project is included, with original PLCopen export, native import LD, global variable declaration, original seven-page technical report, actual test logs, simulator samples CSV and documented network register. The full local projectarchive includes vendor compiled libraries and is deliberately NOT published; obtain dependencies through official CODESYS channels. The native project is byte-for-byte identical to the tested local source package. No vendor libraries, device installations or credentials are supplied.

The native test harness uses supported CODESYS scripting for isolated verification, not external process simulation or application logic. Its original local path is retained as evidence; to rerun it, review and adapt the paths to a separate local clone. Do not run it against a real PLC or another project.

## Download and integrity

Clone this repository or choose GitHub Code > Download ZIP. From the repository root use PowerShell to compare the project SHA-256 with [SHA256SUMS.txt](SHA256SUMS.txt):

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\CODESYS_Project\Dual_Cell_Automatic_Filtration.project'
```

The chart above is based on actual recorded native simulator samples; the separately dated editor/HMI screenshots show additional isolated simulation observations. No claim of field commissioning or process safety certification is made.

## License

Original PLC source and independently authored simulation logic are available under [MIT](LICENSE). Third-party CODESYS software, device descriptions, compiled libraries, trademarks and other third-party materials retain their applicable rights and licenses. No vendor software is included or relicensed.

## Technical report and new-PC SOP (v1.0)

[Technical report & SOP (PDF)](Documentation/SOP_v1.0/Industrial-Dual-Cell-Filtration_Technical_Report_and_SOP_v1.0.pdf) · [GitHub-readable SOP and Mermaid flowchart](Documentation/SOP_v1.0/Industrial-Dual-Cell-Filtration_Technical_Report_and_SOP_v1.0.md) · [Supplement SHA-256 checksums](Documentation/SOP_v1.0/SHA256SUMS.txt).

The revised documentation uses recorded repository evidence, distinguishes historical and native/browser simulation results, and does not claim a fresh runtime or physical deployment. Existing engineering reports and restore artifacts remain unchanged.


## Professional engineering portfolio

- [Professional report (PDF)](Documentation/Professional_Portfolio/Professional_Report.pdf) — engineering problem, architecture, implementation, calculations, documented simulation and evidence.
- [Professional presentation (PowerPoint)](Documentation/Professional_Portfolio/Professional_Presentation.pptx) — editable slides with native fade transitions.
- [Professional portfolio SHA-256 checksums](Documentation/Professional_Portfolio/SHA256SUMS.txt).

The files reproduce recorded project evidence; conceptual figures and unverified cases remain explicitly distinguished. Original project source, historical technical reports and SOP remain unchanged.
