"""Compact deterministic word index and pre-hint duplicate screening."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import unicodedata
from pipeline_common import ROOT, PipelineError, categories, identity, read_json, require


def spelling_key(word):
    value = identity(word)
    return ''.join(ch for ch in unicodedata.normalize('NFD', value) if not unicodedata.combining(ch) and ch.isalnum())


def entries(root=ROOT, candidate_paths=()):
    root = Path(root)
    result = []
    if (root / 'data/curated.txt').exists():
        from build import load_dataset
        for category, rows in load_dataset(root).items():
            result.extend({'word': row['word'], 'category': category, 'source': 'legacy'} for row in rows)
    elif (root / 'data/words.json').exists():
        for category, rows in read_json(root / 'data/words.json').items():
            result.extend({'word': row['word'], 'category': category, 'source': 'legacy'} for row in rows)
    for folder, source in (('categories', 'canonical'), ('batches', 'active')):
        for path in sorted((root / 'data' / folder).glob('*.json')):
            if folder == 'batches':
                manifest = root / 'data/manifests' / path.name
                if manifest.exists() and read_json(manifest).get('status') == 'MERGED':
                    continue
            for row in read_json(path):
                runtime = row['runtime']
                result.append({'word': runtime['word'], 'category': runtime['category'], 'source': source,
                               'batch_id': row.get('batch_id')})
    for path in candidate_paths:
        for row in read_json(path):
            runtime = row.get('runtime', row)
            result.append({'word': runtime['word'], 'category': runtime['category'],
                           'source': 'candidate', 'candidate_file': str(path)})
    return sorted(result, key=lambda x: (identity(x['word']), x['source'], x['category'], x.get('batch_id', '')))


def screen(root=ROOT, candidate_paths=()):
    rows = entries(root, candidate_paths)
    known = {}
    spelling = {}
    exact, near = [], []
    for row in rows:
        key = identity(row['word'])
        slim = spelling_key(row['word'])
        if key in known:
            # Canonical and merged copies are the same approved item, not a candidate collision.
            if row['source'] in ('canonical', 'legacy') and known[key]['source'] in ('canonical', 'legacy'):
                continue
            exact.append({'candidate': row, 'existing': known[key]})
        elif slim in spelling:
            near.append({'candidate': row, 'existing': spelling[slim], 'reason': 'spelling_variant'})
        known.setdefault(key, row)
        spelling.setdefault(slim, row)
    return {'entries': rows, 'exact_duplicates': exact, 'near_review': near,
            'candidate_words': sum(x['source'] == 'candidate' for x in rows)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--candidate', type=Path, action='append', default=[])
    args = parser.parse_args(argv)
    try:
        print(json.dumps(screen(args.root, args.candidate), ensure_ascii=False, separators=(',', ':')))
        return 0
    except (PipelineError, OSError, KeyError, TypeError) as exc:
        parser.exit(1, f'Word index: {exc}\n')

if __name__ == '__main__':
    raise SystemExit(main())
