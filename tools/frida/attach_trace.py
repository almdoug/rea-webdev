import frida, sys, json, os, time
target, outdir, secs = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.makedirs(outdir, exist_ok=True)
log = open(os.path.join(outdir, 'trace.jsonl'), 'a', encoding='utf-8')
def on_msg(m, data):
    if m['type'] == 'send':
        p = m['payload']; log.write(json.dumps(p) + '\n'); log.flush()
        if data is not None:
            open(os.path.join(outdir, f"{p['t']}_{p.get('id',0)}_{os.path.basename(p.get('p') or p.get('file') or 'x')}.bin"), 'wb').write(data)
        if p['t'] not in ('read', 'open'): print(json.dumps(p)[:600], flush=True)
    else: print(m, flush=True)
s = frida.attach(int(target) if target.isdigit() else target)
sc = s.create_script(open(os.path.join(os.path.dirname(__file__), os.environ.get('AGENT','trace_load.js')), encoding='utf-8').read())
sc.on('message', on_msg); sc.load()
time.sleep(secs); print('done', flush=True)
