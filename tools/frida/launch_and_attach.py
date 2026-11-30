import frida, subprocess, sys, time, os
exe, proj, outdir, secs = sys.argv[1:5]
subprocess.Popen([exe, proj], cwd=os.path.dirname(exe), creationflags=0x00000008)  # DETACHED_PROCESS
dev = frida.get_local_device()
for _ in range(120):
    ps = [p for p in dev.enumerate_processes() if p.name.lower() == 'webdev64local.exe']
    if ps: break
    time.sleep(0.5)
else: sys.exit('WEBDEV64Local.exe did not start')
print('attaching', ps[0].pid, flush=True)
subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'attach_trace.py'), str(ps[0].pid), outdir, secs])
