function ['0x20b40', '0x20c4d']
>>00020b40: mov      qword ptr [rsp + 8], rbx
  00020b45: mov      qword ptr [rsp + 0x10], rsi
  00020b4a: push     rdi
  00020b4b: sub      rsp, 0x20
  00020b4f: mov      rdi, qword ptr [rsp + 0x50]
  00020b54: mov      rbx, rdx
  00020b57: mov      rsi, r8
  00020b5a: mov      edx, dword ptr [rdi]
  00020b5c: xor      r8d, r8d
  00020b5f: mov      r11, rcx
  00020b62: mov      r10d, r8d
  00020b65: cmp      edx, 0x10000
  00020b6b: jne      0x20b8b
  00020b6d: mov      r9, rdi
  00020b70: mov      r8, rsi
  00020b73: mov      rdx, rbx
  00020b76: call     0x20cc0
  00020b7b: mov      rbx, qword ptr [rsp + 0x30]
  00020b80: mov      rsi, qword ptr [rsp + 0x38]
  00020b85: add      rsp, 0x20
  00020b89: pop      rdi
  00020b8a: ret      
  00020b8b: mov      ecx, r9d
  00020b8e: movzx    eax, r9b
  00020b92: shr      ecx, 0x10
  00020b95: shl      eax, 8
  00020b98: add      ecx, eax
  00020b9a: lea      ecx, [rcx + rcx + 1]
  00020b9e: and      ecx, 0x1ffff
  00020ba4: cmp      r8w, word ptr [rbx + rcx*2]
  00020ba9: je       0x20bcd
  00020bab: nop      dword ptr [rax + rax]
  00020bb0: lea      eax, [rcx + r10 + 0x3fb]
  00020bb8: inc      r10d
  00020bbb: movzx    ecx, ax
  00020bbe: add      ecx, ecx
  00020bc0: cmp      r10d, 0xa
  00020bc4: ja       0x20c07
  00020bc6: cmp      r8w, word ptr [rbx + rcx*2]
  00020bcb: jne      0x20bb0
  00020bcd: mov      word ptr [rbx + rcx*2], dx
  00020bd1: mov      eax, dword ptr [rdi]
  00020bd3: lea      edx, [rax + 1]
  00020bd6: mov      dword ptr [rsi + rax*4], r9d
  00020bda: mov      dword ptr [rdi], edx
  00020bdc: mov      ecx, dword ptr [r11 + 0x50]
  00020be0: cmp      ecx, 0x10
  00020be3: jae      0x20bf7
  00020be5: mov      eax, 1
  00020bea: shl      eax, cl
  00020bec: cmp      edx, eax
  00020bee: jbe      0x20bf7
  00020bf0: lea      eax, [rcx + 1]
  00020bf3: mov      dword ptr [r11 + 0x50], eax
  00020bf7: mov      rbx, qword ptr [rsp + 0x30]
  00020bfc: mov      rsi, qword ptr [rsp + 0x38]
  00020c01: add      rsp, 0x20
  00020c05: pop      rdi
  00020c06: ret      
  00020c07: mov      ecx, dword ptr [r11 + 0x50]
  00020c0b: cmp      ecx, 0x10
  00020c0e: jae      0x20c22
  00020c10: mov      eax, 1
  00020c15: shl      eax, cl
  00020c17: cmp      edx, eax
  00020c19: jne      0x20c22
  00020c1b: lea      eax, [rcx + 1]
  00020c1e: mov      dword ptr [r11 + 0x50], eax
  00020c22: xor      edx, edx
  00020c24: mov      rcx, r11
  00020c27: call     0x20df0
  00020c2c: mov      r9, rdi
  00020c2f: mov      r8, rsi
  00020c32: mov      rdx, rbx
  00020c35: mov      rcx, r11
  00020c38: call     0x20a80
  00020c3d: mov      rbx, qword ptr [rsp + 0x30]
  00020c42: mov      rsi, qword ptr [rsp + 0x38]
  00020c47: add      rsp, 0x20
  00020c4b: pop      rdi
  00020c4c: ret      
  00020c50: mov      qword ptr [rsp + 8], rbx
  00020c55: push     rdi
  00020c56: sub      rsp, 0x20
  00020c5a: mov      rdi, r9
  00020c5d: mov      rbx, r8
  00020c60: mov      rax, rdx
  00020c63: test     rdx, rdx
  00020c66: je       0x20c78
  00020c68: xor      edx, edx
  00020c6a: mov      r8d, 0x40000
  00020c70: mov      rcx, rax
  00020c73: call     0x36f5c
  00020c78: mov      r10d, 1
  00020c7e: lea      rdx, [rbx + 4]
  00020c82: test     rdx, rdx
  00020c85: je       0x20c94
  00020c87: lea      eax, [r10 - 1]
  00020c8b: movzx    ecx, al
  00020c8e: bts      ecx, 8
  00020c92: mov      dword ptr [rdx], ecx
  00020c94: inc      r10d
  00020c97: add      rdx, 4
  00020c9b: cmp      r10d, 0x100
  00020ca2: jbe      0x20c82
  00020ca4: mov      dword ptr [rdi], 0x102
  00020caa: mov      rbx, qword ptr [rsp + 0x30]
  00020caf: add      rsp, 0x20
  00020cb3: pop      rdi
  00020cb4: ret      
  00020cc0: push     rbx
  00020cc2: sub      rsp, 0x20
  00020cc6: movsd    xmm0, qword ptr [rcx + 0x60]
  00020ccb: movsd    xmm1, qword ptr [rip + 0x24635]
  00020cd3: movsd    xmm3, qword ptr [rcx + 0x68]
  00020cd8: mov      r11, r8
  00020cdb: mov      rbx, rdx
  00020cde: mov      r10, rcx
  00020ce1: divsd    xmm0, qword ptr [rcx + 0x58]
  00020ce6: movapd   xmm2, xmm1
  00020cea: subsd    xmm2, xmm0
  00020cee: comisd   xmm2, xmm3
  00020cf2: jbe      0x20cff
  00020cf4: movsd    qword ptr [rcx + 0x68], xmm2
  00020cf9: add      rsp, 0x20
  00020cfd: pop      rbx
  00020cfe: ret      
  00020cff: movsd    xmm0, qword ptr [rip + 0x24609]
  00020d07: subsd    xmm1, xmm3
  00020d0b: comisd   xmm0, xmm1
  00020d0f: jbe      0x20d15
  00020d11: movapd   xmm1, xmm0
  00020d15: addsd    xmm1, xmm2
  00020d19: comisd   xmm3, xmm1
  00020d1d: jbe      0x20d34
  00020d1f: xor      edx, edx
  00020d21: call     0x20df0
  00020d26: mov      r8, r11
  00020d29: mov      rdx, rbx
  00020d2c: mov      rcx, r10
  00020d2f: call     0x20a80
  00020d34: add      rsp, 0x20
  00020d38: pop      rbx
  00020d39: ret      
  00020d40: mov      qword ptr [rsp + 8], rbx
  00020d45: mov      qword ptr [rsp + 0x10], rbp
  00020d4a: mov      qword ptr [rsp + 0x18], rsi
  00020d4f: mov      qword ptr [rsp + 0x20], rdi
  00020d54: push     r12
  00020d56: sub      rsp, 0x30
  00020d5a: mov      rdi, qword ptr [rsp + 0x60]
  00020d5f: movaps   xmmword ptr [rsp + 0x20], xmm6
  00020d64: movsd    xmm6, qword ptr [rip + 0x2459c]
  00020d6c: movzx    eax, r9w
  00020d70: mov      rbp, r8
  00020d73: mov      r12, rdx
  00020d76: mov      rbx, rcx
  00020d79: nop      dword ptr [rax]
  00020d80: inc      dword ptr [rdi]
  00020d82: movsd    xmm0, qword ptr [rbx + 0x58]
  00020d87: movzx    esi, ax
  00020d8a: addsd    xmm0, xmm6
  00020d8e: movsd    qword ptr [rbx + 0x58], xmm0
  00020d93: mov      edx, dword ptr [rdi]
  00020d95: cmp      rdx, qword ptr [rbx + 0x10]
  00020d99: jae      0x20dc0
  00020d9b: mov      rcx, qword ptr [rbx + 8]
  00020d9f: mov      r8, rbp
  00020da2: movzx    r9d, byte ptr [rcx + rdx]
  00020da7: movzx    ecx, ax
  00020daa: mov      rdx, r12
  00020dad: shl      ecx, 0x10
  00020db0: or       r9d, ecx
  00020db3: mov      rcx, rbx
  00020db6: call     0x20ad0
  00020dbb: test     ax, ax
  00020dbe: jne      0x20d80
  00020dc0: mov      rbx, qword ptr [rsp + 0x40]
  00020dc5: mov      rbp, qword ptr [rsp + 0x48]
  00020dca: mov      rdi, qword ptr [rsp + 0x58]
  00020dcf: movaps   xmm6, xmmword ptr [rsp + 0x20]
  00020dd4: movzx    eax, si
  00020dd7: mov      rsi, qword ptr [rsp + 0x50]
  00020ddc: add      rsp, 0x30
  00020de0: pop      r12
  00020de2: ret      
  00020df0: mov      r8, rcx
  00020df3: mov      ecx, dword ptr [rcx + 0x74]
  00020df6: movzx    eax, dx
  00020df9: mov      edx, dword ptr [r8 + 0x50]
  00020dfd: shl      eax, cl
  00020dff: or       dword ptr [r8 + 0x70], eax
  00020e03: add      edx, ecx
  00020e05: mov      dword ptr [r8 + 0x74], edx
  00020e09: cmp      edx, 7
  00020e0c: jbe      0x20e55
  00020e0e: movsd    xmm1, qword ptr [rip + 0x244f2]
  00020e16: nop      word ptr [rax + rax]
  00020e20: mov      edx, dword ptr [r8 + 0x78]
  00020e24: movzx    eax, byte ptr [r8 + 0x70]
  00020e29: mov      rcx, qword ptr [r8 + 0x18]
  00020e2d: mov      byte ptr [rdx + rcx], al
  00020e30: inc      dword ptr [r8 + 0x78]
  00020e34: shr      dword ptr [r8 + 0x70], 8
  00020e39: movsd    xmm0, qword ptr [r8 + 0x60]
  00020e3f: addsd    xmm0, xmm1
  00020e43: add      dword ptr [r8 + 0x74], -8
  00020e48: movsd    qword ptr [r8 + 0x60], xmm0
  00020e4e: cmp      dword ptr [r8 + 0x74], 7
  00020e53: ja       0x20e20
  00020e55: repz ret 
  00020e60: cmp      dword ptr [rcx + 0x74], 0
  00020e64: jbe      0x20e7f
  00020e66: movzx    eax, byte ptr [rcx + 0x70]
  00020e6a: mov      r8d, dword ptr [rcx + 0x78]
  00020e6e: mov      rdx, qword ptr [rcx + 0x18]
  00020e72: mov      byte ptr [r8 + rdx], al
  00020e76: inc      dword ptr [rcx + 0x78]
  00020e79: xor      eax, eax
  00020e7b: mov      qword ptr [rcx + 0x70], rax
  00020e7f: repz ret 
