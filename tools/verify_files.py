#!/usr/bin/env python3
"""Verify an extracted shard against its MANIFEST.json; does not change files."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def verify(root):
    root = Path(root).resolve()
    manifest = json.loads((root / 'MANIFEST.json').read_text(encoding='utf-8'))
    seen = set()
    total = 0
    for item in manifest['files']:
        name = item['path']
        path = root / name
        if name in seen or Path(name).is_absolute() or '..' in Path(name).parts:
            raise ValueError('Duplicate or unsafe manifest path: ' + name)
        seen.add(name)
        if path.is_symlink() or root not in path.resolve().parents or not path.is_file():
            raise ValueError('Missing or unsafe source file: ' + name)
        digest = hashlib.sha256()
        size = lines = 0
        last = b''
        with path.open('rb') as source:
            for block in iter(lambda: source.read(8 * 1024 * 1024), b''):
                digest.update(block)
                size += len(block)
                lines += block.count(b'\n')
                last = block[-1:]
        lines += int(bool(last) and last != b'\n')
        if size != item['size'] or lines != item['lines'] or digest.hexdigest() != item['sha256']:
            raise ValueError('Checksum, byte-count or line-count mismatch: ' + name)
        total += size
    return len(seen), total


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', help='Extracted shard directory containing MANIFEST.json')
    args = parser.parse_args()
    try:
        count, size = verify(args.directory)
    except (OSError, ValueError, KeyError) as error:
        print('Verification failed:', error, file=sys.stderr)
        sys.exit(1)
    print(f'Verified {count:,} files, {size:,} original bytes.')
