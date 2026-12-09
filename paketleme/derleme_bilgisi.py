"""Write a path-free source fingerprint and resolved dependency inventory."""
import argparse
import hashlib
from importlib.metadata import distributions
import json
from pathlib import Path
import tomllib


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    records = {}
    for directory in ('pafta', 'gui', 'paketleme', 'lisanslar'):
        for path in sorted((root / directory).rglob('*')):
            if not path.is_file() or any(part in ('__pycache__','bin','obj','publish') for part in path.relative_to(root).parts):
                continue
            records[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    for name in ('pyproject.toml', 'LICENSE'):
        records[name] = hashlib.sha256((root / name).read_bytes()).hexdigest()
    fingerprint = hashlib.sha256(json.dumps(records,sort_keys=True).encode()).hexdigest()
    result = {'version':tomllib.loads((root/'pyproject.toml').read_text())['project']['version'],
              'status':'unreleased-local-review', 'source_sha256':fingerprint,
              'source_files':records, 'dependencies':sorted([
                  {'name':d.metadata.get('Name'), 'version':d.version,
                   'license':d.metadata.get('License-Expression') or d.metadata.get('License') or 'see bundled notices'}
                  for d in distributions()], key=lambda d:(d['name'] or '').lower())}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('source_sha256',fingerprint)


if __name__ == '__main__':main()
