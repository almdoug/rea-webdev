import ctypes
import os

PROG = r'C:\PC SOFT\WEBDEV 26\Programs'
FW = os.path.join(PROG, 'Framework', 'Win64x86')
for d in (PROG, FW):
    os.add_dll_directory(d)
os.environ['PATH'] = PROG + ';' + FW + ';' + os.environ['PATH']
os.chdir(PROG)
dll = ctypes.WinDLL(os.path.join(PROG, 'wdgds64.dll'))
dll.GetChaineConnexionRep.restype = ctypes.c_int
for arg in [r'C:\My Sites\PontoALL\PontoALL.wdp', 'C:\\My Sites\\PontoALL\\',
            r'C:\My Sites\PontoALL\Controlador_Usuario.wdc']:
    a = ctypes.create_unicode_buffer(2048)
    b = ctypes.create_unicode_buffer(2048)
    r = dll.GetChaineConnexionRep(ctypes.c_wchar_p(arg), a, 2048, b)
    print(repr(arg), '->', r & 0xffffffff, repr(a.value), repr(b.value), flush=True)
