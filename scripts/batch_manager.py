"""Create, advance, and verify batch manifests with exclusive locks."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

from pipeline_common import (ROOT, LEVELS, SCHEMA_VERSION, PipelineError, atomic_json,
                             batch_id, batch_path, categories, digest_file, locked,
                             manifest_path, read_json, require, review_path)

TRANSITIONS = {
    'PENDING': {'WORDS_GENERATED'},
    'WORDS_GENERATED': {'HINTS_GENERATED'},
    'HINTS_GENERATED': {'UNDER_REVIEW'},
    'UNDER_REVIEW': {'REVISION_REQUIRED', 'APPROVED'},
    'REVISION_REQUIRED': {'WORDS_GENERATED', 'HINTS_GENERATED', 'UNDER_REVIEW'},
    'APPROVED': {'VALIDATED', 'REVISION_REQUIRED'},
    'VALIDATED': {'MERGED', 'REVISION_REQUIRED'},
    'MERGED': set(),
}


def check_manifest(manifest, root=ROOT, *, allow_pending_batch=False,
                   allow_changed_checkpoint=False, allow_orphan_count=False):
    require(isinstance(manifest, dict), 'Manifest nesnesi gerekli')
    for field in ('schema_version', 'batch_id', 'category', 'difficulty', 'batch_number',
                  'target_records', 'current_records', 'status', 'source_sha256', 'checkpoint_sha256'):
        require(field in manifest, f'Manifest alanı eksik: {field}')
    require(manifest['schema_version'] == SCHEMA_VERSION, 'Şema sürümü geçersiz')
    require(manifest['category'] in categories(root), 'Bilinmeyen kategori')
    require(manifest['category'] != 'Ülkeler', 'Ülkeler kategorisi ürün kapsam kararı bekliyor: BLOCKED')
    require(manifest['difficulty'] in LEVELS, 'Geçersiz zorluk')
    require(isinstance(manifest['batch_number'], int) and manifest['batch_number'] > 0, 'Geçersiz sıra')
    require(manifest['batch_id'] == batch_id(manifest['category'], manifest['difficulty'], manifest['batch_number']),
            'Batch kimliği bileşenlerle uyuşmuyor')
    require(isinstance(manifest['target_records'], int) and manifest['target_records'] > 0, 'Geçersiz hedef')
    require(isinstance(manifest['current_records'], int) and 0 <= manifest['current_records'] <= manifest['target_records'],
            'Geçersiz mevcut kayıt sayısı')
    require(manifest['status'] in TRANSITIONS, 'Geçersiz durum')
    require(manifest.get('writer') is None or isinstance(manifest['writer'], str) and manifest['writer'].strip(),
            'Geçersiz writer sahibi')
    for field in ('source_sha256', 'checkpoint_sha256'):
        value = manifest[field]
        require(value is None or isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value),
                f'{field}: geçersiz SHA-256')
    path = batch_path(root, manifest['batch_id'])
    if manifest['status'] != 'PENDING':
        require(path.exists(), f'{path}: checkpoint yok')
        if not allow_changed_checkpoint:
            require(manifest['checkpoint_sha256'] == digest_file(path), f'{path}: checkpoint hash uyuşmazlığı')
        batch = read_json(path)
        require(isinstance(batch, list), f'{path}: kayıt listesi bekleniyor')
        if not allow_orphan_count:
            require(len(batch) == manifest['current_records'], f'{path}: manifest sayısı uyuşmuyor')
    elif path.exists() and not allow_pending_batch:
        raise PipelineError(f'{path}: PENDING manifest için beklenmeyen batch dosyası')
    return True


def create(root, category, difficulty, number, target=10):
    root = Path(root)
    require(category in categories(root), 'Bilinmeyen kategori')
    require(category != 'Ülkeler', 'Ülkeler kategorisi ürün kapsam kararı bekliyor: BLOCKED')
    identifier = batch_id(category, difficulty, number)
    path = manifest_path(root, identifier)
    with locked(path):
        require(not path.exists(), f'{identifier}: manifest zaten var; yeniden oluşturulmadı')
        require(not batch_path(root, identifier).exists(), f'{identifier}: batch dosyası zaten var')
        manifest = {'schema_version': SCHEMA_VERSION, 'batch_id': identifier,
                    'category': category, 'difficulty': difficulty, 'batch_number': number,
                    'target_records': target, 'current_records': 0, 'status': 'PENDING',
                    'source_sha256': None, 'checkpoint_sha256': None, 'writer': None}
        check_manifest(manifest, root)
        atomic_json(path, manifest)
    return manifest


def claim(root, identifier, owner, *, takeover_expected_hash=None, confirm_owner_stopped=False):
    require(isinstance(owner, str) and owner.strip(), 'Writer sahibi gerekli')
    path = manifest_path(root, identifier)
    with locked(path):
        manifest = read_json(path)
        current = manifest.get('writer')
        takeover = current not in (None, owner)
        check_manifest(manifest, root, allow_pending_batch=takeover and confirm_owner_stopped,
                       allow_changed_checkpoint=takeover and confirm_owner_stopped,
                       allow_orphan_count=takeover and confirm_owner_stopped)
        if current not in (None, owner):
            expected = 'none' if manifest['checkpoint_sha256'] is None else manifest['checkpoint_sha256']
            require(confirm_owner_stopped and takeover_expected_hash == expected,
                    f'{identifier}: {current} sahibi aktif; takeover için mevcut checkpoint hash gerekli')
        manifest['writer'] = owner
        atomic_json(path, manifest)
        return manifest


def release(root, identifier, owner):
    path = manifest_path(root, identifier)
    with locked(path):
        manifest = read_json(path)
        check_manifest(manifest, root)
        require(manifest.get('writer') == owner, 'Writer sahibi uyuşmuyor')
        manifest['writer'] = None
        atomic_json(path, manifest)
        return manifest


def write_batch(root, identifier, records, *, owner, target_state, expected_hash=None):
    """The only supported batch writer; lock spans data and manifest checkpoint."""
    require(isinstance(records, list), 'Batch kayıt listesi gerekli')
    require(isinstance(owner, str) and owner.strip(), 'Writer sahibi gerekli')
    path = manifest_path(root, identifier)
    with locked(path):
        manifest = read_json(path)
        require(manifest.get('writer') == owner, 'Batch yazma sahibi uyuşmuyor')
        require(manifest['checkpoint_sha256'] == expected_hash, 'Önceki checkpoint hash beklentisi uyuşmuyor')
        word_revision = manifest['status'] == target_state == 'WORDS_GENERATED'
        require((target_state in TRANSITIONS[manifest['status']] or word_revision) and
                target_state in ('WORDS_GENERATED', 'HINTS_GENERATED'),
                'Bu yazma için durum geçişi geçersiz')
        batch_file = batch_path(root, identifier)
        if batch_file.exists() and manifest['checkpoint_sha256'] != digest_file(batch_file):
            # An interrupted prior write may be safely resumed only with identical content.
            require(read_json(batch_file) == records, 'Değişmiş checkpoint: içerik uyuşmuyor; manuel inceleme gerekli')
        else:
            check_manifest(manifest, root, allow_pending_batch=True)
        require(0 < len(records) <= manifest['target_records'], 'Batch kaydı boş veya hedef aşıldı')
        from validate_dataset import check_development_record
        from pipeline_common import record_id
        ids = set()
        for record in records:
            check_development_record(record)
            runtime = record['runtime']
            require(record['batch_id'] == identifier and runtime['category'] == manifest['category'] and
                    runtime['difficulty'] == manifest['difficulty'] and
                    record['record_id'] == record_id(runtime['category'], runtime['word']),
                    'Batch kayıt kimliği/kapsamı uyuşmuyor')
            require(record['record_id'] not in ids, 'Batch içi kelime tekrarı')
            ids.add(record['record_id'])
            if target_state == 'HINTS_GENERATED':
                require(all(len(runtime['hints'][level]) == 9 for level in LEVELS),
                        'HINTS_GENERATED için 9/9/9 ipucu gerekli')
        if target_state == 'WORDS_GENERATED':
            from word_index import entries
            from pipeline_common import identity
            existing = {}
            for item in entries(root):
                if item.get('batch_id') == identifier and item['source'] == 'active':
                    continue
                existing.setdefault(identity(item['word']), item)
            for record in records:
                key = identity(record['runtime']['word'])
                require(key not in existing, f"{record['runtime']['word']}: global kelime tekrarı")
        if target_state == 'HINTS_GENERATED':
            # A direct hint write must still reject conflicts created by another active batch.
            from word_index import entries
            from pipeline_common import identity
            existing = {identity(item['word']) for item in entries(root)
                        if not (item.get('batch_id') == identifier and item['source'] == 'active')}
            for record in records:
                require(identity(record['runtime']['word']) not in existing, 'Global kelime tekrarı')
        if not batch_file.exists() or read_json(batch_file) != records:
            atomic_json(batch_file, records)
        manifest['current_records'] = len(records)
        manifest['checkpoint_sha256'] = digest_file(batch_file)
        if manifest['source_sha256'] is None:
            manifest['source_sha256'] = manifest['checkpoint_sha256']
        manifest['status'] = target_state
        atomic_json(path, manifest)
        return manifest


def review_is_approved(root, manifest, *, require_v2=False):
    from review_contract import validate_review
    return validate_review(root, manifest, require_v2=require_v2)


def advance(root, identifier, target_state, *, expected_hash=None):
    path = manifest_path(root, identifier)
    with locked(path):
        manifest = read_json(path)
        changed = expected_hash is not None
        if changed:
            require(expected_hash == manifest.get('checkpoint_sha256'),
                    'Önceki checkpoint hash beklentisi uyuşmuyor')
            require(target_state in ('WORDS_GENERATED', 'HINTS_GENERATED') and
                    manifest.get('status') in ('WORDS_GENERATED', 'REVISION_REQUIRED'),
                    'Bu geçişte checkpoint değişimi yasak')
        check_manifest(manifest, root, allow_pending_batch=True, allow_changed_checkpoint=changed)
        old = manifest['status']
        require(target_state in TRANSITIONS[old], f'Geçersiz durum geçişi: {old} → {target_state}')
        require(target_state not in ('WORDS_GENERATED', 'HINTS_GENERATED'),
                'Veri yazan geçişler yalnızca claim + write API ile yapılır')
        if target_state != 'PENDING':
            batch_file = batch_path(root, identifier)
            require(batch_file.exists(), f'{batch_file}: checkpoint dosyası yok')
            batch = read_json(batch_file)
            require(isinstance(batch, list), f'{batch_file}: liste bekleniyor')
            require(len(batch) <= manifest['target_records'], 'Batch hedefi aşıldı')
            manifest['current_records'] = len(batch)
            manifest['checkpoint_sha256'] = digest_file(batch_file)
            if manifest['source_sha256'] is None:
                manifest['source_sha256'] = manifest['checkpoint_sha256']
            if target_state in ('HINTS_GENERATED', 'UNDER_REVIEW', 'APPROVED', 'VALIDATED', 'MERGED'):
                from validate_dataset import check_development_record
                from pipeline_common import record_id
                for record in batch:
                    check_development_record(record)
                    runtime = record['runtime']
                    require(runtime['category'] == manifest['category'] and
                            runtime['difficulty'] == manifest['difficulty'] and
                            record['record_id'] == record_id(runtime['category'], runtime['word']),
                            'Batch kayıt kimliği/kapsamı uyuşmuyor')
                    require(all(len(runtime['hints'][level]) == 9 for level in LEVELS),
                            'Tamamlanmış batch kaydı 9/9/9 ipucu içermeli')
        if target_state in ('APPROVED', 'VALIDATED', 'MERGED'):
            review_is_approved(root, manifest, require_v2=manifest['status'] != 'MERGED')
        if target_state in ('VALIDATED', 'MERGED'):
            require(manifest['current_records'] == manifest['target_records'], 'Batch tamamlanmadı')
        manifest['status'] = target_state
        atomic_json(path, manifest)
        return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    sub = parser.add_subparsers(dest='command', required=True)
    create_cmd = sub.add_parser('create')
    create_cmd.add_argument('--category', required=True)
    create_cmd.add_argument('--difficulty', required=True, choices=LEVELS)
    create_cmd.add_argument('--number', required=True, type=int)
    create_cmd.add_argument('--target', type=int, default=10)
    advance_cmd = sub.add_parser('advance')
    advance_cmd.add_argument('batch_id')
    advance_cmd.add_argument('state', choices=TRANSITIONS)
    advance_cmd.add_argument('--expected-hash', help='Yazma öncesi manifest checkpoint SHA-256 değeri')
    check_cmd = sub.add_parser('check')
    check_cmd.add_argument('batch_id')
    claim_cmd = sub.add_parser('claim')
    claim_cmd.add_argument('batch_id')
    claim_cmd.add_argument('--owner', required=True)
    claim_cmd.add_argument('--takeover-expected-hash')
    claim_cmd.add_argument('--confirm-owner-stopped', action='store_true',
                           help='Orchestrator eski agentın durduğunu haricen doğruladı')
    release_cmd = sub.add_parser('release')
    release_cmd.add_argument('batch_id')
    release_cmd.add_argument('--owner', required=True)
    write_cmd = sub.add_parser('write')
    write_cmd.add_argument('batch_id')
    write_cmd.add_argument('--owner', required=True)
    write_cmd.add_argument('--input', required=True, type=Path)
    write_cmd.add_argument('--state', required=True, choices=('WORDS_GENERATED', 'HINTS_GENERATED'))
    write_cmd.add_argument('--expected-hash')
    args = parser.parse_args(argv)
    try:
        if args.command == 'create':
            result = create(args.root, args.category, args.difficulty, args.number, args.target)
        elif args.command == 'advance':
            result = advance(args.root, args.batch_id, args.state, expected_hash=args.expected_hash)
        elif args.command == 'claim':
            result = claim(args.root, args.batch_id, args.owner,
                           takeover_expected_hash=args.takeover_expected_hash,
                           confirm_owner_stopped=args.confirm_owner_stopped)
        elif args.command == 'release':
            result = release(args.root, args.batch_id, args.owner)
        elif args.command == 'write':
            result = write_batch(args.root, args.batch_id, read_json(args.input), owner=args.owner,
                                 target_state=args.state, expected_hash=args.expected_hash)
        else:
            result = read_json(manifest_path(args.root, args.batch_id))
            check_manifest(result, args.root)
        print(f"{result['batch_id']}: {result['status']} ({result['current_records']}/{result['target_records']})")
        return 0
    except (PipelineError, OSError, KeyError, TypeError) as exc:
        print(f'Batch hatası: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
