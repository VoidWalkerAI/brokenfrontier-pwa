"""Advance the page build and service-worker cache counters independently."""
import argparse
from pathlib import Path
import re


def plan_changes(root):
    patterns = {
        'index.html': r'(?m)^(\s*window\.BF_BUILD\s*=\s*")([0-9]+)(";)',
        'service-worker.js': r'(?m)^(const CACHE_NAME\s*=\s*"brokenfrontier-cache-v)([0-9]+)(";)',
    }
    changes = {}
    versions = {}
    for name, pattern in patterns.items():
        text = (root / name).read_text(encoding='utf-8')
        matches = list(re.finditer(pattern, text))
        if len(matches) != 1:
            raise ValueError(f'{name}: expected exactly one supported version marker; found {len(matches)}')
        match = matches[0]
        current = int(match.group(2))
        versions[name] = current + 1
        text = text[:match.start(2)] + str(current + 1) + text[match.end(2):]
        if name == 'service-worker.js':
            text = text.replace(f'SERVICE WORKER v{current}\n', f'SERVICE WORKER v{current + 1}\n', 1)
        changes[name] = text
    return changes, versions


def bump(root, check=False):
    # Validate both files before writing either file.
    changes, versions = plan_changes(root)
    if not check:
        for name, text in changes.items():
            (root / name).write_text(text, encoding='utf-8')
    return versions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--check', action='store_true', help='Validate and report next counters without writing')
    args = parser.parse_args()
    try:
        versions = bump(args.root, args.check)
    except (OSError, ValueError) as error:
        parser.exit(1, f'Build bump refused: {error}\n')
    print(f"Next page build: {versions['index.html']}; next cache version: {versions['service-worker.js']}")


if __name__ == '__main__':
    main()
