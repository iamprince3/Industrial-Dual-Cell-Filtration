# Industrial Dual-Cell Automatic Filtration
**Technical Report & SOP — v1.0**
Prince Kumar, Sandip University, Nashik. 27 December 2026.
Source revision: `60aaa8150c8e8be38f2ca3b068c5f8bf0dc41f95`
> **Safety:** software-only isolated simulation; no physical PLC or certified protection.

## 1. Cover and metadata
[Industrial-Dual-Cell-Filtration](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration) | [LinkedIn](https://www.linkedin.com/in/prince-kumar782/)

## 2. Executive summary
Maintain service during regeneration by ensuring only one filter owns the shared wash pump and validating independent route feedback.
Native Ladder sequences two filter cells, prioritizes the higher differential pressure, alternates ties, reserves a shared wash resource and requires independent closure/quality feedback.
| Metric | Recorded evidence |
|---|---|
| Native logic | 134 LD networks; 29 branch objects |
| Compiler | 0 errors / 0 warnings |
| Native simulator | 22/22 passed; 174.88 s elapsed |
| Native visualization | 77 elements; trace 8 variables |
| Observed cycle | 6.21 s wash; 3.97 s rinse; 12.16 s watchdog |

## 3. PC prerequisites
CODESYS V3.5 SP22 Patch 5; Control Win V3 x64 3.5.22.50; Standard 3.5.22.0; Visualization 4.10.0.0; MainTask 100 ms
CODESYS_Project/Dual_Cell_Automatic_Filtration.project; PLCopen export and import files included. Fresh restore not independently executed.
No physical GSD/EDS or IP mapping; isolated virtual target.

## 4. System architecture and modeled BOM
```text
CODESYS Development System ↔ isolated local simulation target
Native program ↔ native HMI / modeled I/O
Physical partner addresses and plant IPs: not applicable.
```
| Component | Specification | Qty |
|---|---|---|
| Virtual cells | Independent DP, service and route proof | 2 |
| Virtual shared pump | Exclusive wash owner | 1 |
| Pressure signals | 0–100 kPa valid simulated range | 2 |
| Native HMI | Main_HMI, 77 elements | 1 |

## 5. I/O and tags
Actual selected symbolic variables; no physical addresses.
| Address | Tag | Type | Initial value |
|---|---|---|---|
| Symbolic | GVL_Filter.xStart | BOOL | FALSE |
| Symbolic | GVL_Filter.xStop | BOOL | FALSE |
| Symbolic | GVL_Filter.xReset | BOOL | FALSE |
| Symbolic | GVL_Filter.xEmergencyStop | BOOL | FALSE |
| Symbolic | GVL_Filter.xExternalFault | BOOL | FALSE |
| Symbolic | GVL_Filter.rDpA | REAL | 12.0 |
| Symbolic | GVL_Filter.rDpB | REAL | 12.0 |
| Symbolic | GVL_Filter.xManualRequestA | BOOL | FALSE |
| Symbolic | GVL_Filter.xServiceProofA | BOOL | TRUE |
| Symbolic | GVL_Filter.xIsolationProofA | BOOL | FALSE |
| Symbolic | GVL_Filter.xWashProofA | BOOL | FALSE |
| Symbolic | GVL_Filter.xRinseProofA | BOOL | FALSE |
| Symbolic | GVL_Filter.iState | INT | 0 |
| Symbolic | GVL_Filter.iOwner | INT | 0 |
| Symbolic | GVL_Filter.iFaultCode | INT | 0 |
| Symbolic | GVL_Filter.xServiceCmdA | BOOL | FALSE |
| Symbolic | GVL_Filter.xWashCmdA | BOOL | FALSE |
| Symbolic | GVL_Filter.xQualityA | BOOL | TRUE |

## 6. Control philosophy
- Service runs available cells. Manual request joins the same arbitration.
- No independently verified separate maintenance operating mode; use stopped simulation only.
- First fault held until qualified explicit reset.
```mermaid
flowchart TD
  S1["Service state 0: request at DP ≥ 30 kPa"] --> S2
  S2["10: isolate and prove routes closed"] --> S3
  S3["20: backwash with exclusive pump and wash proof (6 s)"] --> S4
  S4["30: settle with route closures (2 s)"] --> S5
  S5["40: rinse with proof (4 s); 45 close rinse"] --> S6
  S6["50: quality true + DP ≤ 10 kPa then independent service proof and count"] --> S7
  S7["90: fault lockout"]
```
DP request threshold 30 kPa; service inhibited at 65 kPa. Return threshold ≤10 kPa after quality qualification. A measured 6.21 s wash and 3.97 s rinse differ slightly from nominal timer settings because of sampled scan timestamps.

## 7. PLC program structure
- PLC_PRG native LD body and GVL_Filter; 134 titled networks.
- Native TON for proved wash, settle, rinse and 12 s watchdog; CTU counts only successful return.
- MainTask 100 ms; Main_HMI and eight configured trace variables.

## 8. Key logic
Actual excerpt:
```text
N1 | Snapshot state 0
N2 | Snapshot state 10
N3 | Snapshot state 20
N4 | Snapshot state 30
N5 | Snapshot state 40
N6 | Snapshot state 45
N7 | Snapshot state 50
N8 | Snapshot state 90
N9 | Owner A
N10 | Owner B
N11 | Active cleaning stage
```
[Original source](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration/blob/main/Documentation/Native_Ladder_Network_Register.csv)

## 9. Safety and alarms
| Code | Trigger | Response | Recovery |
|---|---|---|---|
| 101 | Simulated emergency stop | Fault lockout; all route commands and pump off; first fault retained | STOP released, run disabled, causes cleared, route closures confirmed; explicit RESET |
| 102 | External fault input | Fault lockout; all route commands and pump off; first fault retained | STOP released, run disabled, causes cleared, route closures confirmed; explicit RESET |
| 103 | Pressure outside 0-100 kPa | Fault lockout; all route commands and pump off; first fault retained | STOP released, run disabled, causes cleared, route closures confirmed; explicit RESET |
| 104 | Contradictory independent feedback | Fault lockout; all route commands and pump off; first fault retained | STOP released, run disabled, causes cleared, route closures confirmed; explicit RESET |
| 105 | Operator STOP during active cleaning | Fault lockout; all route commands and pump off; first fault retained | STOP released, run disabled, causes cleared, route closures confirmed; explicit RESET |
| 106 | Selected cell unavailable | Fault lockout; all route commands and pump off; first fault retained | STOP released, run disabled, causes cleared, route closures confirmed; explicit RESET |
| 107 | Peer service proof lost | Fault lockout; all route commands and pump off; first fault retained | STOP released, run disabled, causes cleared, route closures confirmed; explicit RESET |
| 108 | Shared wash supply unavailable | Fault lockout; all route commands and pump off; first fault retained | STOP released, run disabled, causes cleared, route closures confirmed; explicit RESET |
| 109 | Isolation or energized wash proof lost | Fault lockout; all route commands and pump off; first fault retained | STOP released, run disabled, causes cleared, route closures confirmed; explicit RESET |
| 110 | 12 s stage watchdog timeout | Fault lockout; all route commands and pump off; first fault retained | STOP released, run disabled, causes cleared, route closures confirmed; explicit RESET |

## 10. New PC execution SOP
1. Install matching device and visualization packages; open original project in fresh copy.
2. Build and verify Simulation mode before login. Start with run disabled, safe independent feedback.
3. Simulate DP A = 29.9 then 30.0 kPa; verify owner grant; independently switch route proofs only to represent the intended plant response.
4. Exercise high B pressure and equal-priority tie, verified wash proof, stage watchdog and qualified reset.
5. Observe actual variables and save trace samples; STOP and log out.

## 11. Troubleshooting
| Issue | Handling |
|---|---|
| Native GUI screenshot unavailable | An unrelated SEIYTRON recovery dialog blocked editor; no recovery action chosen. Actual native data graph, XML and verification log remain evidence. |
| No owner | Verify request threshold, cell availability, valid DP and service proof. |
| Watchdog timeout | Check independent feedback and route closures, clear causes before qualified reset. |

## 12. HMI evidence and conclusion
No actual native GUI screenshot available; HMI creation and WebVisu manager are documented but native GUI/browser controls were not independently captured. No physical filters or potable water certification.

### Functional test evidence
All 22 native simulator tests, including raw observed readbacks.
| Test | Expected | Observed | Status |
|---|---|---|---|
| T01 stopped initialization | run false, owner 0, no output commands | (False, 0, True) | PASS |
| T02 STOP priority | simultaneous START/STOP does not run | (False, True) | PASS |
| T03 healthy start / dual service | both product commands proved, no service alarm false | ['INT#0', 'INT#0', 'INT#0', 'TRUE', 'REAL#12', 'REAL#12', 'TRUE', 'TRUE', 'TRUE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'WORD#0', 'WORD#0', 'TRUE', 'TRUE'] | PASS |
| T04 differential-pressure threshold | 29.9 idle and 30 kPa grants A | (True, 10, 1) | PASS |
| T05 highest pressure priority | B receives token for 50 kPa vs A 40 | (10, 2) | PASS |
| T06 equal-pressure arbitration | equal requests alternate from previous grant B to A | (10, 1, 1.0) | PASS |
| T07 isolate proof gate | selected product command OFF; pump disabled; other cell served | ['INT#10', 'INT#1', 'INT#0', 'TRUE', 'REAL#35', 'REAL#12', 'FALSE', 'TRUE', 'TRUE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'WORD#0', 'WORD#0', 'FALSE', 'TRUE'] | PASS |
| T08 wash proof gate | wash command true after isolation, pump false until independent feedback | ['INT#20', 'INT#1', 'INT#0', 'TRUE', 'REAL#35', 'REAL#12', 'FALSE', 'TRUE', 'FALSE', 'TRUE', 'TRUE', 'FALSE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'WORD#0', 'WORD#0', 'FALSE', 'TRUE'] | PASS |
| T09 shared pump/peer continuity | pump on A only and B proved service | ['INT#20', 'INT#1', 'INT#0', 'TRUE', 'REAL#35', 'REAL#12', 'FALSE', 'TRUE', 'FALSE', 'TRUE', 'TRUE', 'FALSE', 'TRUE', 'FALSE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'TRUE', 'WORD#0', 'WORD#0', 'FALSE', 'TRUE'] | PASS |
| T10 native wash/settle timers | state30 after approx 6s proved wash then state40 after settle | (6.21, True, True, 40) | PASS |
| T11 rinse close proof | 4s rinse, held state45 until rinse closed, then state50 | (3.9700000000000002, True, True) | PASS |
| T12 quality plus clean DP gate | quality false or DP>10 prevents reconnect; both true permit product command | (True, True, True) | PASS |
| T13 successful cycle count / token release | count advances exactly 1 only after independent service proof | ['INT#0', 'INT#0', 'INT#0', 'TRUE', 'REAL#10', 'REAL#12', 'TRUE', 'TRUE', 'TRUE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'WORD#1', 'WORD#0', 'TRUE', 'TRUE'] | PASS |
| T14 invalid DP trip | fault103, fail-closed outputs | ['INT#90', 'INT#0', 'INT#103', 'FALSE', 'REAL#-0.1', 'REAL#12', 'FALSE', 'FALSE', 'TRUE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'WORD#1', 'WORD#0', 'FALSE', 'FALSE'] | PASS |
| T15 contradictory feedback trip | fault104, fail-closed output commands | ['INT#90', 'INT#0', 'INT#104', 'FALSE', 'REAL#12', 'REAL#12', 'FALSE', 'FALSE', 'TRUE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'TRUE', 'FALSE', 'FALSE', 'WORD#1', 'WORD#0', 'FALSE', 'FALSE'] | PASS |
| T16 energized proof-loss protection | fault109 drops wash pump | ['INT#90', 'INT#1', 'INT#109', 'FALSE', 'REAL#35', 'REAL#12', 'FALSE', 'FALSE', 'FALSE', 'TRUE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'WORD#1', 'WORD#0', 'FALSE', 'FALSE'] | PASS |
| T17 stage-watchdog timeout | no isolation proof; fault110 near12s | (12.16, 90, 110) | PASS |
| T18 first fault retention / qualified reset | 101 priority, ack valid, reset blocked until causes cleared; no automatic restart | (True, True, True, True, True, True) | PASS |
| S19 operator STOP in active wash | 105 and fail-closed outputs | ['INT#90', 'INT#1', 'INT#105', 'FALSE', 'REAL#35', 'REAL#12', 'FALSE', 'FALSE', 'FALSE', 'TRUE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'WORD#1', 'WORD#0', 'FALSE', 'FALSE'] | PASS |
| S20 selected owner unavailable | 106 and fail-closed outputs | ['INT#90', 'INT#1', 'INT#106', 'FALSE', 'REAL#35', 'REAL#12', 'FALSE', 'FALSE', 'FALSE', 'TRUE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'WORD#1', 'WORD#0', 'FALSE', 'FALSE'] | PASS |
| S21 peer-service loss | 107 and fail-closed outputs | ['INT#90', 'INT#1', 'INT#107', 'FALSE', 'REAL#35', 'REAL#12', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'WORD#1', 'WORD#0', 'FALSE', 'FALSE'] | PASS |
| S22 wash supply loss | 108 and fail-closed outputs | ['INT#90', 'INT#1', 'INT#108', 'FALSE', 'REAL#35', 'REAL#12', 'FALSE', 'FALSE', 'FALSE', 'TRUE', 'TRUE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'FALSE', 'WORD#1', 'WORD#0', 'FALSE', 'FALSE'] | PASS |
[Full source](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration/blob/main/Testing/Native_Functional_Tests.json)
![Graph from actual PLC simulator sampled values; NOT a screenshot](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration/raw/main/Documentation/Native_Observed_Cycle_Trace.png)
Graph from actual PLC simulator sampled values; NOT a screenshot — [source](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration/blob/main/Documentation/Native_Observed_Cycle_Trace.png)

### Engineering source documents
- [Documentation/Dual_Cell_Filtration_Native_Technical_Report.pdf](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration/blob/main/Documentation/Dual_Cell_Filtration_Native_Technical_Report.pdf)
- [Documentation/PLC_Variables.csv](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration/blob/main/Documentation/PLC_Variables.csv)
- [Documentation/Native_Ladder_Network_Register.csv](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration/blob/main/Documentation/Native_Ladder_Network_Register.csv)
- [Documentation/Alarm_Matrix.csv](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration/blob/main/Documentation/Alarm_Matrix.csv)
- [Testing/Native_Simulator_Trace.csv](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration/blob/main/Testing/Native_Simulator_Trace.csv)
- [Testing/Native_Functional_Tests.json](https://github.com/iamprince3/Industrial-Dual-Cell-Filtration/blob/main/Testing/Native_Functional_Tests.json)
