"""Plan category/difficulty batches without generating words or hints."""
from __future__ import annotations

import argparse
from collections import Counter
import math
from pathlib import Path
import sys

from batch_manager import create, check_manifest
from pipeline_common import ROOT, LEVELS, PipelineError, batch_id, categories, manifest_path, read_json, require


def plan(root=ROOT, size=10, selected_categories=None, selected_levels=None, dry_run=True):
    require(isinstance(size, int) and size > 0, 'Batch boyutu pozitif olmalı')
    root = Path(root)
    names = categories(root)
    selected_categories = selected_categories or names
    selected_levels = selected_levels or LEVELS
    require(all(x in names for x in selected_categories), 'Bilinmeyen kategori filtresi')
    require(all(x in LEVELS for x in selected_levels), 'Bilinmeyen zorluk filtresi')
    legacy_path = root / 'data/words.json'
    if (root / 'data/curated.txt').exists():
        from build import load_dataset
        legacy = load_dataset(root)
    else:
        legacy = read_json(legacy_path) if legacy_path.exists() else {}
    existing_words = sum(len(legacy.get(c, [])) for c in names)
    statuses = Counter()
    planned = 0
    created = 0
    blocked = 0
    blocked_existing = []
    for category in selected_categories:
        for difficulty in selected_levels:
            legacy_count = sum(record['difficulty'] == difficulty for record in legacy.get(category, []))
            remaining = max(0, 100 - legacy_count)
            for number in range(1, math.ceil(remaining / size) + 1):
                target = min(size, remaining-(number-1)*size)
                identifier = batch_id(category, difficulty, number)
                planned += 1
                path = manifest_path(root, identifier)
                if category == 'Ülkeler':
                    blocked += 1
                    statuses['BLOCKED'] += 1
                    if path.exists():
                        blocked_existing.append(identifier)
                elif path.exists():
                    manifest = read_json(path)
                    check_manifest(manifest, root)
                    require(manifest['target_records'] == target, f'{identifier}: farklı batch boyutu; yeniden planlama reddedildi')
                    statuses[manifest['status']] += 1
                else:
                    statuses['MISSING'] += 1
                    if not dry_run:
                        create(root, category, difficulty, number, target)
                        created += 1
    merged = statuses['MERGED']
    # Existing legacy records are candidates, not independently reviewed production records.
    return {'dry_run': dry_run, 'batch_size': size, 'full_target_batches': 30*3*math.ceil(100/size),
            'selected_batches': planned, 'created': created, 'blocked': blocked,
            'statuses': dict(statuses), 'blocked_existing_manifests': blocked_existing,
            'legacy_candidate_words': existing_words,
            'candidate_word_gap': max(0, 9000-existing_words),
            'production_ready_batch_gap': max(0, 30*3*math.ceil(100/size)-merged)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--batch-size', type=int, default=10)
    parser.add_argument('--category', action='append')
    parser.add_argument('--difficulty', action='append', choices=LEVELS)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    try:
        result = plan(args.root, args.batch_size, args.category, args.difficulty, args.dry_run)
    except (PipelineError, OSError, KeyError, TypeError) as exc:
        print(f'Plan hatası: {exc}', file=sys.stderr)
        return 1
    if args.json:
        import json
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(result)
    return 0


if __name__ == '__main__':
    sys.exit(main())
