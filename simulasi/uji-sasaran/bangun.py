# Kompilasi library firmware asli + simulator web menjadi alat uji sasaran (build/sim.wasm). Pakai: python bangun.py
import pathlib,subprocess,sys,shutil
U=pathlib.Path(__file__).resolve().parent; R=U.parents[1]; H=R/'simulasi/simulator-web'; L=R/'firmware/lib/LineFollower/src'
(U/'build').mkdir(exist_ok=True)
s=(H/'sim.cpp').read_text(encoding='utf8')
i=s.rindex('}  // extern "C"')
s=s[:i]+'''
SIM_EXPORT(sim_pos) int sim_pos() { return robot.position(); }
SIM_EXPORT(sim_adapt) void sim_adapt(int on) { robot.setAutoAdapt(on != 0); }
SIM_EXPORT(sim_adapted) int sim_adapted() { return robot.adaptResult() | robot.adaptOddMask() << 8; }
SIM_EXPORT(sim_adaptnow) int sim_adaptnow() { robot.adaptStart(); return sim_adapted(); }
SIM_EXPORT(sim_val) int sim_val(int i) { if (!i) robot.readSensors(); return robot.sensorValues()[i]; }
SIM_EXPORT(sim_lost) void sim_lost(int ms) { robot.setLostStopMs(ms); }
SIM_EXPORT(sim_trim) void sim_trim(float k) { robot.setBatteryTrim(k); }
SIM_EXPORT(sim_batcal) int sim_batcal(float v) { return robot.calibrateBattery(v) ? (int)(robot.batteryTrim() * 1000) : 0; }
SIM_EXPORT(sim_plan) int sim_plan(int c, int r, int sx, int sy, int h, int gx, int gy) {
  LfStep st[24];
  int n = LineFollower::planGridRoute(c, r, sx, sy, h, gx, gy, nullptr, 0, st, 24, 120, 80);
  int32_t* o = (int32_t*)asyncBuf;
  for (int k = 0; k < n; k++) { o[2 * k] = st[k].trigger; o[2 * k + 1] = st[k].action; }
  return n;
}
'''+s[i:]
(U/'build/sim.cpp').write_text(s,encoding='utf8')
F=["-target","wasm32-wasi","-O2","-std=gnu++17","-fno-exceptions","-fno-rtti","-I",str(H/'shim'),"-I",str(L),"-I",str(H)]
S=[U/'build/sim.cpp',H/'hal.cpp',L/'LineFollower.cpp',L/'LfRoute.cpp',L/'LfEncoders.cpp',L/'LfProgram.cpp']
def run(*a):
    r=subprocess.run([str(x) for x in a],capture_output=True,text=True); print(r.stdout[-500:],r.stderr[-1500:]); assert r.returncode==0
for f in S: run(sys.executable,'-m','ziglang','c++','-c',*F,f,'-o',U/'build'/(f.stem+'.o'))
run(sys.executable,'-m','ziglang','c++','-target','wasm32-wasi','-O2','-mexec-model=reactor','-s','-o',U/'build/raw.wasm',*[U/'build'/(f.stem+'.o') for f in S])
run(shutil.which('node') or 'C:/Program Files/nodejs/node.exe',H/'asyncify.mjs',U/'build/raw.wasm',U/'build/sim.wasm')
