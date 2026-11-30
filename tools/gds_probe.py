"""Load wdgds64.dll outside the IDE (its "non-editor" mode) and call harmless exports.

usage: python tools/gds_probe.py [step]
Runs in its own process: a crash here cannot affect the GDS server or the IDE.
"""
import ctypes
import os
import sys

PROG = r'C:\PC SOFT\WEBDEV 26\Programs'
FW = os.path.join(PROG, 'Framework', 'Win64x86')
for d in (PROG, FW):
    os.add_dll_directory(d)
os.environ['PATH'] = PROG + ';' + FW + ';' + os.environ['PATH']
os.chdir(PROG)

print('carregando wdgds64.dll ...', flush=True)
dll = ctypes.WinDLL(os.path.join(PROG, 'wdgds64.dll'))
print('ok', flush=True)

dll.nGetVersionCmd.restype = ctypes.c_int
print('nGetVersionCmd ->', hex(dll.nGetVersionCmd()), flush=True)


def last_error():
    buf = ctypes.create_unicode_buffer(4096)
    dll.GetLastErrorGDS(buf, 4096)
    return buf.value


dll.bEstConnecte.restype = ctypes.c_int
print('bEstConnecte ->', dll.bEstConnecte(), flush=True)
print('GetLastErrorGDS ->', repr(last_error()), flush=True)

step = sys.argv[1] if len(sys.argv) > 1 else ''
PROJ = r'C:\My Sites\PontoALL'

if step in ('chaine', 'connect', 'etat'):
    a = ctypes.create_unicode_buffer(2048)
    b = ctypes.create_unicode_buffer(2048)
    dll.GetChaineConnexionRep.restype = ctypes.c_int
    r = dll.GetChaineConnexionRep(ctypes.c_wchar_p(PROJ), a, 2048, b)
    print('GetChaineConnexionRep ->', r, repr(a.value), repr(b.value), flush=True)
    chaine = a.value

if step in ('connect', 'etat'):
    user = os.environ.get('GDS_USER', '')
    pwd = os.environ.get('GDS_PASSWORD', '')
    dll.bConnecteFromExterneMdp.restype = ctypes.c_int
    dll.bConnecteFromExterneMdp.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_int]
    first = os.environ.get('GDS_ARG1', 'chaine')
    arg1 = chaine if first == 'chaine' else PROJ
    r = dll.bConnecteFromExterneMdp(arg1, user, pwd, 0)
    print(f'bConnecteFromExterneMdp(arg1={first}) ->', r, 'erro:', repr(last_error()), flush=True)
    print('bEstConnecte ->', dll.bEstConnecte(), flush=True)

if step == 'etat':
    dll.nGetEtat1Fichier.restype = ctypes.c_int
    dll.nGetEtat1Fichier.argtypes = [ctypes.c_wchar_p]
    for f in ('Controlador_Usuario.wdc', 'Controlador_Ponto.wdc', 'PAGE_WEB_Login.wwh'):
        print(f, '-> estado', dll.nGetEtat1Fichier(os.path.join(PROJ, f)), repr(last_error()), flush=True)
