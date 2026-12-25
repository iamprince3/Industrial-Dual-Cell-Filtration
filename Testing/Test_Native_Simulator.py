from __future__ import print_function
import os, time, json, traceback
root=r"D:\Project\Dual_Cell_Filtration"
f=open(os.path.join(root,"Native_Functional_Tests.log"),"w")
rows=[];t0=time.time()
tracef=open(os.path.join(root,"Native_Simulator_Trace.csv"),"w")
tags=["iState","iOwner","iFaultCode","xRun","rDpA","rDpB","xServiceCmdA","xServiceCmdB","xServiceProofA","xServiceProofB","xIsolationProofA","xIsolationProofB","xWashCmdA","xWashCmdB","xWashProofA","xWashProofB","xRinseCmdA","xRinseCmdB","xRinseProofA","xRinseProofB","xPumpCmd","wCyclesA","wCyclesB","xProvedServiceA","xProvedServiceB"]
tracef.write("wall_seconds,scenario,"+",".join(tags)+"\n")
prefix="GVL_Filter."
def w(s):f.write(str(s)+"\n");f.flush()
def clean(v):return str(v).strip()
def v(tag):return clean(a.read_value(prefix+tag))
def b(tag):return v(tag).upper().split("#")[-1]=="TRUE"
def num(tag):
 z=v(tag).upper()
 if "#16#" in z:return int(z.split("#16#")[-1],16)
 if z.startswith("16#"):return int(z[3:],16)
 return float(z.split("#")[-1])
def state():return int(num("iState"))
def owner():return int(num("iOwner"))
def fault():return int(num("iFaultCode"))
def wr(**kwargs):
 for k,val in kwargs.items():a.set_prepared_value(prefix+k,("TRUE" if val else "FALSE") if type(val)==bool else str(val))
 a.write_prepared_values()
 time.sleep(.16)
def pulse(tag):
 wr(**{tag:False});time.sleep(.12)
 wr(**{tag:True});time.sleep(.12)
 wr(**{tag:False})
def trace(label):
 z=[clean(x) for x in a.read_values(tuple(prefix+tag for tag in tags))]
 tracef.write(str(round(time.time()-t0,3))+","+label+","+",".join(z)+"\n");tracef.flush();return z
def waitfor(condition,seconds,label,interval=.12):
 end=time.time()+seconds
 while time.time()<end:
  trace(label)
  if condition():return True
  time.sleep(interval)
 return bool(condition())
def report(id,expected,observed,ok):
 rows.append({"id":id,"expected":expected,"observed":str(observed),"pass":bool(ok)})
 w(("PASS " if ok else "FAIL ")+id+" | "+expected+" | "+str(observed))
def baseline():
 # Stop in virtual target, return feedback to safe closed route state, clear simulated causes.
 wr(xStop=True,xStart=False,xReset=False,xAck=False,xManualRequestA=False,xManualRequestB=False,xEmergencyStop=False,xExternalFault=False,rDpA=12.0,rDpB=12.0,xAvailableA=True,xAvailableB=True,xWashSupply=True,xServiceProofA=True,xServiceProofB=True,xIsolationProofA=False,xIsolationProofB=False,xWashProofA=False,xWashProofB=False,xRinseProofA=False,xRinseProofB=False,xQualityA=True,xQualityB=True)
 wr(xStop=False)
 pulse("xReset")
 if not waitfor(lambda:state()==0 and not b("xFault"),3,"baseline"):raise Exception("Baseline reset unsuccessful "+str((state(),owner(),fault())))
def start():
 pulse("xStart")
 return waitfor(lambda:b("xRun") and b("xServiceCmdA") and b("xServiceCmdB"),3,"start")
def requestA():
 wr(rDpA=35.0,rDpB=12.0)
 return waitfor(lambda:state()==10 and owner()==1,3,"grant_A")
def isolateA():
 wr(xServiceProofA=False,xIsolationProofA=True)
 return waitfor(lambda:state()==20,3,"isolate_A")
def prepareA():
 baseline()
 if not start():raise Exception("Unable to start healthy baseline")
 if not requestA():raise Exception("A not granted "+str((state(),owner(),fault(),v("xPendingA"))))
 if not isolateA():raise Exception("Isolation proof did not permit wash")
def safe_outputs():
 return not any(b(tag) for tag in ["xServiceCmdA","xServiceCmdB","xWashCmdA","xWashCmdB","xRinseCmdA","xRinseCmdB","xPumpCmd"])
