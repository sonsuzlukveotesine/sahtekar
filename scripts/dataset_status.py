"""Report actual legacy, canonical, quality, and batch progress separately."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from batch_manager import check_manifest
from pipeline_common import ROOT, LEVELS, PipelineError, categories, identity, read_json, record_id
from validate_dataset import canonical_approvals


def status(root=ROOT):
    root = Path(root)
    names = categories(root)
    if (root / 'data/curated.txt').exists():
        from build import load_dataset
        legacy = load_dataset(root)
    else:
        legacy = read_json(root / 'data/words.json') if (root / 'data/words.json').exists() else {name: [] for name in names}
    approvals = canonical_approvals(root)
    all_records = {}
    legacy_count = 0
    for category, rows in legacy.items():
        for record in rows:
            all_records[identity(record['word'])] = record
            legacy_count += 1
    for path in sorted((root / 'data/categories').glob('*.json')):
        for dev in read_json(path):
            all_records[identity(dev['runtime']['word'])] = dev['runtime']
    rows = list(all_records.values())
    by_category = {}
    for name in names:
        found = [r for r in rows if r['category'] == name]
        difficulty = Counter(r['difficulty'] for r in found)
        by_category[name] = {'words': len(found), 'difficulty': {level: difficulty[level] for level in LEVELS},
                             'remaining_words': max(0, 300-len(found))}
    hint_total = sum(len(values) for r in rows for values in r['hints'].values())
    complete = sum(all(len(r['hints'][level]) == 9 for level in LEVELS) for r in rows)
    manifests = sorted((root / 'data/manifests').glob('*.json'))
    states = Counter()
    last = None
    for path in manifests:
        manifest = read_json(path)
        check_manifest(manifest, root)
        states[manifest['status']] += 1
        if last is None or path.stat().st_mtime_ns > last[0]:
            last = (path.stat().st_mtime_ns, manifest['batch_id'], manifest['status'], manifest['checkpoint_sha256'])
    review_decisions = Counter()
    stale_reviews = 0
    for path in sorted((root / 'data/reviews').glob('*.json')):
        review = read_json(path)
        manifest_path = root / 'data/manifests' / path.name
        if not manifest_path.exists():
            raise PipelineError(f'{path}: karşılık gelen manifest yok')
        manifest = read_json(manifest_path)
        if review.get('checkpoint_sha256') != manifest['checkpoint_sha256']:
            stale_reviews += 1
            continue
        if manifest['status'] not in ('UNDER_REVIEW', 'REVISION_REQUIRED'):
            continue
        for item in review.get('records', []):
            review_decisions[item.get('decision')] += 1
    return {'categories': len(names), 'words': len(rows), 'legacy_words': legacy_count,
            'complete_27_hint_words': complete, 'semantic_approved_words': len(approvals),
            'production_ready_words': sum(1 for r in rows if record_id(r['category'], r['word']) in approvals
                                          and all(len(r['hints'][level]) == 9 for level in LEVELS)),
            'hints': hint_total, 'missing_hints': max(0, 243000-hint_total),
            'remaining_words': max(0, 9000-len(rows)), 'batch_states': dict(states),
            'pending_revise': review_decisions['REVISE'], 'pending_reject': review_decisions['REJECT'],
            'stale_review_checkpoints': stale_reviews,
            'blocked_categories': ['Ülkeler'],
            'latest_checkpoint': None if last is None else {'batch_id': last[1], 'status': last[2], 'sha256': last[3]},
            'progress': {'word_ratio': len(rows)/9000, 'hint_ratio': hint_total/243000,
                         'structure_ratio': complete/9000, 'semantic_ratio': len(approvals)/9000},
            'by_category': by_category}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    try:
        result = status(args.root)
    except (PipelineError, OSError, KeyError, TypeError, ValueError) as exc:
        print(f'Status hatası: {exc}', file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"{result['categories']} kategori, {result['words']} kelime ({result['legacy_words']} legacy), "
              f"{result['hints']} ipucu, {result['production_ready_words']} production-ready")
        print(f"Eksik: {result['remaining_words']} kelime, {result['missing_hints']} ipucu")
        print(f"Batch: {result['batch_states']}; bloke: {result['blocked_categories']}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
