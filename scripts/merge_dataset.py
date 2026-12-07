"""Merge a validated, independently reviewed batch into canonical category data."""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys

from batch_manager import advance, check_manifest, review_is_approved
from pipeline_common import (ROOT, LEVELS, PipelineError, atomic_json, batch_path,
                             category_path, categories, digest_bytes, canonical_bytes,
                             identity, locked, manifest_path, read_json, record_digest,
                             record_id, require)
from validate_dataset import validate


def merge(root, identifier, *, dry_run=False):
    root = Path(root)
    manifest = read_json(manifest_path(root, identifier))
    check_manifest(manifest, root)
    require(manifest['status'] == 'VALIDATED', f'{identifier}: VALIDATED manifest gerekli')
    review = review_is_approved(root, manifest, require_v2=True)
    batch = read_json(batch_path(root, identifier))
    require(len(batch) == manifest['target_records'], 'Batch hedefi tamamlanmadı')
    category = manifest['category']
    path = category_path(root, category)
    with locked(path):
        current = read_json(path) if path.exists() else []
        require(isinstance(current, list), f'{path}: kanonik liste bekleniyor')
        approved = []
        batch_ids = set()
        decisions = {item['record_id']: item for item in review['records']}
        for dev in batch:
            require(isinstance(dev, dict) and dev.get('schema_version') == '1', 'Geliştirme şeması geçersiz')
            runtime = dev.get('runtime')
            require(isinstance(runtime, dict), 'Runtime kayıt eksik')
            rid = record_id(runtime['category'], runtime['word'])
            require(rid not in batch_ids, f'{rid}: batch içi tekrar')
            batch_ids.add(rid)
            require(dev.get('record_id') == rid and dev.get('batch_id') == identifier,
                    'Kayıt/batch kimliği uyuşmuyor')
            require(runtime['category'] == category and runtime['difficulty'] == manifest['difficulty'],
                    'Kayıt batch kapsamı dışında')
            decision = decisions.get(rid)
            require(decision and decision.get('decision') == 'PASS' and decision.get('record_sha256') == record_digest(dev),
                    f'{rid}: bağımsız PASS ve hash eşleşmesi gerekli')
            item = deepcopy(dev)
            item['quality'] = {'decision': 'PASS', 'reviewer': review['reviewer'],
                               'record_sha256': record_digest(dev), 'notes': []}
            approved.append(item)
        by_category = {name: [] for name in categories(root)}
        for name in by_category:
            cat_path = category_path(root, name)
            if cat_path.exists():
                records = read_json(cat_path)
                require(isinstance(records, list), f'{cat_path}: liste bekleniyor')
                by_category[name] = records
        existing = {item['record_id']: item for item in current}
        overlaps = [item for item in approved if item['record_id'] in existing]
        if overlaps:
            # Recovery after category replace but before manifest update.
            require(len(overlaps) == len(approved) and all(existing[item['record_id']] == item for item in approved),
                    'Mevcut kanonik kayıtla çakışma; sessiz değiştirme reddedildi')
            if not dry_run:
                advance(root, identifier, 'MERGED')
            return {'batch_id': identifier, 'records': len(approved), 'recovered': True, 'dry_run': dry_run}
        existing_words = {}
        for name, records in by_category.items():
            for item in records:
                word = item['runtime']['word']
                normalized = identity(word)
                require(normalized not in existing_words, f'Kanonik tekrar: {word}')
                existing_words[normalized] = (name, item['runtime'])
        runtime_path = root / 'data/words.json'
        runtime_data = read_json(runtime_path) if runtime_path.exists() else {name: [] for name in by_category}
        for name, rows in runtime_data.items():
            for item in rows:
                normalized = identity(item['word'])
                if normalized not in existing_words:
                    existing_words[normalized] = (name, item)
        for item in approved:
            word = item['runtime']['word']
            normalized = identity(word)
            if normalized in existing_words:
                old_category, old_runtime = existing_words[normalized]
                require(old_category == category and old_runtime == item['runtime'],
                        f'Kategoriler arasında veya mevcut veride çakışma: {word}')
            existing_words[normalized] = (category, item['runtime'])
        proposed = by_category[category] + approved
        counts = Counter(item['runtime']['difficulty'] for item in proposed)
        require(len(proposed) <= 300 and all(counts[level] <= 100 for level in LEVELS),
                f'{category}: kanonik kota aşıldı')
        union = [runtime for name, runtime in existing_words.values() if name == category]
        union_counts = Counter(item['difficulty'] for item in union)
        require(len(union) <= 300 and all(union_counts[level] <= 100 for level in LEVELS),
                f'{category}: legacy + kanonik kota aşıldı')
        # Validate the candidate runtime records before touching canonical files.
        candidate = {name: [item['runtime'] for item in records] for name, records in by_category.items()}
        candidate[category] = [item['runtime'] for item in proposed]
        hashes = {record_id(item['runtime']['category'], item['runtime']['word']):
                  digest_bytes(canonical_bytes(item['runtime'])) for records in by_category.values() for item in records}
        hashes.update({item['record_id']: record_digest(item) for item in approved})
        report = validate(candidate, root=root, canonical_records=hashes)
        require(report['ok'], 'Merge öncesi yapısal doğrulama: ' + '; '.join(report['errors'][:3]))
        if not dry_run:
            atomic_json(path, proposed)
            advance(root, identifier, 'MERGED')
        return {'batch_id': identifier, 'records': len(approved), 'recovered': False, 'dry_run': dry_run}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch_id')
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    try:
        print(merge(args.root, args.batch_id, dry_run=args.dry_run))
        return 0
    except (PipelineError, OSError, KeyError, TypeError, ValueError) as exc:
        print(f'Merge hatası: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
