#!/usr/bin/env python3
"""Extract review diffs for the Linux 7.4 executable window experiment."""
import argparse
import difflib
import hashlib
import subprocess
from pathlib import Path

BASE = '87b69755cfd30f028f8f8822a7f1ea88036f7d88'
SOURCE = 'b8e678a10c6042dfe9d3024a67e09c6297deb815'

# Whole files, or (lines to keep before edit in BASE, lines to remove,
# first line in SOURCE, number to copy). Coordinates always refer to the
# pinned blobs, even when several edits in a file change its length.
SERIES = {
    '01-mm': {
        'include/linux/execmem.h': None,
        'mm/Kconfig': [(1433, 0, 1456, 13)],
        'mm/Makefile': [(148, 0, 149, 1)],
        'mm/execmem.c': None,
        'mm/execmem_confine.c': None,
        'mm/cma.c': None,
        'mm/memblock.c': None,
    },
    '02-bindings': {
        'Documentation/devicetree/bindings/chosen/aurora,ctxr-exec-window.yaml': None,
    },
    '03-arm64': {
        'arch/arm64/Kconfig': [(2530, 0, 2604, 24)],
        'arch/arm64/mm/Makefile': [(8, 0, 9, 1)],
        'arch/arm64/include/asm/ctxr_execmem.h': None,
        'arch/arm64/mm/ctxr_execmem.c': None,
        'arch/arm64/mm/init.c': [
            (40, 0, 42, 1), (46, 0, 49, 1), (109, 0, 113, 5),
            (301, 0, 373, 2), (307, 0, 381, 8), (336, 1, 418, 28),
            (518, 0, 628, 1), (521, 0, 632, 10), (547, 0, 668, 9),
            (553, 0, 683, 1), (559, 0, 690, 2),
        ],
        'arch/arm64/kernel/head.S': [
            (119, 0, 120, 3), (308, 0, 312, 61),
            (337, 0, 402, 3), (355, 0, 460, 3),
        ],
        'arch/arm64/kernel/sleep.S': None,
        'arch/arm64/kernel/efi.c': None,
        'arch/arm64/kernel/vdso.c': None,
        'arch/arm64/mm/fault.c': [
            (12, 0, 13, 1), (21, 0, 23, 1), (34, 0, 37, 1),
            (442, 1, 446, 3), (610, 0, 616, 50), (688, 0, 744, 5),
        ],
        'arch/arm64/kernel/smp.c': [
            (45, 0, 47, 1), (46, 0, 49, 1),
            (800, 0, 814, 4), (919, 0, 937, 3),
        ],
        'arch/arm64/include/asm/kexec.h': None,
        'arch/arm64/kernel/machine_kexec.c': [
            (9, 0, 10, 2), (13, 0, 16, 1), (57, 0, 61, 11),
            (171, 0, 187, 94), (181, 0, 291, 5),
        ],
        'arch/arm64/kernel/hibernate.c': [
            (15, 0, 16, 1), (201, 0, 343, 11), (209, 1, 1, 0),
            (212, 0, 364, 1), (214, 2, 367, 12),
        ],
    },
    '04-bpf': {
        'arch/arm64/net/bpf_jit_comp.c': [(23, 0, 24, 1), (2585, 1, 2595, 9)],
    },
    '05-docs': {
        'Documentation/admin-guide/kernel-parameters.txt': [(1144, 0, 1201, 18)],
        'Documentation/arch/arm64/ctxr-execmem.rst': None,
        'Documentation/arch/arm64/index.rst': [(17, 0, 21, 1)],
    },
}


def project(old, source, edits):
    if edits is None:
        return source
    result = old.copy()
    for start, count, first, length in reversed(edits):
        result[start:start + count] = source[first - 1:first - 1 + length]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('linux', type=Path)
    parser.add_argument('output', type=Path, help='new directory for review patches')
    args = parser.parse_args()

    def git(*argv):
        return subprocess.check_output(['git', '--no-replace-objects', '--no-lazy-fetch', *argv],
                                       cwd=args.linux).decode()

    if git('rev-parse', '--show-prefix').strip():
        parser.error('pass the root directory of the Linux checkout')
    paths = [path for files in SERIES.values() for path in files]
    existing = set(git('ls-tree', '-r', '--name-only', BASE, '--', *paths).splitlines())
    patches = {}
    for topic, files in SERIES.items():
        patch = []
        for path, edits in files.items():
            old = git('cat-file', 'blob', f'{BASE}:{path}').splitlines(True) if path in existing else []
            source = git('cat-file', 'blob', f'{SOURCE}:{path}').splitlines(True)
            new = project(old, source, edits)
            if path == 'arch/arm64/mm/init.c':
                # The 7.4 zero page spans exactly one native page.
                new = [line.replace('ARCH_ZERO_PAGE_SIZE', 'PAGE_SIZE') for line in new
                       if line.strip() != 'unsigned long off;']
                new = ''.join(new).replace(
                    '\t\tfor (off = 0; off < PAGE_SIZE; off += PAGE_SIZE)\n'
                    '\t\t\tmte_clear_page_tags(zero + off);',
                    '\t\tmte_clear_page_tags(zero);').splitlines(True)
            if path == 'arch/arm64/mm/fault.c':
                # Upstream 7.4 has no subpage field in follow_pfnmap_args.
                new = ''.join(new).replace(
                    '.address = addr,\n\t\t\t\t\t\t     .allow_subpage = true };',
                    '.address = addr };').splitlines(True)
            patch.append(f'diff --git a/{path} b/{path}\n')
            if path not in existing:
                patch.append('new file mode 100644\n')
            patch.extend(difflib.unified_diff(old, new,
                         'a/' + path if old else '/dev/null', 'b/' + path))
        patches[topic] = ''.join(patch).encode()
    manifest = ''.join(f'{hashlib.sha256(data).hexdigest()}  {topic}.patch\n'
                       for topic, data in patches.items())
    if manifest != Path(__file__).with_name('SHA256SUMS').read_text():
        raise SystemExit('generated patches differ from the reviewed series')
    args.output.mkdir()
    for topic, data in patches.items():
        (args.output / (topic + '.patch')).write_bytes(data)


if __name__ == '__main__':
    main()
