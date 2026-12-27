"""Linux container guard. Install before accepting requests or starting threads."""
import ctypes as ct
import errno
import os


def restrict_server():
    # libseccomp resolves syscall numbers for the running architecture.
    lib = ct.CDLL("libseccomp.so.2")
    lib.seccomp_init.argtypes = [ct.c_uint32]
    lib.seccomp_init.restype = ct.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes = [ct.c_char_p]
    lib.seccomp_rule_add.argtypes = [ct.c_void_p, ct.c_uint32, ct.c_int, ct.c_uint]
    lib.seccomp_load.argtypes = [ct.c_void_p]
    lib.seccomp_release.argtypes = [ct.c_void_p]
    lib.seccomp_release.restype = None
    ctx = lib.seccomp_init(0x7fff0000)  # SCMP_ACT_ALLOW
    if not ctx:
        raise RuntimeError("Cannot initialize seccomp")
    try:
        deny = 0x00050000 | errno.EPERM  # SCMP_ACT_ERRNO
        for name in (b"connect", b"execve", b"execveat"):
            nr = lib.seccomp_syscall_resolve_name(name)
            if nr < 0 or lib.seccomp_rule_add(ctx, deny, nr, 0):
                raise RuntimeError(f"Cannot restrict {name}")
        rc = lib.seccomp_load(ctx)
        if rc:
            raise OSError(-rc, os.strerror(-rc))
    finally:
        lib.seccomp_release(ctx)
