"""Read-only GDS probe: connect with user/password and query file states.

usage: GDS_PASSWORD=... python tools/gds_probe3.py <mode>
  mode = mdp     -> bConnecteFromExterneMdp(chaine, user, password, 0)
  mode = chaine  -> bConnecteFromFormatChaine(chaine, 0)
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
# wdgds64 binds the WLanguage VM with GetModuleHandleW(L"wd260vm.dll"); in 64-bit the file is
# wd260vm64.dll, so preload a private copy under the expected name (install folder untouched).
import shutil  # noqa: E402
import tempfile  # noqa: E402
host = os.path.join(tempfile.gettempdir(), 'wdsrc-gds-host')
os.makedirs(host, exist_ok=True)
vm_alias = os.path.join(host, 'wd260vm.dll')
src_vm = os.path.join(FW, 'wd260vm64.dll')
if not os.path.exists(vm_alias) or os.path.getsize(vm_alias) != os.path.getsize(src_vm):
    shutil.copyfile(src_vm, vm_alias)
vm = ctypes.WinDLL(vm_alias)
print('VM carregada como wd260vm.dll', flush=True)
dll = ctypes.WinDLL(os.path.join(PROG, 'wdgds64.dll'))

CHAINE = os.environ.get('GDS_CHAINE', 'CS:\\\\WebDev-2008\\SCMDesenv')
USER = os.environ.get('GDS_USER', 'DOUGLAS')
PWD = os.environ.get('GDS_PASSWORD', '')
PROJ = r'C:\My Sites\PontoALL'


def last_error():
    buf = ctypes.create_unicode_buffer(4096)
    dll.GetLastErrorGDS(buf, 4096)
    return buf.value


dll.bEstConnecte.restype = ctypes.c_int
mode = sys.argv[1] if len(sys.argv) > 1 else 'mdp'
print('chaine =', CHAINE, '| user =', USER, '| senha informada:', bool(PWD), flush=True)
if mode == 'mdp':
    f = dll.bConnecteFromExterneMdp
    f.restype = ctypes.c_int
    f.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_int]
    r = f(CHAINE, USER, PWD, 0)
else:
    f = dll.bConnecteFromFormatChaine
    f.restype = ctypes.c_int
    f.argtypes = [ctypes.c_wchar_p, ctypes.c_int]
    r = f(CHAINE, 0)
print('conectar ->', r, flush=True)
print('erro:', repr(last_error()), flush=True)
pbuf = ctypes.create_unicode_buffer(4096)
dll.bGetParamConnextionCourant.restype = ctypes.c_int
rp = dll.bGetParamConnextionCourant(pbuf, 4096)
# never print a password: mask anything after a "mot de passe"/password-like field
print('parametros de conexão ->', rp, repr(pbuf.value[:300].replace(PWD, '***') if PWD else pbuf.value[:300]), flush=True)
if os.environ.get('SKIP_ESTCONNECTE') != '1':
    print('chamando bEstConnecte...', flush=True)
    print('bEstConnecte ->', dll.bEstConnecte(), flush=True)

dll.nGetEtat1Fichier.restype = ctypes.c_int
dll.nGetEtat1Fichier.argtypes = [ctypes.c_wchar_p]
REMOTE = 'SCM:\\WebDev projects\\PontoALL'


def states(label, base):
    for name in ('Controlador_Usuario.wdc', 'Controlador_Ponto.wdc'):
        st = dll.nGetEtat1Fichier(base + '\\' + name)
        print(f'[{label}] {name}: estado {st} ({st & 0xffffffff:#x}) | erro: {last_error()!r}', flush=True)


states('remoto', REMOTE)
states('local', PROJ)
dll.bSetRepertoireTravail.restype = ctypes.c_int
dll.bSetRepertoireTravail.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
r = dll.bSetRepertoireTravail(PROJ, REMOTE)
print('bSetRepertoireTravail(local, remoto) ->', r, '| erro:', repr(last_error()), flush=True)
states('local apos SetRepertoireTravail', PROJ)
states('remoto apos SetRepertoireTravail', REMOTE)
print('fim', flush=True)
ctypes.windll.kernel32.TerminateProcess(ctypes.windll.kernel32.GetCurrentProcess(), 0)  # skip DLL teardown
