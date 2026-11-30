// Detects the compressed blob read in PCS files and reports who touches it / allocates the output.
const EXT = /\.(wdc|wwh|wwp|wdg|wwn|wws|wwt)$/i;
const handles = {};       // handle -> {p, u32s:[]}
let seq = 0;
function loc(a) { const m = Process.findModuleByAddress(a); return m ? `${m.name}+0x${a.sub(m.base).toString(16)}` : a.toString(); }

const kb = Process.getModuleByName('KernelBase.dll');
Interceptor.attach(kb.getExportByName('CreateFileW'), {
  onEnter(a) { this.p = a[0].readUtf16String(); },
  onLeave(r) { if (this.p && EXT.test(this.p) && r.toInt32() != -1) handles[r.toString()] = {p: this.p, u32s: []}; }
});
Interceptor.attach(kb.getExportByName('CloseHandle'), { onEnter(a) { delete handles[a[0].toString()]; } });
Interceptor.attach(kb.getExportByName('ReadFile'), {
  onEnter(a) { this.h = a[0].toString(); this.b = a[1]; this.n = a[2].toInt32(); this.rd = a[3]; },
  onLeave(r) {
    const st = handles[this.h]; if (!st) return;
    const got = this.rd.isNull() ? this.n : this.rd.readU32();
    if (got >= 256 && this.b.readU32() == 0x00534350) { scanPcs(this.b, got, st.p); return; }
    if (got == 4) { st.u32s.push(this.b.readU32()); if (st.u32s.length > 8) st.u32s.shift(); return; }
    if (got < 64) return;
    const u = st.u32s, i = u.lastIndexOf(got);
    if (i < 0 || i + 1 >= u.length) return;
    report(this.b, got, u[i + 1], st.p, this.context);
  }
});
// Whole-file read: find "FE ED 98 E1 | u32 tag | 04 | u32 comp | u32 decomp" blocks inside the buffer.
function scanPcs(b, n, p) {
  const u8 = new Uint8Array(b.readByteArray(n));
  for (let i = 0; i + 17 < n; i++) {
    if (u8[i]==0xfe && u8[i+1]==0xed && u8[i+2]==0x98 && u8[i+3]==0xe1 && u8[i+8]==4) {
      const dv = new DataView(u8.buffer, i + 9), c = dv.getUint32(0, true), d = dv.getUint32(4, true);
      const start = i + 17;
      if (c > 16 && d > c && d < 64e6 && start + c <= n + 8) { report(b.add(start), Math.min(c, n - start), d, p, null); }
    }
  }
}
function report(buf, comp, decomp, p, ctx) {
  const id = ++seq;
  const bt = ctx ? Thread.backtrace(ctx, Backtracer.FUZZY).slice(0, 10).map(loc) : [];
  send({t:'blob', id, p, comp, decomp, head: hex(buf, 16), bt});
  send({t:'blobdata', id, p}, buf.readByteArray(comp));
  watch(id, buf, comp, p);
  if (decomp >= 512) armAlloc(id, decomp, p);
}
function hex(p, n) { return Array.from(new Uint8Array(p.readByteArray(n))).map(x => x.toString(16).padStart(2, '0')).join(' '); }

function watch(id, buf, n, p) {
  try {
    MemoryAccessMonitor.enable([{base: buf, size: Math.min(n, 4096)}], {
      onAccess(d) {
        send({t:'access', id, p, op: d.operation, from: loc(d.from), addr: d.address.sub(buf).toInt32(), thread: d.threadId});
      }
    });
    setTimeout(() => { try { MemoryAccessMonitor.disable(); } catch (e) {} }, 3000);
  } catch (e) { send({t:'watchfail', e: '' + e}); }
}

const rtlAlloc = Process.getModuleByName('ntdll.dll').getExportByName('RtlAllocateHeap');
let allocHook = null, timer = null; const want = {};
function armAlloc(id, d, p) {
  want[d] = {id, p};
  if (timer) clearTimeout(timer);
  timer = setTimeout(() => { if (allocHook) { allocHook.detach(); allocHook = null; } for (const k in want) delete want[k]; }, 3000);
  if (allocHook) return;
  allocHook = Interceptor.attach(rtlAlloc, {
    onEnter(a) { this.s = a[2].toUInt32(); },
    onLeave(r) {
      const s = this.s;
      for (const k in want) {
        const d = +k;
        if (s >= d && s <= d + 16) {
          const w = want[k], ptr = r; delete want[k];
          const bt = Thread.backtrace(this.context, Backtracer.FUZZY).slice(0, 12).map(loc);
          send({t:'alloc', id: w.id, p: w.p, size: s, ptr: r.toString(), bt});
          setTimeout(() => { try { send({t:'out', id: w.id, p: w.p}, ptr.readByteArray(d)); } catch (e) { send({t:'outfail', e: '' + e}); } }, 1000);
        }
      }
    }
  });
}
send({t:'ready'});
