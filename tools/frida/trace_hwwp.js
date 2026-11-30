// Minimal-impact tracer: on whole-file reads of PCS sources, put a hardware read watchpoint on the
// compressed stream (reading thread only) and report the first instruction that touches it.
const EXT = /\.(wdc|wwh|wwn|wdg|wwt)$/i;
const handles = {};
let seq = 0, armed = null;   // {id, tid, addr, p}
function loc(a) { const m = Process.findModuleByAddress(a); return m ? `${m.name}+0x${a.sub(m.base).toString(16)}` : a.toString(); }
function findThread(tid) { return Process.enumerateThreads().find(t => t.id === tid); }

Process.setExceptionHandler(d => {
  if (!armed || d.type !== 'single-step') return false;
  const t = findThread(Process.getCurrentThreadId());
  if (!t || t.id !== armed.tid) return false;
  try { t.unsetHardwareWatchpoint(0); } catch (e) {}
  const pc = d.context.pc;
  const bt = Thread.backtrace(d.context, Backtracer.FUZZY).slice(0, 12).map(loc);
  send({t:'hit', id: armed.id, p: armed.p, pc: loc(pc), mem: d.memory ? d.memory.address.sub(armed.addr).toInt32() : null, bt,
        regs: {rcx: d.context.rcx.toString(), rdx: d.context.rdx.toString(), r8: d.context.r8.toString(), r9: d.context.r9.toString()}});
  armed = null;
  return true;
});

const kb = Process.getModuleByName('KernelBase.dll');
Interceptor.attach(kb.getExportByName('CreateFileW'), {
  onEnter(a) { this.p = a[0].readUtf16String(); },
  onLeave(r) { if (this.p && EXT.test(this.p) && r.toInt32() != -1) handles[r.toString()] = this.p; }
});
Interceptor.attach(kb.getExportByName('CloseHandle'), { onEnter(a) { delete handles[a[0].toString()]; } });
Interceptor.attach(kb.getExportByName('ReadFile'), {
  onEnter(a) { this.h = a[0].toString(); this.b = a[1]; this.n = a[2].toInt32(); this.rd = a[3]; },
  onLeave(r) {
    const p = handles[this.h]; if (!p || armed) return;
    const got = this.rd.isNull() ? this.n : this.rd.readU32();
    if (got < 256 || this.b.readU32() != 0x00534350) return;
    const u8 = new Uint8Array(this.b.readByteArray(got));
    for (let i = 0; i + 40 < got; i++) {
      if (u8[i]==0xfe && u8[i+1]==0xed && u8[i+2]==0x98 && u8[i+3]==0xe1 && u8[i+8]==4) {
        const dv = new DataView(u8.buffer, i + 9), c = dv.getUint32(0, true), d = dv.getUint32(4, true);
        if (!(c > 16 && d > c && d < 64e6)) continue;
        const id = ++seq, addr = this.b.add(i + 17 + 8);   // a few bytes into the stream
        const tid = Process.getCurrentThreadId(), t = findThread(tid);
        send({t:'blob', id, p, comp: c, decomp: d, streamOff: i + 17, tid});
        try { t.setHardwareWatchpoint(0, addr, 1, 'r'); armed = {id, tid, addr, p}; }
        catch (e) { send({t:'wpfail', e: '' + e}); }
        setTimeout(() => { if (armed && armed.id === id) { try { findThread(tid).unsetHardwareWatchpoint(0); } catch (e) {} send({t:'timeout', id}); armed = null; } }, 5000);
        return;
      }
    }
  }
});
send({t:'ready'});
