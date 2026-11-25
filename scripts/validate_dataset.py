"""Deterministic partial and strict dataset validation; no semantic claims."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import sys

from pipeline_common import (ROOT, LEVELS, PipelineError, categories, identity,
                             read_json, record_id, digest_bytes, canonical_bytes)


def validate(data, *, root=ROOT, mode='partial', canonical_records=None, legacy_records=None):
    errors, warnings = [], []
    category_names = categories(root)
    canonical_records = canonical_records or {}
    legacy_records = legacy_records or {}
    if not isinstance(data, dict):
        return {'ok': False, 'mode': mode, 'errors': ['Kök nesne kategori sözlüğü olmalı'], 'warnings': [], 'stats': {}}
    if list(data) != category_names:
        errors.append('Kategori adları/sırası REQUIREMENTS.md ile eşleşmiyor')
    seen = {}
    levels = Counter()
    hint_lengths = Counter()
    total_hints = 0
    count = 0
    approved = 0
    for category, rows in data.items():
        if category not in category_names:
            errors.append(f'Bilinmeyen kategori: {category}')
        if not isinstance(rows, list):
            errors.append(f'{category}: kayıt listesi bekleniyor')
            continue
        local = Counter()
        for n, record in enumerate(rows, 1):
            where = f'{category}[{n}]'
            count += 1
            if not isinstance(record, dict) or set(record) != {'word', 'category', 'difficulty', 'hints'}:
                errors.append(f'{where}: runtime şeması hatalı')
                continue
            word, level, hints = record['word'], record['difficulty'], record['hints']
            if not isinstance(word, str) or not word.strip() or word != word.strip():
                errors.append(f'{where}: geçersiz/boş kelime')
                continue
            if record['category'] != category or level not in LEVELS:
                errors.append(f'{where}: kategori/zorluk geçersiz')
                continue
            norm = identity(word)
            if norm in seen:
                errors.append(f'{where}: tekrarlı kelime; ilk yer {seen[norm]}')
            else:
                seen[norm] = where
            levels[level] += 1
            local[level] += 1
            if not isinstance(hints, dict) or set(hints) != set(LEVELS):
                errors.append(f'{where}: ipucu seviyeleri geçersiz')
                continue
            flat = []
            lengths = []
            for hint_level in LEVELS:
                values = hints[hint_level]
                if not isinstance(values, list) or not values:
                    errors.append(f'{where}.{hint_level}: boş/geçersiz ipucu dizisi')
                    lengths.append(0)
                    continue
                lengths.append(len(values))
                for i, hint in enumerate(values):
                    if not isinstance(hint, str) or not hint.strip() or hint != hint.strip():
                        errors.append(f'{where}.{hint_level}[{i}]: boş/geçersiz ipucu')
                    else:
                        normalized = identity(hint)
                        flat.append(normalized)
                        if normalized == norm:
                            errors.append(f'{where}.{hint_level}[{i}]: cevap ipucu olarak kullanılmış')
                        elif len(norm) >= 4 and norm in normalized:
                            warnings.append(f'{where}.{hint_level}[{i}]: olası cevap türevi; semantik inceleme gerekli')
            total_hints += len(flat)
            hint_lengths[tuple(lengths)] += 1
            if len(set(flat)) != len(flat):
                errors.append(f'{where}: tekrarlı ipucu')
            rid = record_id(category, word)
            if mode == 'strict':
                if lengths != [9, 9, 9]:
                    errors.append(f'{where}: 9/9/9 ipucu gerekli')
                expected = digest_bytes(canonical_bytes(record))
                if canonical_records.get(rid) != expected:
                    errors.append(f'{where}: bağımsız kalite onayı veya kayıt hash eşleşmesi yok')
                else:
                    approved += 1
            elif rid in canonical_records:
                if lengths != [9, 9, 9]:
                    errors.append(f'{where}: kanonik kayıt 9/9/9 olmalı')
                if canonical_records[rid] != digest_bytes(canonical_bytes(record)):
                    errors.append(f'{where}: kanonik onay hash uyuşmazlığı')
                else:
                    approved += 1
            elif rid in legacy_records:
                if legacy_records[rid] != digest_bytes(canonical_bytes(record)):
                    errors.append(f'{where}: legacy kaynak hash uyuşmazlığı')
                if any(x not in (2, 3, 9) for x in lengths):
                    errors.append(f'{where}: legacy ipucu seviyesi 2, 3 veya 9 olmalı')
            else:
                errors.append(f'{where}: kayıt ne doğrulanmış kanonik ne de korunmuş legacy kaynakta')
        if mode == 'strict' and (len(rows) != 300 or any(local[x] != 100 for x in LEVELS)):
            errors.append(f'{category}: 300 kelime ve 100/100/100 gerekli')
    if mode == 'strict' and (len(data), count, total_hints) != (30, 9000, 243000):
        errors.append(f'Production hedefi 30/9000/243000; mevcut {len(data)}/{count}/{total_hints}')
    stats = {'categories': len(data), 'words': count, 'hints': total_hints,
             'word_levels': dict(levels), 'hint_level_lengths': {str(k): v for k, v in sorted(hint_lengths.items())},
             'quality_approved_words': approved, 'missing_words': max(0, 9000-count),
             'missing_hints': max(0, 243000-total_hints)}
    return {'ok': not errors, 'mode': mode, 'errors': errors, 'warnings': warnings, 'stats': stats,
            'semantic_quality_verified': False}


def canonical_approvals(root=ROOT):
    from batch_manager import check_manifest, review_is_approved
    from pipeline_common import batch_path, manifest_path
    result = {}
    reviewed_batches = {}
    for path in sorted((Path(root) / 'data/categories').glob('*.json')):
        records = read_json(path)
        if not isinstance(records, list):
            raise PipelineError(f'{path}: kayıt listesi bekleniyor')
        for dev in records:
            check_development_record(dev)
            if not isinstance(dev, dict) or dev.get('quality', {}).get('decision') != 'PASS':
                raise PipelineError(f'{path}: onaylanmamış kanonik kayıt')
            runtime = dev['runtime']
            rid = record_id(runtime['category'], runtime['word'])
            if dev.get('record_id') != rid:
                raise PipelineError(f'{path}: record_id uyuşmazlığı')
            digest = digest_bytes(canonical_bytes(runtime))
            if dev.get('quality', {}).get('record_sha256') != digest:
                raise PipelineError(f'{path}: kalite hash uyuşmazlığı')
            identifier = dev.get('batch_id')
            if identifier not in reviewed_batches:
                manifest = read_json(manifest_path(root, identifier))
                check_manifest(manifest, root)
                if manifest['status'] != 'MERGED':
                    raise PipelineError(f'{path}: MERGED manifest gerekli')
                review_is_approved(root, manifest)
                reviewed_batches[identifier] = {item.get('record_id'): item for item in
                                                read_json(batch_path(root, identifier))}
            batch = reviewed_batches[identifier]
            if rid not in batch or batch[rid].get('runtime') != runtime:
                raise PipelineError(f'{path}: review edilen batch kaydıyla uyuşmuyor')
            if rid in result:
                raise PipelineError(f'{path}: kanonik tekrar')
            result[rid] = digest
    return result


def check_development_record(dev):
    if not isinstance(dev, dict) or set(dev) != {'schema_version', 'record_id', 'batch_id', 'runtime',
                                                  'source', 'generation', 'quality'}:
        raise PipelineError('Geliştirme kaydı alanları geçersiz')
    if dev['schema_version'] != '1' or not isinstance(dev['record_id'], str) or not isinstance(dev['batch_id'], str):
        raise PipelineError('Geliştirme kimliği/şema sürümü geçersiz')
    runtime = dev['runtime']
    if not isinstance(runtime, dict) or set(runtime) != {'word', 'category', 'difficulty', 'hints'} or not isinstance(runtime['word'], str) or not runtime['word'].strip() or not isinstance(runtime['category'], str) or not runtime['category'].strip() or runtime['difficulty'] not in LEVELS:
        raise PipelineError('Geliştirme runtime alanları geçersiz')
    hints = runtime['hints']
    if not isinstance(hints, dict) or set(hints) != set(LEVELS) or any(not isinstance(hints[level], list) or any(not isinstance(h, str) or not h.strip() for h in hints[level]) for level in LEVELS):
        raise PipelineError('Geliştirme ipucu alanları geçersiz')
    source, generation, quality = dev['source'], dev['generation'], dev['quality']
    if not isinstance(source, dict) or set(source) != {'kind', 'reference', 'license'} or source.get('kind') not in ('legacy', 'original', 'external') or not isinstance(source.get('reference'), str) or not source['reference'].strip() or not (source.get('license') is None or isinstance(source.get('license'), str)):
        raise PipelineError('Kaynak/provenans alanları geçersiz')
    if not isinstance(generation, dict) or not set(generation).issubset({'method', 'created_at', 'rationale'}) or not isinstance(generation.get('method'), str) or not generation['method'].strip() or not isinstance(generation.get('created_at'), str) or ('rationale' in generation and not isinstance(generation['rationale'], str)):
        raise PipelineError('Üretim metadata alanları geçersiz')
    try:
        parsed_date = datetime.fromisoformat(generation['created_at'].replace('Z', '+00:00'))
        if parsed_date.tzinfo is None or 'T' not in generation['created_at']:
            raise ValueError('timezone/time required')
    except ValueError as exc:
        raise PipelineError('Üretim tarihi geçersiz') from exc
    if not isinstance(quality, dict) or not set(quality).issubset({'decision', 'reviewer', 'notes', 'record_sha256'}) or quality.get('decision') not in ('PENDING', 'PASS', 'REVISE', 'REJECT') or ('reviewer' in quality and quality['reviewer'] is not None and not isinstance(quality['reviewer'], str)) or ('notes' in quality and (not isinstance(quality['notes'], list) or any(not isinstance(x, str) for x in quality['notes']))):
        raise PipelineError('Kalite metadata alanları geçersiz')
    if quality.get('record_sha256') is not None and (not isinstance(quality['record_sha256'], str) or len(quality['record_sha256']) != 64 or any(c not in '0123456789abcdef' for c in quality['record_sha256'])):
        raise PipelineError('Kalite kayıt hash biçimi geçersiz')
    return True


def legacy_hashes(root=ROOT):
    # The preserved source files are the authority for legacy identity/content.
    if not (Path(root) / 'data/curated.txt').exists():
        return {}
    from build import load_dataset
    db = load_dataset(root)
    return {record_id(category, record['word']): digest_bytes(canonical_bytes(record))
            for category, rows in db.items() for record in rows}


def validate_batches(root=ROOT):
    from batch_manager import check_manifest
    from pipeline_common import manifest_path
    errors = []
    checked = 0
    for path in sorted((Path(root) / 'data/batches').glob('*.json')):
        identifier = path.stem
        try:
            manifest = read_json(manifest_path(root, identifier))
            check_manifest(manifest, root)
            records = read_json(path)
            for n, dev in enumerate(records, 1):
                check_development_record(dev)
                runtime = dev['runtime']
                if dev.get('schema_version') != '1' or dev.get('batch_id') != identifier:
                    raise PipelineError(f'{path}[{n}]: geliştirme metadata geçersiz')
                if dev.get('record_id') != record_id(runtime['category'], runtime['word']):
                    raise PipelineError(f'{path}[{n}]: record_id geçersiz')
                if runtime['category'] != manifest['category'] or runtime['difficulty'] != manifest['difficulty']:
                    raise PipelineError(f'{path}[{n}]: batch kapsamı uyuşmuyor')
                if manifest['status'] not in ('PENDING', 'WORDS_GENERATED'):
                    lengths = [len(runtime['hints'][level]) for level in LEVELS]
                    if lengths != [9, 9, 9]:
                        raise PipelineError(f'{path}[{n}]: yeni tamamlanmış kayıt 9/9/9 olmalı')
                checked += 1
        except (PipelineError, KeyError, TypeError, ValueError) as exc:
            errors.append(str(exc))
    return errors, checked


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('partial', 'strict'), default='partial')
    parser.add_argument('--input', type=Path, default=ROOT / 'data/words.json')
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args(argv)
    try:
        report = validate(read_json(args.input), root=args.root, mode=args.mode,
                          canonical_records=canonical_approvals(args.root),
                          legacy_records=legacy_hashes(args.root))
        batch_errors, checked = validate_batches(args.root)
        report['errors'].extend(batch_errors)
        report['stats']['development_batch_records_checked'] = checked
        report['ok'] = not report['errors']
    except (PipelineError, OSError, KeyError, TypeError, ValueError) as exc:
        report = {'ok': False, 'mode': args.mode, 'errors': [str(exc)], 'warnings': [], 'stats': {}}
    if args.report:
        from pipeline_common import atomic_json
        atomic_json(args.report, report)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"{args.mode}: {'PASS' if report['ok'] else 'FAIL'} | {report['stats']}")
        for message in report['errors']:
            print('ERROR:', message)
        for message in report['warnings']:
            print('WARN:', message)
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
