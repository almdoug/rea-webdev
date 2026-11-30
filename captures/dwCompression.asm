function ['0x204d0', '0x2053f']
>>000204d0: push     rbx
  000204d2: push     r12
  000204d4: push     r13
  000204d6: sub      rsp, 0x40
  000204da: xor      r12d, r12d
  000204dd: cmp      qword ptr [rcx + 0x10], 0x14
  000204e2: mov      rbx, rcx
  000204e5: mov      dword ptr [rsp + 0x60], r12d
  000204ea: mov      r13d, r12d
  000204ed: jae      0x204fe
  000204ef: call     0xa9d0
  000204f4: add      rsp, 0x40
  000204f8: pop      r13
  000204fa: pop      r12
  000204fc: pop      rbx
  000204fd: ret      
  000204fe: mov      ecx, 0x40000
  00020503: mov      qword ptr [rsp + 0x70], rbp
  00020508: mov      qword ptr [rsp + 0x38], rsi
  0002050d: call     0x36e78
  00020512: lea      r9, [rsp + 0x68]
  00020517: mov      r8d, 0x10000
  0002051d: mov      rdx, rax
  00020520: mov      rcx, rbx
  00020523: mov      rsi, rax
  00020526: call     0x20a10
  0002052b: mov      dword ptr [rbx + 0x78], 0xb
  00020532: mov      rbp, rax
  00020535: cmp      qword ptr [rbx + 0x10], r12
  00020539: jbe      0x205f3
  0002053f: mov      qword ptr [rsp + 0x30], rdi
  00020544: nop      word ptr [rax + rax]
  00020550: mov      rdx, qword ptr [rbx + 0x10]
  00020554: mov      ecx, dword ptr [rbx + 0x78]
  00020557: add      rdx, 3
  0002055b: cmp      rcx, rdx
  0002055e: jae      0x205e8
  00020564: mov      rax, qword ptr [rbx + 8]
  00020568: mov      r8, rbp
  0002056b: mov      rdx, rsi
  0002056e: movzx    r9d, byte ptr [r12 + rax]
  00020573: lea      rax, [rsp + 0x60]
  00020578: mov      rcx, rbx
  0002057b: inc      r9w
  0002057f: mov      qword ptr [rsp + 0x20], rax
  00020584: call     0x20d40
  00020589: mov      rcx, rbx
  0002058c: movzx    edx, ax
  0002058f: movzx    r11d, ax
  00020593: call     0x20df0
  00020598: mov      r12d, dword ptr [rsp + 0x60]
  0002059d: mov      r8, rbp
  000205a0: mov      rdx, rsi
  000205a3: cmp      r12, qword ptr [rbx + 0x10]
  000205a7: jae      0x205be
  000205a9: mov      rcx, qword ptr [rbx + 8]
  000205ad: movzx    eax, r11w
  000205b1: movzx    r9d, byte ptr [rcx + r12]
  000205b6: shl      eax, 0x10
  000205b9: or       r9d, eax
  000205bc: jmp      0x205ca
  000205be: movzx    r9d, r11w
  000205c2: shl      r9d, 0x10
  000205c6: or       r9d, 0xf
  000205ca: lea      rax, [rsp + 0x68]
  000205cf: mov      rcx, rbx
  000205d2: mov      qword ptr [rsp + 0x20], rax
  000205d7: call     0x20b40
  000205dc: cmp      r12, qword ptr [rbx + 0x10]
  000205e0: jb       0x20550
  000205e6: jmp      0x205ee
  000205e8: mov      r13d, 1
  000205ee: mov      rdi, qword ptr [rsp + 0x30]
  000205f3: mov      rcx, qword ptr [rbx + 0x10]
  000205f7: mov      eax, dword ptr [rbx + 0x78]
  000205fa: add      rcx, 3
  000205fe: cmp      rax, rcx
  00020601: jae      0x20642
  00020603: cmp      r13d, 1
  00020607: je       0x20642
  00020609: mov      edx, 0x101
  0002060e: mov      rcx, rbx
  00020611: call     0x20df0
  00020616: mov      rcx, rbx
  00020619: call     0x20e60
  0002061e: mov      r8d, dword ptr [rbx + 0x78]
  00020622: mov      r9, qword ptr [rbx]
  00020625: add      r8d, -0xb
  00020629: mov      dl, 4
  0002062b: call     qword ptr [r9 + 0x30]
  0002062f: mov      r8, rbp
  00020632: mov      rdx, rsi
  00020635: mov      rcx, rbx
  00020638: call     0x20ab0
  0002063d: mov      eax, dword ptr [rbx + 0x78]
  00020640: jmp      0x20658
  00020642: mov      r8, rbp
  00020645: mov      rdx, rsi
  00020648: mov      rcx, rbx
  0002064b: call     0x20ab0
  00020650: mov      rcx, rbx
  00020653: call     0xa9d0
  00020658: mov      rbp, qword ptr [rsp + 0x70]
  0002065d: mov      rsi, qword ptr [rsp + 0x38]
  00020662: add      rsp, 0x40
  00020666: pop      r13
  00020668: pop      r12
  0002066a: pop      rbx
  0002066b: ret      
  0002066c: int3     
  0002066d: int3     
  0002066e: int3     
  0002066f: int3     
  00020670: mov      rax, qword ptr [rcx + 8]
