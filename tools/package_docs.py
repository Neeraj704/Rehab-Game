#!/usr/bin/env python3
"""Bundle the documentation, standalone diagrams, source images and references."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    output = ROOT / 'deliverables'
    output.mkdir(exist_ok=True)
    paths = [ROOT / 'README.md', ROOT / 'Dropped Image.png', ROOT / 'Smart Hand Rehabilitation Game.pdf']
    for directory in ['docs', 'assets', 'diagrams', 'design', 'sources', 'tools', 'tinkercad', 'procurement', 'game']:
        paths.extend(p for p in (ROOT / directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    paths = sorted(set(paths))
    files = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    manifest = {'design_id': 'STB-R1', 'created_utc': datetime.now(timezone.utc).isoformat(),
                'status': 'Documented reference design; no hardware/runtime validation claimed',
                'entry_point': 'README.md', 'files_sha256': files}
    archive = output / 'stb-r1-build-package.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        for path in paths:
            bundle.write(path, 'STB-R1/' + str(path.relative_to(ROOT)))
        bundle.writestr('STB-R1/package-manifest.json', json.dumps(manifest, indent=2) + '\n')
    # Read back the archive and verify every entry rather than assuming write success.
    with zipfile.ZipFile(archive) as bundle:
        if bundle.testzip() is not None:
            raise RuntimeError('Archive CRC check failed')
        for name, digest in files.items():
            if hashlib.sha256(bundle.read('STB-R1/' + name)).hexdigest() != digest:
                raise RuntimeError('Archive content differs: ' + name)
    print(f'Packaged and hash-verified {len(files)} files: {archive.relative_to(ROOT)} ({archive.stat().st_size/1024/1024:.1f} MiB)')
    print('VERDICT: PASS')


if __name__ == '__main__':
    main()
