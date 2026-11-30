function None
>>00020670: mov      rax, qword ptr [rcx + 8]
  00020674: movzx    edx, byte ptr [rax]
  00020677: test     dl, dl
  00020679: je       0x20688
  0002067b: cmp      dl, 4
  0002067e: je       0x20683
  00020680: xor      eax, eax
  00020682: ret      
  00020683: jmp      0x20690
  00020688: jmp      0xaa08
  0002068d: int3     
  0002068e: int3     
  0002068f: int3     
  00020690: mov      qword ptr [rsp + 0x20], rbx
  00020695: push     rbp
  00020696: push     rsi
  00020697: push     rdi
  00020698: push     r12
  0002069a: push     r13
  0002069c: push     r14
  0002069e: push     r15
  000206a0: sub      rsp, 0x20
  000206a4: mov      rax, qword ptr [rcx]
  000206a7: mov      r8, qword ptr [rcx + 0x10]
  000206ab: mov      rdx, qword ptr [rcx + 8]
  000206af: mov      rbx, rcx
  000206b2: call     qword ptr [rax + 0x10]
  000206b5: mov      edx, dword ptr [rbx + 0x10]
  000206b8: lea      edx, [rdx*8 - 0x58]
  000206bf: mov      r12, rax
  000206c2: mov      qword ptr [rsp + 0x68], rax
  000206c7: mov      r8d, 0x10000
  000206cd: mov      eax, 0x38e38e39
  000206d2: lea      r9, [rsp + 0x60]
  000206d7: mov      rcx, rbx
  000206da: mul      edx
  000206dc: shr      edx, 1
  000206de: add      edx, 0x101
  000206e4: cmp      edx, r8d
  000206e7: cmovb    r8d, edx
  000206eb: xor      edx, edx
  000206ed: call     0x20a10
  000206f2: mov      dword ptr [rbx + 0x78], 0xb
  000206f9: mov      r13, rax
  000206fc: mov      qword ptr [rsp + 0x70], rax
  00020701: mov      r11d, dword ptr [rbx + 0x10]
  00020705: movsxd   r8, dword ptr [rbx + 0x78]
  00020709: mov      r10d, dword ptr [rbx + 0x70]
  0002070d: mov      edx, dword ptr [rbx + 0x74]
  00020710: mov      rcx, qword ptr [rbx + 8]
  00020714: cmp      r8d, r11d
  00020717: jb       0x20722
  00020719: test     r10d, r10d
  0002071c: je       0x209e6
  00020722: mov      edi, dword ptr [rbx + 0x50]
  00020725: cmp      edx, edi
  00020727: jae      0x2074d
  00020729: lea      r9, [r8 + rcx]
  0002072d: nop      dword ptr [rax]
  00020730: cmp      r8d, r11d
  00020733: jae      0x2074d
  00020735: movzx    eax, byte ptr [r9]
  00020739: mov      ecx, edx
  0002073b: add      edx, 8
  0002073e: shl      eax, cl
  00020740: inc      r8d
  00020743: inc      r9
  00020746: or       r10d, eax
  00020749: cmp      edx, edi
  0002074b: jb       0x20730
  0002074d: mov      ecx, edi
  0002074f: sub      edx, edi
  00020751: mov      eax, r10d
  00020754: shr      eax, cl
  00020756: mov      dword ptr [rbx + 0x74], edx
  00020759: mov      dword ptr [rbx + 0x78], r8d
  0002075d: mov      dword ptr [rbx + 0x70], eax
  00020760: mov      eax, 0xffff
  00020765: shl      eax, cl
  00020767: not      eax
  00020769: and      eax, r10d
  0002076c: movzx    r15d, ax
  00020770: test     r15d, r15d
  00020773: je       0x209e6
  00020779: cmp      r15d, 0x101
  00020780: jae      0x209e6
  00020786: mov      r14d, dword ptr [rsp + 0x60]
  0002078b: lea      edx, [r15 - 1]
  0002078f: mov      ecx, dword ptr [rbx + 0x7c]
  00020792: mov      rax, qword ptr [rbx + 0x18]
  00020796: mov      byte ptr [rcx + rax], dl
  00020799: inc      dword ptr [rbx + 0x7c]
  0002079c: nop      dword ptr [rax]
  000207a0: mov      esi, dword ptr [rbx + 0x7c]
  000207a3: cmp      r12, rsi
  000207a6: jbe      0x209d4
  000207ac: mov      r11d, dword ptr [rbx + 0x10]
  000207b0: movsxd   rdx, dword ptr [rbx + 0x78]
  000207b4: mov      r10d, dword ptr [rbx + 0x70]
  000207b8: mov      r8d, dword ptr [rbx + 0x74]
  000207bc: mov      rcx, qword ptr [rbx + 8]
  000207c0: cmp      edx, r11d
  000207c3: jb       0x207ce
  000207c5: test     r10d, r10d
  000207c8: je       0x209d4
  000207ce: mov      edi, dword ptr [rbx + 0x50]
  000207d1: cmp      r8d, edi
  000207d4: jae      0x207ff
  000207d6: lea      r9, [rdx + rcx]
  000207da: nop      word ptr [rax + rax]
  000207e0: cmp      edx, r11d
  000207e3: jae      0x207ff
  000207e5: movzx    eax, byte ptr [r9]
  000207e9: mov      ecx, r8d
  000207ec: add      r8d, 8
  000207f0: shl      eax, cl
  000207f2: inc      edx
  000207f4: inc      r9
  000207f7: or       r10d, eax
  000207fa: cmp      r8d, edi
  000207fd: jb       0x207e0
  000207ff: mov      ecx, edi
  00020801: sub      r8d, edi
  00020804: mov      eax, r10d
  00020807: shr      eax, cl
  00020809: mov      dword ptr [rbx + 0x74], r8d
  0002080d: mov      dword ptr [rbx + 0x78], edx
  00020810: mov      dword ptr [rbx + 0x70], eax
  00020813: mov      eax, 0xffff
  00020818: shl      eax, cl
  0002081a: not      eax
  0002081c: and      eax, r10d
  0002081f: movzx    ebp, ax
  00020822: test     ebp, ebp
  00020824: je       0x209bd
  0002082a: cmp      ebp, 0x101
  00020830: je       0x209d4
  00020836: cmp      ebp, r14d
  00020839: mov      eax, r15d
  0002083c: mov      ecx, dword ptr [r13 + rax*4]
  00020841: setb     r12b
  00020845: test     r12b, r12b
  00020848: je       0x20851
  0002084a: mov      edx, dword ptr [r13 + rbp*4]
  0002084f: jmp      0x20853
  00020851: mov      edx, ecx
  00020853: mov      rax, qword ptr [rbx + 0x18]
  00020857: mov      r8d, dword ptr [rbx + 0x20]
  0002085b: lea      r9, [rsi + rax]
  0002085f: mov      eax, edx
  00020861: sub      r8d, esi
  00020864: shr      eax, 8
  00020867: movzx    r11d, al
  0002086b: test     al, al
  0002086d: je       0x208bf
  0002086f: cmp      r8d, r11d
  00020872: jae      0x2087d
  00020874: movzx    edx, byte ptr [r9]
  00020878: jmp      0x20936
  0002087d: lea      r10d, [r11 - 1]
  00020881: mov      eax, edx
  00020883: mov      byte ptr [r10 + r9], dl
  00020887: movsxd   r8, r10d
  0002088a: test     r10d, r10d
  0002088d: je       0x208b9
  0002088f: add      r8, r9
  00020892: mov      r9d, 0xffffffff
  00020898: nop      dword ptr [rax + rax]
  000208a0: shr      eax, 0x10
  000208a3: dec      r8
  000208a6: add      r10d, r9d
  000208a9: movzx    edx, ax
  000208ac: mov      eax, dword ptr [r13 + rdx*4]
  000208b1: movzx    edx, al
  000208b4: mov      byte ptr [r8], al
  000208b7: jne      0x208a0
  000208b9: add      dword ptr [rbx + 0x7c], r11d
  000208bd: jmp      0x20936
  000208bf: xor      r11d, r11d
  000208c2: mov      eax, edx
  000208c4: shr      eax, 0x10
  000208c7: mov      esi, r11d
  000208ca: mov      r10d, r11d
  000208cd: cmp      r11w, ax
  000208d1: jae      0x208f4
  000208d3: cmp      r8d, esi
  000208d6: jbe      0x2094e
  000208d8: movzx    eax, ax
  000208db: mov      byte ptr [r10 + r9], dl
  000208df: inc      esi
  000208e1: mov      edx, dword ptr [r13 + rax*4]
  000208e6: inc      r10
  000208e9: mov      eax, edx
  000208eb: shr      eax, 0x10
  000208ee: cmp      r11w, ax
  000208f2: jb       0x208d3
  000208f4: inc      esi
  000208f6: add      r10, r9
  000208f9: mov      edi, r11d
  000208fc: lea      r11d, [rsi - 1]
  00020900: mov      byte ptr [r10], dl
  00020903: test     r11d, r11d
  00020906: je       0x20933
  00020908: mov      r13d, 0xffffffff
  0002090e: nop      
  00020910: movzx    eax, byte ptr [r10]
  00020914: movzx    r8d, byte ptr [r9]
  00020918: inc      edi
  0002091a: mov      byte ptr [r9], al
  0002091d: add      r11d, r13d
  00020920: mov      byte ptr [r10], r8b
  00020923: dec      r10
  00020926: inc      r9
  00020929: cmp      edi, r11d
  0002092c: jb       0x20910
  0002092e: mov      r13, qword ptr [rsp + 0x70]
  00020933: add      dword ptr [rbx + 0x7c], esi
  00020936: xor      r11d, r11d
  00020939: shr      ecx, 8
  0002093c: movzx    eax, cl
  0002093f: test     cl, cl
  00020941: je       0x20954
  00020943: cmp      eax, 0xff
  00020948: je       0x20954
  0002094a: inc      eax
  0002094c: jmp      0x20957
  0002094e: movzx    edx, byte ptr [r9]
  00020952: jmp      0x20939
  00020954: mov      eax, r11d
  00020957: cmp      r14d, 0x10000
  0002095e: jae      0x209a2
  00020960: movzx    eax, al
  00020963: shl      ax, 8
  00020967: movzx    ecx, ax
  0002096a: movzx    eax, r15w
  0002096e: shl      eax, 0x10
  00020971: or       ecx, eax
  00020973: movzx    eax, dl
  00020976: or       ecx, eax
  00020978: mov      eax, r14d
  0002097b: inc      r14d
  0002097e: mov      dword ptr [r13 + rax*4], ecx
  00020983: mov      ecx, dword ptr [rbx + 0x50]
  00020986: mov      dword ptr [rsp + 0x60], r14d
  0002098b: cmp      ecx, 0x10
  0002098e: jae      0x209a2
  00020990: mov      eax, 1
  00020995: shl      eax, cl
  00020997: cmp      r14d, eax
  0002099a: jb       0x209a2
  0002099c: lea      eax, [rcx + 1]
  0002099f: mov      dword ptr [rbx + 0x50], eax
  000209a2: test     r12b, r12b
  000209a5: mov      r12, qword ptr [rsp + 0x68]
  000209aa: jne      0x209b5
  000209ac: lea      r15d, [r14 - 1]
  000209b0: jmp      0x2078f
  000209b5: mov      r15d, ebp
  000209b8: jmp      0x207a0
  000209bd: lea      r9, [rsp + 0x60]
  000209c2: mov      r8, r13
  000209c5: xor      edx, edx
  000209c7: mov      rcx, rbx
  000209ca: call     0x20a80
  000209cf: jmp      0x20701
  000209d4: mov      r8, r13
  000209d7: xor      edx, edx
  000209d9: mov      rcx, rbx
  000209dc: call     0x20ab0
  000209e1: mov      rax, r12
  000209e4: jmp      0x209f8
  000209e6: mov      r8, r13
  000209e9: xor      edx, edx
  000209eb: mov      rcx, rbx
  000209ee: call     0x20ab0
  000209f3: mov      eax, 0xffffffff
  000209f8: mov      rbx, qword ptr [rsp + 0x78]
  000209fd: add      rsp, 0x20
  00020a01: pop      r15
  00020a03: pop      r14
  00020a05: pop      r13
  00020a07: pop      r12
  00020a09: pop      rdi
  00020a0a: pop      rsi
  00020a0b: pop      rbp
  00020a0c: ret      
  00020a0d: int3     
  00020a0e: int3     
  00020a0f: int3     
  00020a10: mov      qword ptr [rsp + 8], rbx
  00020a15: mov      qword ptr [rsp + 0x10], rbp
  00020a1a: mov      qword ptr [rsp + 0x18], rsi
  00020a1f: push     rdi
  00020a20: sub      rsp, 0x20
  00020a24: mov      rbp, rcx
  00020a27: mov      ecx, r8d
  00020a2a: mov      rbx, r9
  00020a2d: shl      rcx, 2
  00020a31: mov      rdi, rdx
  00020a34: call     0x36e78
  00020a39: mov      r9, rbx
  00020a3c: mov      rdx, rdi
  00020a3f: mov      r8, rax
  00020a42: mov      rcx, rbp
  00020a45: mov      rsi, rax
  00020a48: call     0x20a80
  00020a4d: mov      rbx, qword ptr [rsp + 0x30]
  00020a52: xor      r11d, r11d
  00020a55: mov      qword ptr [rbp + 0x60], r11
  00020a59: mov      qword ptr [rbp + 0x58], r11
  00020a5d: mov      qword ptr [rbp + 0x78], r11
  00020a61: mov      qword ptr [rbp + 0x70], r11
  00020a65: mov      rbp, qword ptr [rsp + 0x38]
  00020a6a: mov      rax, rsi
  00020a6d: mov      rsi, qword ptr [rsp + 0x40]
  00020a72: add      rsp, 0x20
  00020a76: pop      rdi
  00020a77: ret      
  00020a78: int3     
  00020a79: int3     
  00020a7a: int3     
  00020a7b: int3     
  00020a7c: int3     
  00020a7d: int3     
  00020a7e: int3     
  00020a7f: int3     
  00020a80: push     rbx
  00020a82: sub      rsp, 0x20
  00020a86: mov      rbx, rcx
  00020a89: call     0x20c50
  00020a8e: mov      dword ptr [rbx + 0x50], 9
  00020a95: mov      qword ptr [rbx + 0x68], 0
  00020a9d: add      rsp, 0x20
  00020aa1: pop      rbx
  00020aa2: ret      
  00020aa3: int3     
  00020aa4: int3     
  00020aa5: int3     
  00020aa6: int3     
  00020aa7: int3     
  00020aa8: int3     
  00020aa9: int3     
  00020aaa: int3     
  00020aab: int3     
  00020aac: int3     
  00020aad: int3     
  00020aae: int3     
  00020aaf: int3     
  00020ab0: push     rbx
  00020ab2: sub      rsp, 0x20
  00020ab6: mov      rcx, rdx
  00020ab9: mov      rbx, r8
  00020abc: call     0x3564e
  00020ac1: mov      rcx, rbx
  00020ac4: add      rsp, 0x20
  00020ac8: pop      rbx
  00020ac9: jmp      0x3564e
  00020ace: int3     
  00020acf: int3     
  00020ad0: mov      qword ptr [rsp + 8], rbx
  00020ad5: mov      ecx, r9d
  00020ad8: movzx    eax, r9b
  00020adc: xor      ebx, ebx
  00020ade: shr      ecx, 0x10
  00020ae1: shl      eax, 8
  00020ae4: mov      r11, rdx
  00020ae7: add      ecx, eax
  00020ae9: mov      r10d, ebx
  00020aec: lea      ecx, [rcx + rcx + 1]
  00020af0: and      ecx, 0x1ffff
  00020af6: mov      eax, ecx
  00020af8: movzx    edx, word ptr [rdx + rcx*2]
  00020afc: cmp      bx, dx
  00020aff: je       0x20b26
  00020b01: movzx    eax, dx
  00020b04: cmp      r9d, dword ptr [r8 + rax*4]
  00020b08: je       0x20b2f
  00020b0a: lea      eax, [rcx + r10 + 0x3fb]
  00020b12: inc      r10d
  00020b15: movzx    ecx, ax
  00020b18: add      ecx, ecx
  00020b1a: mov      eax, ecx
  00020b1c: movzx    edx, word ptr [r11 + rcx*2]
  00020b21: cmp      bx, dx
  00020b24: jne      0x20b01
  00020b26: movzx    eax, bx
  00020b29: mov      rbx, qword ptr [rsp + 8]
  00020b2e: ret      
  00020b2f: mov      rbx, qword ptr [rsp + 8]
  00020b34: movzx    eax, dx
  00020b37: ret      
  00020b38: int3     
  00020b39: int3     
  00020b3a: int3     
  00020b3b: int3     
  00020b3c: int3     
  00020b3d: int3     
  00020b3e: int3     
  00020b3f: int3     
  00020b40: mov      qword ptr [rsp + 8], rbx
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
  00020c4d: int3     
  00020c4e: int3     
  00020c4f: int3     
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
  00020cb5: int3     
  00020cb6: int3     
  00020cb7: int3     
  00020cb8: int3     
  00020cb9: int3     
  00020cba: int3     
  00020cbb: int3     
  00020cbc: int3     
  00020cbd: int3     
  00020cbe: int3     
  00020cbf: int3     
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
  00020d3a: int3     
  00020d3b: int3     
  00020d3c: int3     
  00020d3d: int3     
  00020d3e: int3     
  00020d3f: int3     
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
  00020de3: int3     
  00020de4: int3     
  00020de5: int3     
  00020de6: int3     
  00020de7: int3     
  00020de8: int3     
  00020de9: int3     
  00020dea: int3     
  00020deb: int3     
  00020dec: int3     
  00020ded: int3     
  00020dee: int3     
  00020def: int3     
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
  00020e57: int3     
  00020e58: int3     
  00020e59: int3     
  00020e5a: int3     
  00020e5b: int3     
  00020e5c: int3     
  00020e5d: int3     
  00020e5e: int3     
  00020e5f: int3     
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
  00020e81: int3     
  00020e82: int3     
  00020e83: int3     
  00020e84: lea      rax, [rdx + 7]
