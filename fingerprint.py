#!/usr/bin/env python3
"""Fingerprints of what this repository makes, and of portal's copies of
it.

    python3 fingerprint.py            compare with fingerprints.txt
    python3 fingerprint.py --update   rewrite fingerprints.txt

Each fingerprint is the SHA-256 of data: the assembled 8085 programs
(their memory blocks and entry point), the disks portal/mkdisk.py makes,
and the PC-1211 disk and cheat sheet portal has built into its front end
(ext/portal/emulator/sdl/), which must be this repository's. Not the
files the generators write, nor what a compiler builds.

An output that changes on purpose gets an --update, in a commit of its
own saying why; portal's built-in copies are then replaced too.
"""
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, 'fingerprints.txt')
sys.path.insert(0, HERE)
import paths                                # noqa: E402
paths.use(paths.EMU, paths.PORTAL_LAYER)

from asm import assemble                    # noqa: E402
import mkdisk                               # noqa: E402

BUILT_IN = os.path.join(paths.PORTAL, 'emulator', 'sdl')


def image(img):
    """An assembled program as bytes: each block's address, length and
    data, then the entry point (FFFFH if none)."""
    out = bytearray()
    for addr, data in img.blocks:
        out += struct.pack('<HI', addr, len(data)) + data
    out += struct.pack('<H', img.sym.get('ENTRY', 0xFFFF))
    return bytes(out)


def read(path):
    with open(path, 'rb') as f:
        return f.read()


def produced():
    """(name, bytes) for everything fingerprinted, in a fixed order."""
    yield 'asm math/core test', image(assemble(
        os.path.join(paths.MATH, 'test_main.asm')))
    yield 'asm basic/core test', image(assemble(
        os.path.join(paths.BASIC, 'test_main.asm'), [paths.MATH]))
    yield 'asm machine image', image(assemble(
        os.path.join(paths.MACHINE, 'test_main.asm'), [paths.MATH, paths.BASIC]))
    yield 'asm pc1211.asm', image(mkdisk.assemble_pc1211())
    yield 'disk pc1211', mkdisk.pc1211_disk()
    yield 'disk fdtest.asm', mkdisk.disk(assemble(
        os.path.join(paths.PORTAL_LAYER, 'fdtest.asm')))
    yield 'sheet pc1211.txt', read(os.path.join(paths.PORTAL_LAYER, 'pc1211.txt'))
    yield "portal's built-in disk PC-1211", read(
        os.path.join(BUILT_IN, 'disks', 'pc1211.img'))
    yield "portal's built-in sheet PC-1211", read(
        os.path.join(BUILT_IN, 'sheets', 'pc1211.txt'))


def current():
    return [(hashlib.sha256(data).hexdigest(), name)
            for name, data in produced()]


def main(argv):
    now = current()
    if '--update' in argv:
        with open(FILE, 'w') as f:
            f.write(''.join('%s  %s\n' % h for h in now))
        print('fingerprints.txt: %d fingerprints written' % len(now))
        return 0
    with open(FILE) as f:
        kept = [tuple(ln.rstrip('\n').split('  ', 1)) for ln in f if ln.strip()]
    kept_by, now_by = {n: h for h, n in kept}, {n: h for h, n in now}
    bad = 0
    for name in dict.fromkeys([n for _, n in kept] + [n for _, n in now]):
        if kept_by.get(name) != now_by.get(name):
            bad += 1
            print('differs: %s' % name)
    print('%d fingerprints, %d differ' % (len(now), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
