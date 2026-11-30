"""Look for duplicated code in an export folder.

usage: python tools/find_dups.py <export_dir>
Reports, per .wl file:
  * regions whose header appears more than once (same control+event twice)
  * regions with identical bodies under different headers (inside the same file)
  * runs of >= 3 lines repeated back-to-back inside a region
  * differences between the .wl and its pristine copy (local/AI edits)
"""
import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from wdsrc import export  # noqa: E402


def regions(text):
    _, blocks = export.split_regions(text)
    return blocks


def repeated_runs(body, min_len=3):
    hits = []
    n = len(body)
    for size in range(min_len, n // 2 + 1):
        i = 0
        while i + 2 * size <= n:
            a = body[i:i + size]
            if any(l.strip() for l in a) and a == body[i + size:i + 2 * size]:
                hits.append((i, size))
                i += 2 * size
            else:
                i += 1
    return hits


def main(root):
    stats = collections.Counter()
    for dirpath, dirs, files in os.walk(root):
        if '.wdsrc' in dirpath:
            continue
        for f in files:
            if not f.endswith('.wl'):
                continue
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, root)
            text = export._read(p)
            blocks = regions(text)
            headers = collections.Counter(k[0] for k, _ in blocks)
            for h, n in headers.items():
                if n > 1:
                    bodies = [tuple(b[1:-1]) for k, b in blocks if k[0] == h]
                    same = len(set(bodies)) == 1
                    stats['dup_header_same_body' if same else 'dup_header_diff_body'] += 1
                    print(f'[HEADER x{n}{" idêntico" if same else ""}] {rel}: {h[:110]}')
            by_body = collections.defaultdict(list)
            for k, b in blocks:
                body = tuple(b[1:-1])
                if sum(1 for l in body if l.strip()) >= 3:
                    by_body[body].append(k[0])
            for body, hs in by_body.items():
                if len(set(hs)) > 1:
                    stats['same_body_diff_header'] += 1
                    print(f'[CORPO IGUAL] {rel}: ' + ' | '.join(h[10:80] for h in sorted(set(hs))))
            for k, b in blocks:
                for i, size in repeated_runs(b[1:-1]):
                    stats['repeated_run'] += 1
                    print(f'[REPETIÇÃO {size} linhas @{i + 1}] {rel}: {k[0][10:90]}')
            pst = export._read(os.path.join(root, export.PRISTINE_DIR, rel))
            if pst is not None and pst != text:
                stats['locally_modified'] += 1
                print(f'[ALTERADO LOCALMENTE] {rel}')
    print('\nRESUMO', dict(stats))


if __name__ == '__main__':
    main(sys.argv[1])