p=None;a=None
try:
 p=projects.open(os.path.join(root,"Dual_Cell_Automatic_Filtration.project"));app=p.active_application
 devs=[d for d in p.get_children(False) if hasattr(d,"get_simulation_mode")]
 if len(devs)!=1:raise Exception("Cannot uniquely locate device")
 d=devs[0];d.set_simulation_mode(True)
 if not d.get_simulation_mode():raise Exception("Isolated simulation flag not asserted: no login")
 w("Verified simulation mode on "+d.get_name()+". No physical I/O communication.")
 a=online.create_online_application(app);a.login(OnlineChangeOption.Never,False);a.start();time.sleep(.5)
 w("Application state "+str(a.application_state))
 baseline()
 report("T01 stopped initialization","run false, owner 0, no output commands",(b("xRun"),owner(),safe_outputs()),not b("xRun") and owner()==0 and safe_outputs())
 wr(xStart=True,xStop=True);time.sleep(.3)
 report("T02 STOP priority","simultaneous START/STOP does not run",(b("xRun"),safe_outputs()),not b("xRun") and safe_outputs())
 wr(xStart=False,xStop=False)
 report("T03 healthy start / dual service","both product commands proved, no service alarm false",trace("dual_service") if start() else trace("dual_service_failure"),b("xProvedServiceA") and b("xProvedServiceB") and not b("xNoService"))
 wr(rDpA=29.9,rDpB=12.0);time.sleep(.3)
 wasIdle=state()==0
 wr(rDpA=30.0)
 gotA=waitfor(lambda:state()==10 and owner()==1,3,"threshold")
 report("T04 differential-pressure threshold","29.9 idle and 30 kPa grants A",(wasIdle,state(),owner()),wasIdle and gotA)
 baseline();start();wr(rDpA=40.0,rDpB=50.0)
 gotB=waitfor(lambda:owner()==2 and state()==10,3,"highest_dp")
 report("T05 highest pressure priority","B receives token for 50 kPa vs A 40",(state(),owner()),gotB)
 baseline();start();wr(rDpA=40.0,rDpB=40.0)
 gotTie=waitfor(lambda:owner()==1 and state()==10,3,"fair_equal")
 report("T06 equal-pressure arbitration","equal requests alternate from previous grant B to A",(state(),owner(),num("iLastGrant")),gotTie)
 baseline();start();requestA()
 report("T07 isolate proof gate","selected product command OFF; pump disabled; other cell served",trace("isolation_unproved"),state()==10 and not b("xServiceCmdA") and not b("xPumpCmd") and b("xProvedServiceB"))
 iso=isolateA()
 report("T08 wash proof gate","wash command true after isolation, pump false until independent feedback",trace("wash_unproved"),iso and b("xWashCmdA") and not b("xPumpCmd"))
 wr(xWashProofA=True);beg=time.time()
 alive=waitfor(lambda:b("xPumpCmd"),2,"wash_proved")
 report("T09 shared pump/peer continuity","pump on A only and B proved service",trace("wash_running"),alive and b("xWashCmdA") and not b("xWashCmdB") and b("xProvedServiceB") and not b("xRinseCmdA"))
 # maintain established proof through the wash period; once wash ends close independent proof.
 settle=waitfor(lambda:state()==30,9,"wash_to_settle")
 dur=time.time()-beg
 wr(xWashProofA=False)
 rinse=waitfor(lambda:state()==40,5,"settle_to_rinse")
 report("T10 native wash/settle timers","state30 after approx 6s proved wash then state40 after settle",(round(dur,2),settle,rinse,state()),settle and rinse and 5.2<dur<8.5 and not b("xPumpCmd"))
 wr(xRinseProofA=True);rstart=time.time()
 close=waitfor(lambda:state()==45,7,"rinse_duration")
 rdur=time.time()-rstart
 held=state()==45 and not b("xServiceCmdA") and not b("xRinseCmdA")
 wr(xRinseProofA=False,xQualityA=False,rDpA=9.0)
 reconnect=waitfor(lambda:state()==50,3,"close_rinse")
 report("T11 rinse close proof","4s rinse, held state45 until rinse closed, then state50",(round(rdur,2),held,reconnect),close and held and reconnect and 3.2<rdur<6.5)
 before=int(num("wCyclesA"));time.sleep(.4)
 qheld=state()==50 and not b("xServiceCmdA") and int(num("wCyclesA"))==before
 wr(xQualityA=True,rDpA=11.0);time.sleep(.3)
 dphold=state()==50 and not b("xServiceCmdA")
 wr(rDpA=10.0)
 command=waitfor(lambda:b("xServiceCmdA"),2,"gate_quality_dp")
 report("T12 quality plus clean DP gate","quality false or DP>10 prevents reconnect; both true permit product command",(qheld,dphold,command),qheld and dphold and command and int(num("wCyclesA"))==before)
 wr(xIsolationProofA=False,xServiceProofA=True)
 complete=waitfor(lambda:state()==0 and owner()==0,3,"completion")
 report("T13 successful cycle count / token release","count advances exactly 1 only after independent service proof",trace("complete"),complete and int(num("wCyclesA"))==before+1 and b("xProvedServiceA") and b("xProvedServiceB"))
 baseline();start();wr(rDpA=-0.1)
 ok=waitfor(lambda:state()==90 and fault()==103,3,"invalid_dp")
 report("T14 invalid DP trip","fault103, fail-closed outputs",trace("dp_fault"),ok and safe_outputs())
 baseline();start();wr(xWashProofA=True,xRinseProofA=True)
 ok=waitfor(lambda:state()==90 and fault()==104,3,"route_conflict")
 report("T15 contradictory feedback trip","fault104, fail-closed output commands",trace("route_conflict"),ok and safe_outputs())
 prepareA();wr(xWashProofA=True);waitfor(lambda:b("xPumpCmd"),2,"pump_before_loss");wr(xWashProofA=False)
 ok=waitfor(lambda:state()==90 and fault()==109,3,"wash_proof_loss")
 report("T16 energized proof-loss protection","fault109 drops wash pump",trace("proofloss"),ok and safe_outputs())
 baseline();start();requestA()
 deadline=time.time()
 out=waitfor(lambda:state()==90 and fault()==110,15,"stuck_isolation_timeout",.3)
 report("T17 stage-watchdog timeout","no isolation proof; fault110 near12s",(round(time.time()-deadline,2),state(),fault()),out and safe_outputs())
 baseline();start();wr(xEmergencyStop=True,xExternalFault=True)
 trip=waitfor(lambda:state()==90 and fault()==101,3,"first_trip")
 pulse("xAck");acked=b("xAlarmAck")
 wr(xEmergencyStop=False);time.sleep(.3);held=fault()==101
 pulse("xReset");blocked=state()==90 and fault()==101
 wr(xExternalFault=False);pulse("xReset")
 reset=waitfor(lambda:state()==0 and not b("xRun") and fault()==0,3,"qualified_reset")
 report("T18 first fault retention / qualified reset","101 priority, ack valid, reset blocked until causes cleared; no automatic restart",(trip,acked,held,blocked,reset,safe_outputs()),trip and acked and held and blocked and reset and safe_outputs())
 # Supplemental safety cases, listed independently not silently conflated with baseline 18.
 prepareA();wr(xWashProofA=True);waitfor(lambda:b("xPumpCmd"),2,"stop_before")
 wr(xStop=True)
 ok=waitfor(lambda:state()==90 and fault()==105,3,"stop_active")
 report("S19 operator STOP in active wash","105 and fail-closed outputs",trace("stop_active"),ok and safe_outputs())
 prepareA();wr(xAvailableA=False)
 ok=waitfor(lambda:state()==90 and fault()==106,3,"owner_unavailable")
 report("S20 selected owner unavailable","106 and fail-closed outputs",trace("owner_unavailable"),ok and safe_outputs())
 prepareA();wr(xServiceProofB=False)
 ok=waitfor(lambda:state()==90 and fault()==107,3,"peer_lost")
 report("S21 peer-service loss","107 and fail-closed outputs",trace("peer_lost"),ok and safe_outputs())
 prepareA();wr(xWashSupply=False)
 ok=waitfor(lambda:state()==90 and fault()==108,3,"wash_supply_loss")
 report("S22 wash supply loss","108 and fail-closed outputs",trace("supply_loss"),ok and safe_outputs())
 baseline()
except Exception:w(traceback.format_exc())
finally:
 if a:
  try:
   a.stop();a.logout();w("Native simulator stopped and logged out")
  except Exception as e:w("STOP/LOGOUT "+str(e))
  try:a.Dispose()
  except:pass
 if p:
  try:p.close()
  except:pass
 with open(os.path.join(root,"Native_Functional_Tests.json"),"w") as out:json.dump({"execution":"CODESYS built-in simulation","elapsed_s":time.time()-t0,"executed":len(rows),"passed":sum(1 for row in rows if row["pass"]),"results":rows},out,indent=2)
 w("Executed "+str(len(rows))+" passed "+str(sum(1 for row in rows if row["pass"])))
 tracef.close();f.close()
