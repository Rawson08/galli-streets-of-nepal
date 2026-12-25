try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: serial checks always launch the authorized shared Godot runner.
# Some large-world harnesses stall after their final completion marker during engine teardown.
# Only this helper's verified runner child may be stopped, and that outcome is recorded distinctly.
import pathlib, subprocess, sys, time, json, ctypes
from ctypes import wintypes
PY=PYTHON
ROOT=pathlib.Path(gp("@ws")); LOG=ROOT/'_bmad-output/v6/codex_jobs/sf'
class PROCESSENTRY32(ctypes.Structure):
    _fields_=[('dwSize',wintypes.DWORD),('cntUsage',wintypes.DWORD),('th32ProcessID',wintypes.DWORD),('th32DefaultHeapID',ctypes.c_size_t),('th32ModuleID',wintypes.DWORD),('cntThreads',wintypes.DWORD),('th32ParentProcessID',wintypes.DWORD),('pcPriClassBase',wintypes.LONG),('dwFlags',wintypes.DWORD),('szExeFile',wintypes.WCHAR*260)]
def children(pid):
    k=ctypes.windll.kernel32
    k.CreateToolhelp32Snapshot.restype=wintypes.HANDLE
    handle=k.CreateToolhelp32Snapshot(2,0)
    entry=PROCESSENTRY32();entry.dwSize=ctypes.sizeof(entry)
    found=[];ok=k.Process32FirstW(handle,ctypes.byref(entry))
    while ok:
        if entry.th32ParentProcessID==pid:found.append((entry.th32ProcessID,entry.szExeFile))
        ok=k.Process32NextW(handle,ctypes.byref(entry))
    k.CloseHandle(handle)
    return found
JOBS={
 'import':(['--headless','--import','--','--test'],'loading_editor_layout'),
 'assets':(['--headless','res://tests/sf_shots/assets_test.tscn','--','--test'],'[SF] assets done'),
 'assets_fallback':(['--headless','res://tests/sf_shots/assets_test.tscn','--','--test','--no-sf'],'[SF] assets done'),
 'vehicles':(['--headless','res://tests/sf_shots/vehicles_test.tscn','--','--test'],'[SF-VEH] done'),
 'vehicles_fallback':(['--headless','res://tests/sf_shots/vehicles_test.tscn','--','--test','--no-sf'],'[SF-VEH] done'),
 'air_boot_gyro_heli':(['--headless','res://tests/v6_air/air_test.tscn','--','--test','--only=boot,gyro,heli'],'[A] done:'),
 'air_atr_glider':(['--headless','res://tests/v6_air/air_test.tscn','--','--test','--only=atr,glider'],'[A] done:'),
 'autotest':(['--headless','--','--autotest','--test'],'[T] ragdolls active='),
 'cars':(['--headless','res://tests/v6_cars/cars_test.tscn','--','--test'],'[C] done'),
 'vphys':(['--headless','res://tests/v6_vphys/vphys_test.tscn','--','--test'],'[VP] done'),
 'vmodels':(['--headless','res://tests/v6_vmodels/vm_test.tscn','--','--test'],'[VM] done'),
 'cheats':(['--headless','res://tests/cheats/cheat_test.tscn','--','--test'],'[C] done'),
 'shots':(['--audio-driver','Dummy','res://tests/sf_shots/sf_shots.tscn','--','--test','--out=<workspace>/_bmad-output/v6/codex_jobs/sf/shots'],'[SF] shots done'),
 'perf_after':(['--audio-driver','Dummy','res://tests/v6_perf/bench.tscn','--','--test','--scen=thamel_rush','--sec=6','--warm=2','--tag=sf_after'],'[B] done'),
}
def run(name):
    args,marker=JOBS[name]
    path=LOG/(name+'_final.log')
    # Remove/overwrite nothing: each preceding attempt stays at its recorded path.
    if path.exists():
        i=1
        while (LOG/(name+f'_attempt{i}.log')).exists():i+=1
        path=LOG/(name+f'_attempt{i}.log')
    cmd=[PY,'-I',str(ROOT/'tools/godot_run.py'),str(ROOT/'galli-prototype'),'--timeout','900','--log',str(path),'--']+args
    print('SF_CHECK_START',name,flush=True)
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    finished=None;interrupted=False;t0=time.monotonic()
    while p.poll() is None:
        txt=path.read_text(encoding='utf-8',errors='replace') if path.exists() else ''
        if marker in txt and finished is None:finished=time.monotonic()
        if name=='import':finished=None # imports normally exit; a progress label is not completion proof.
        if finished and time.monotonic()-finished>60:
            owned=[child for child in children(p.pid) if child[1].lower()=='godot_v4.7.2-stable_win64_console.exe']
            for pid,exe in owned:
                subprocess.run(['taskkill','/F','/T','/PID',str(pid)],capture_output=True)
                interrupted=True
            finished=None
        time.sleep(1)
    stdout=p.stdout.read()
    txt=path.read_text(encoding='utf-8',errors='replace') if path.exists() else ''
    import re
    failures=len(re.findall(r'\bFAIL\b',txt))
    errors=txt.count('SCRIPT ERROR')+txt.count('Parse Error:')
    result={'job':name,'seconds':round(time.monotonic()-t0,1),'rc':p.returncode,'fail_lines':failures,'script_errors':errors,'completed':marker in txt if name!='import' else p.returncode==0,'shutdown_stopped':interrupted,'log':str(path)}
    (LOG/(name+'_result.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('SF_CHECK_RESULT',json.dumps(result),flush=True)
    if failures or errors or not result['completed']:
        print(stdout[-5000:],flush=True)
        return False
    return True
if __name__=='__main__':
    for name in sys.argv[1:]:
        if not run(name):sys.exit(1)
