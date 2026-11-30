// Tracks WEBDEV source-file reads and allocations matching the PCS uncompressed size.
const EXT = /\.(wdc|wwh|wwp|wdg|wwn|wws|wwt)$/i;
const handles = {};
const want = {};          // uncompressed size -> file
let seq = 0;

function parseSizes(buf, len, path) {
  const u8 = new Uint8Array(buf.readByteArray(len));
  for (let i = 0; i + 17 < u8.length; i++) {
    if (u8[i]==0xfe && u8[i+1]==0xed && u8[i+2]==0x98 && u8[i+3]==0xe1) {
      const dv = new DataView(u8.buffer, i+4);
      const tag = dv.getUint32(0, true);
      if (u8[i+8] == 4) {
        const c = dv.getUint32(5, true), d = dv.getUint32(9, true);
        if (d > 64 && d < 50e6 && c < d) { want[d] = path; send({t:'sizes', path, tag, comp:c, decomp:d, off:i}); }
      }
    }
  }
}

const k32 = Process.getModuleByName('KernelBase.dll');
Interceptor.attach(k32.getExportByName('CreateFileW'), {
  onEnter(a) { this.p = a[0].readUtf16String(); },
  onLeave(r) { if (this.p && EXT.test(this.p) && r.toInt32() != -1) { handles[r.toString()] = this.p; send({t:'open', p:this.p}); } }
});
Interceptor.attach(k32.getExportByName('ReadFile'), {
  onEnter(a) { this.h = a[0].toString(); this.b = a[1]; this.n = a[2].toInt32(); this.rd = a[3]; },
  onLeave(r) {
    const p = handles[this.h]; if (!p) return;
    const got = this.rd.isNull() ? this.n : this.rd.readU32();
    send({t:'read', p, got});
    if (got > 0) { parseSizes(this.b, Math.min(got, 4096), p); if (Object.keys(want).length) armAlloc(); }
  }
});
Interceptor.attach(k32.getExportByName('CloseHandle'), { onEnter(a) { delete handles[a[0].toString()]; } });

// Allocation hook is armed only for a short window after a source file read (the heap is too hot to hook permanently).
const ntdll = Process.getModuleByName('ntdll.dll');
const rtlAlloc = ntdll.getExportByName('RtlAllocateHeap');
let allocHook = null, disarmTimer = null;
function armAlloc() {
  if (disarmTimer) clearTimeout(disarmTimer);
  disarmTimer = setTimeout(() => { if (allocHook) { allocHook.detach(); allocHook = null; } for (const k in want) delete want[k]; }, 3000);
  if (allocHook) return;
  allocHook = Interceptor.attach(rtlAlloc, {
    onEnter(a) { this.s = a[2].toUInt32(); },
    onLeave(r) {
      const s = this.s;
      for (const d in want) {
        const dd = +d;
        if (s >= dd && s <= dd + 64) {
          const id = ++seq, ptr = r, file = want[d];
          const bt = Thread.backtrace(this.context, Backtracer.FUZZY).slice(0, 14).map(x => DebugSymbol.fromAddress(x).toString());
          send({t:'alloc', id, size:s, file, bt});
          setTimeout(() => { try { send({t:'dump', id, file, size:dd}, ptr.readByteArray(dd)); } catch (e) { send({t:'dumpfail', id, e:''+e}); } }, 1500);
        }
      }
    }
  });
}
send({t:'ready'});
