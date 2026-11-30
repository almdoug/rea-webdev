"""Read the real vtable of the non-editor GDS engine object at runtime (no server access).

Prints RVAs of selected virtual methods so they can be disassembled statically.
"""
import ctypes
import os
import shutil
import tempfile

PROG = r'C:\PC SOFT\WEBDEV 26\Programs'
FW = os.path.join(PROG, 'Framework', 'Win64x86')
for d in (PROG, FW):
    os.add_dll_directory(d)
os.environ['PATH'] = PROG + ';' + FW + ';' + os.environ['PATH']
os.chdir(PROG)
host = os.path.join(tempfile.gettempdir(), 'wdsrc-gds-host')
os.makedirs(host, exist_ok=True)
alias = os.path.join(host, 'wd260vm.dll')
if not os.path.exists(alias):
    shutil.copyfile(os.path.join(FW, 'wd260vm64.dll'), alias)
ctypes.WinDLL(alias)
dll = ctypes.WinDLL(os.path.join(PROG, 'wdgds64.dll'))
base = dll._handle
GLOBAL_RVA = 0x681a0  # set by the DLL attach routine in non-editor mode
obj = ctypes.c_uint64.from_address(base + GLOBAL_RVA).value
print(f'base {base:#x} objeto {obj:#x}')
vt = ctypes.c_uint64.from_address(obj).value
print(f'vtable rva {vt - base:#x}')
for off in (0x48, 0x58, 0x60, 0x300, 0x308, 0x570, 0x5c8, 0x5d0, 0x890):
    fn = ctypes.c_uint64.from_address(vt + off).value
    print(f'  +{off:#x} -> rva {fn - base:#x}')
ctypes.windll.kernel32.TerminateProcess(ctypes.windll.kernel32.GetCurrentProcess(), 0)
