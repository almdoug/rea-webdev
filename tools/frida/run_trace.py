import frida, sys, json, os, time, threading
exe, args, outdir, secs = sys.argv[1], sys.argv[2:-2], sys.argv[-2], int(sys.argv[-1])
os.makedirs(outdir, exist_ok=True)
log = open(os.path.join(outdir, 'trace.jsonl'), 'w', encoding='utf-8')
def on_msg(m, data):
    if m['type'] == 'send':
        p = m['payload']; log.write(json.dumps(p) + '\n'); log.flush()
        if p['t'] == 'dump' and data:
            fn = os.path.join(outdir, f"dump_{p['id']}_{os.path.basename(p['file'])}.bin"); open(fn, 'wb').write(data)
        if p['t'] in ('alloc', 'sizes', 'ready', 'dumpfail'): print(json.dumps(p)[:400], flush=True)
    else: print(m, flush=True)
pid = frida.spawn([exe] + args, cwd=os.path.dirname(exe))
s = frida.attach(pid)
sc = s.create_script(open(os.path.join(os.path.dirname(__file__), 'trace_load.js'), encoding='utf-8').read())
sc.on('message', on_msg); sc.load(); frida.resume(pid)
print('pid', pid, flush=True)
time.sleep(secs)
print('done', flush=True)
