"""Temporary-fixture tests; never mutate the game's production dataset."""
import contextlib
from copy import deepcopy
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import batch_manager as bm
import build
import dataset_status
import merge_dataset
import pipeline_common as common
import plan_batches
import validate_dataset as vd

SOURCE = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copy(SOURCE / 'REQUIREMENTS.md', self.root / 'REQUIREMENTS.md')
        for name in ('categories', 'batches', 'reviews', 'manifests'):
            (self.root / 'data' / name).mkdir(parents=True)
        self.names = common.categories(self.root)
        self.db = {name: [] for name in self.names}
        common.atomic_json(self.root / 'data/words.json', self.db)

    def tearDown(self):
        self.temp.cleanup()

    def runtime(self, word='Deneme', category=None, difficulty='easy', n=9):
        category = category or self.names[0]
        return {'word': word, 'category': category, 'difficulty': difficulty,
                'hints': {level: [f'{level} bağlantı {i}' for i in range(n)] for level in common.LEVELS}}

    def dev(self, runtime, identifier):
        return {'schema_version': '1', 'record_id': common.record_id(runtime['category'], runtime['word']),
                'batch_id': identifier, 'runtime': runtime,
                'source': {'kind': 'original', 'reference': 'test', 'license': None},
                'generation': {'method': 'fixture', 'created_at': '2026-01-01T00:00:00Z'},
                'quality': {'decision': 'PENDING'}}

    def review(self, identifier, batch):
        path = common.batch_path(self.root, identifier)
        return {'schema_version': '2', 'batch_id': identifier, 'checkpoint_sha256': common.digest_file(path),
                'reviewer': 'independent-quality-agent', 'producer': 'fixture-generator',
                'decision': 'PASS', 'semantic_cross_record_check': 'PASS',
                'hint_positions': {level: list(range(9)) for level in common.LEVELS},
                'records': [{'record_id': x['record_id'], 'record_sha256': common.record_digest(x),
                             'decision': 'PASS', 'word_decision': 'PASS',
                             'coverage': 'all_27_hints_reviewed', 'hint_issues': []} for x in batch]}

    def prepared(self, word='Deneme', target=1):
        manifest = bm.create(self.root, self.names[0], 'easy', 1, target)
        identifier = manifest['batch_id']
        batch = [self.dev(self.runtime(word if i == 0 else f'{word}{i}'), identifier) for i in range(target)]
        bm.claim(self.root, identifier, 'word-agent')
        words = bm.write_batch(self.root, identifier, batch, owner='word-agent', target_state='WORDS_GENERATED')
        bm.release(self.root, identifier, 'word-agent')
        bm.claim(self.root, identifier, 'hint-agent')
        bm.write_batch(self.root, identifier, batch, owner='hint-agent', target_state='HINTS_GENERATED',
                       expected_hash=words['checkpoint_sha256'])
        bm.release(self.root, identifier, 'hint-agent')
        bm.advance(self.root, identifier, 'UNDER_REVIEW')
        common.atomic_json(common.review_path(self.root, identifier), self.review(identifier, batch))
        bm.advance(self.root, identifier, 'APPROVED')
        bm.advance(self.root, identifier, 'VALIDATED')
        return identifier, batch

    def test_batch_create_and_same_plan(self):
        first = plan_batches.plan(self.root, 10, [self.names[0]], ['easy'], False)
        second = plan_batches.plan(self.root, 10, [self.names[0]], ['easy'], False)
        self.assertEqual((first['created'], second['created']), (10, 0))

    def test_legacy_quota_final_batch_and_replanning(self):
        legacy = {name: [] for name in self.names}
        for level in common.LEVELS:
            legacy[self.names[0]].extend(self.runtime(f'Legacy {level} {i}', difficulty=level)
                                         for i in range(5))
        common.atomic_json(self.root / 'data/words.json', legacy)
        first = plan_batches.plan(self.root, 10, [self.names[0]], None, False)
        self.assertEqual(first['created'], 30)
        for level in common.LEVELS:
            identifier = common.batch_id(self.names[0], level, 10)
            self.assertEqual(common.read_json(common.manifest_path(self.root, identifier))['target_records'], 5)
        self.assertEqual(plan_batches.plan(self.root, 10, [self.names[0]], None, True)['created'], 0)
        self.assertEqual(plan_batches.plan(self.root, 10, None, None, True)['statuses']['PENDING'], 30)

    def test_countries_blocked_even_direct_create(self):
        with self.assertRaisesRegex(common.PipelineError, 'BLOCKED'):
            bm.create(self.root, 'Ülkeler', 'easy', 1, 10)
        result = plan_batches.plan(self.root, 10, ['Ülkeler'], ['easy'], False)
        self.assertEqual((result['blocked'], result['created']), (10, 0))

    def test_existing_countries_manifest_reported_blocked(self):
        identifier = common.batch_id('Ülkeler', 'easy', 1)
        path = common.manifest_path(self.root, identifier)
        common.atomic_json(path, {'schema_version': '1', 'batch_id': identifier, 'category': 'Ülkeler',
                                  'difficulty': 'easy', 'batch_number': 1, 'target_records': 10,
                                  'current_records': 0, 'status': 'PENDING', 'source_sha256': None,
                                  'checkpoint_sha256': None})
        result = plan_batches.plan(self.root, 10, ['Ülkeler'], ['easy'], True)
        self.assertIn(identifier, result['blocked_existing_manifests'])

    def test_batch_id_deterministic(self):
        self.assertEqual(common.batch_id(self.names[0], 'easy', 1), common.batch_id(self.names[0], 'easy', 1))
        self.assertNotEqual(common.batch_id(self.names[0], 'easy', 1), common.batch_id(self.names[0], 'hard', 1))

    def test_invalid_transition(self):
        manifest = bm.create(self.root, self.names[0], 'easy', 1, 1)
        with self.assertRaisesRegex(common.PipelineError, 'Geçersiz durum'):
            bm.advance(self.root, manifest['batch_id'], 'MERGED')

    def test_concurrent_batch_lock_rejected(self):
        path = common.manifest_path(self.root, common.batch_id(self.names[0], 'easy', 1))
        with common.locked(path):
            with self.assertRaisesRegex(common.PipelineError, 'kilit başka işlemde'):
                bm.create(self.root, self.names[0], 'easy', 1, 1)

    def test_crashed_writer_os_lock_released(self):
        path = common.manifest_path(self.root, common.batch_id(self.names[0], 'easy', 1))
        program = ('import fcntl,os,sys; p=sys.argv[1]; fd=os.open(p,os.O_CREAT|os.O_RDWR,0o600);'
                   'fcntl.flock(fd,fcntl.LOCK_EX); os._exit(0)')
        subprocess.run([sys.executable, '-c', program, str(path)+'.lock'], check=True)
        with common.locked(path):
            self.assertTrue(True)

    def test_writer_claim_and_takeover_guard(self):
        identifier = bm.create(self.root, self.names[0], 'easy', 1, 1)['batch_id']
        bm.claim(self.root, identifier, 'word-agent')
        with self.assertRaises(common.PipelineError):
            bm.claim(self.root, identifier, 'other-agent')
        with self.assertRaises(common.PipelineError):
            bm.write_batch(self.root, identifier, [], owner='other-agent', target_state='WORDS_GENERATED')
        bm.release(self.root, identifier, 'word-agent')
        bm.claim(self.root, identifier, 'other-agent')

    def test_writer_takeover_requires_stopped_confirmation_and_hash(self):
        identifier = bm.create(self.root, self.names[0], 'easy', 1, 1)['batch_id']
        bm.claim(self.root, identifier, 'word-agent')
        batch = [self.dev(self.runtime(), identifier)]
        checkpoint = bm.write_batch(self.root, identifier, batch, owner='word-agent',
                                    target_state='WORDS_GENERATED')['checkpoint_sha256']
        with self.assertRaises(common.PipelineError):
            bm.claim(self.root, identifier, 'replacement', takeover_expected_hash=checkpoint)
        with self.assertRaises(common.PipelineError):
            bm.claim(self.root, identifier, 'replacement', takeover_expected_hash='0'*64,
                     confirm_owner_stopped=True)
        bm.claim(self.root, identifier, 'replacement', takeover_expected_hash=checkpoint,
                 confirm_owner_stopped=True)

    def test_pending_owner_recovery_before_first_write(self):
        identifier = bm.create(self.root, self.names[0], 'easy', 1, 1)['batch_id']
        bm.claim(self.root, identifier, 'old-agent')
        with self.assertRaises(common.PipelineError):
            bm.claim(self.root, identifier, 'new-agent', takeover_expected_hash='none')
        bm.claim(self.root, identifier, 'new-agent', takeover_expected_hash='none',
                 confirm_owner_stopped=True)
        record = self.dev(self.runtime(), identifier)
        result = bm.write_batch(self.root, identifier, [record], owner='new-agent',
                                target_state='WORDS_GENERATED')
        self.assertEqual(result['current_records'], 1)

    def test_pending_owner_recovery_after_orphan_file(self):
        identifier = bm.create(self.root, self.names[0], 'easy', 1, 1)['batch_id']
        bm.claim(self.root, identifier, 'old-agent')
        record = self.dev(self.runtime(), identifier)
        common.atomic_json(common.batch_path(self.root, identifier), [record])
        bm.claim(self.root, identifier, 'new-agent', takeover_expected_hash='none',
                 confirm_owner_stopped=True)
        with self.assertRaisesRegex(common.PipelineError, 'içerik uyuşmuyor'):
            different = self.dev(self.runtime('Başka'), identifier)
            bm.write_batch(self.root, identifier, [different], owner='new-agent',
                           target_state='WORDS_GENERATED')
        result = bm.write_batch(self.root, identifier, [record], owner='new-agent',
                                target_state='WORDS_GENERATED')
        self.assertEqual(result['current_records'], 1)

    def test_nonpending_orphan_count_recovery(self):
        identifier = bm.create(self.root, self.names[0], 'easy', 1, 2)['batch_id']
        bm.claim(self.root, identifier, 'old-agent')
        first = self.dev(self.runtime('Bir'), identifier)
        old = bm.write_batch(self.root, identifier, [first], owner='old-agent',
                             target_state='WORDS_GENERATED')
        second = self.dev(self.runtime('İki'), identifier)
        orphan = [first, second]
        common.atomic_json(common.batch_path(self.root, identifier), orphan)
        with self.assertRaises(common.PipelineError):
            bm.claim(self.root, identifier, 'replacement', takeover_expected_hash=old['checkpoint_sha256'])
        bm.claim(self.root, identifier, 'replacement', takeover_expected_hash=old['checkpoint_sha256'],
                 confirm_owner_stopped=True)
        recovered = bm.write_batch(self.root, identifier, orphan, owner='replacement',
                                   target_state='HINTS_GENERATED', expected_hash=old['checkpoint_sha256'])
        self.assertEqual(recovered['current_records'], 2)

    def test_missing_writer_rejected(self):
        identifier = bm.create(self.root, self.names[0], 'easy', 1, 1)['batch_id']
        with self.assertRaisesRegex(common.PipelineError, 'Writer sahibi gerekli'):
            bm.write_batch(self.root, identifier, [], owner=None, target_state='WORDS_GENERATED')

    def test_interrupted_batch_write_resume_identical_content(self):
        identifier = bm.create(self.root, self.names[0], 'easy', 1, 1)['batch_id']
        bm.claim(self.root, identifier, 'word-agent')
        records = [self.dev(self.runtime(), identifier)]
        # Simulate crash after atomic batch replace but before manifest replace.
        common.atomic_json(common.batch_path(self.root, identifier), records)
        result = bm.write_batch(self.root, identifier, records, owner='word-agent',
                                target_state='WORDS_GENERATED')
        self.assertEqual(result['current_records'], 1)
        self.assertEqual(result['checkpoint_sha256'], common.digest_file(common.batch_path(self.root, identifier)))

    def test_resume_after_interruption(self):
        identifier, _ = self.prepared()
        self.assertEqual(bm.check_manifest(common.read_json(common.manifest_path(self.root, identifier)), self.root), True)

    def test_modified_checkpoint_rejected(self):
        identifier, batch = self.prepared()
        batch[0]['runtime']['word'] = 'Bozuldu'
        common.atomic_json(common.batch_path(self.root, identifier), batch)
        with self.assertRaisesRegex(common.PipelineError, 'checkpoint hash'):
            bm.advance(self.root, identifier, 'MERGED')

    def test_hint_stage_checkpoint_update_with_expected_hash(self):
        manifest = bm.create(self.root, self.names[0], 'easy', 1, 1)
        identifier = manifest['batch_id']
        row = self.dev(self.runtime(n=2), identifier)
        bm.claim(self.root, identifier, 'word-agent')
        words = bm.write_batch(self.root, identifier, [row], owner='word-agent', target_state='WORDS_GENERATED')
        bm.release(self.root, identifier, 'word-agent')
        bm.claim(self.root, identifier, 'hint-agent')
        row['runtime'] = self.runtime(n=9)
        with self.assertRaisesRegex(common.PipelineError, 'Veri yazan geçişler'):
            bm.advance(self.root, identifier, 'HINTS_GENERATED')
        hints = bm.write_batch(self.root, identifier, [row], owner='hint-agent',
                               target_state='HINTS_GENERATED', expected_hash=words['checkpoint_sha256'])
        bm.release(self.root, identifier, 'hint-agent')
        self.assertNotEqual(hints['checkpoint_sha256'], words['checkpoint_sha256'])

    def test_review_hash_mismatch(self):
        identifier, batch = self.prepared()
        review = self.review(identifier, batch)
        review['records'][0]['record_sha256'] = '0' * 64
        common.atomic_json(common.review_path(self.root, identifier), review)
        with self.assertRaisesRegex(common.PipelineError, 'inceleme/hash'):
            merge_dataset.merge(self.root, identifier)

    def test_turkish_casing_and_unicode(self):
        self.assertEqual(common.identity('  İSTANBUL  '), common.identity('istanbul'))
        self.assertEqual(common.identity('ISPARTA'), common.identity('ısparta'))
        self.assertNotEqual(common.identity('I'), common.identity('i'))
        self.assertEqual(common.identity('Çam'), common.identity('Çam'))

    def test_duplicate_same_category(self):
        self.db[self.names[0]] = [self.runtime('Çam'), self.runtime('ÇAM')]
        report = vd.validate(self.db, root=self.root)
        self.assertTrue(any('tekrarlı kelime' in x for x in report['errors']))

    def test_duplicate_different_category(self):
        self.db[self.names[0]] = [self.runtime('Işık')]
        self.db[self.names[1]] = [self.runtime('ışık', self.names[1])]
        self.assertTrue(any('tekrarlı kelime' in x for x in vd.validate(self.db, root=self.root)['errors']))

    def test_duplicate_hint(self):
        row = self.runtime()
        row['hints']['easy'][1] = row['hints']['easy'][0]
        self.db[self.names[0]] = [row]
        self.assertTrue(any('tekrarlı ipucu' in x for x in vd.validate(self.db, root=self.root)['errors']))

    def test_missing_hint(self):
        row = self.runtime()
        row['hints']['easy'] = []
        self.db[self.names[0]] = [row]
        self.assertTrue(any('ipucu dizisi' in x for x in vd.validate(self.db, root=self.root)['errors']))

    def test_invalid_level(self):
        self.db[self.names[0]] = [self.runtime(difficulty='unknown')]
        self.assertFalse(vd.validate(self.db, root=self.root)['ok'])

    def test_unreviewed_new_record_rejected(self):
        self.db[self.names[0]] = [self.runtime()]
        self.assertTrue(any('ne doğrulanmış' in x for x in vd.validate(self.db, root=self.root)['errors']))

    def test_development_metadata_required(self):
        identifier = common.batch_id(self.names[0], 'easy', 1)
        record = self.dev(self.runtime(), identifier)
        del record['source']
        with self.assertRaisesRegex(common.PipelineError, 'Geliştirme kaydı'):
            vd.check_development_record(record)

    def test_development_schema_formats_and_extra_fields(self):
        identifier = common.batch_id(self.names[0], 'easy', 1)
        original = self.dev(self.runtime(), identifier)
        for mutation in ('extra', 'date', 'hash'):
            record = deepcopy(original)
            if mutation == 'extra':
                record['source']['unknown'] = 'x'
            elif mutation == 'date':
                record['generation']['created_at'] = '2026-01-01'
            else:
                record['quality']['record_sha256'] = 'z'*64
            with self.subTest(mutation=mutation), self.assertRaises(common.PipelineError):
                vd.check_development_record(record)

    def test_revise_reject_merge(self):
        for decision in ('REVISE', 'REJECT'):
            with self.subTest(decision=decision):
                identifier, batch = self.prepared() if decision == 'REVISE' else (self.identifier, self.batch)
                self.identifier, self.batch = identifier, batch
                review = self.review(identifier, batch)
                review['records'][0]['decision'] = decision
                common.atomic_json(common.review_path(self.root, identifier), review)
                with self.assertRaises(common.PipelineError):
                    merge_dataset.merge(self.root, identifier)

    def test_valid_merge_and_second_merge(self):
        identifier, _ = self.prepared()
        result = merge_dataset.merge(self.root, identifier)
        self.assertEqual(result['records'], 1)
        self.assertEqual(len(vd.canonical_approvals(self.root)), 1)
        with self.assertRaisesRegex(common.PipelineError, 'VALIDATED'):
            merge_dataset.merge(self.root, identifier)

    def test_merged_record_without_independent_review_rejected(self):
        identifier, _ = self.prepared()
        merge_dataset.merge(self.root, identifier)
        common.review_path(self.root, identifier).unlink()
        with self.assertRaises(common.PipelineError):
            vd.canonical_approvals(self.root)

    def test_merge_interruption_recovery(self):
        identifier, _ = self.prepared()
        real_advance = merge_dataset.advance
        def fail_after_write(*args):
            raise OSError('simulated interruption')
        merge_dataset.advance = fail_after_write
        try:
            with self.assertRaises(OSError):
                merge_dataset.merge(self.root, identifier)
        finally:
            merge_dataset.advance = real_advance
        result = merge_dataset.merge(self.root, identifier)
        self.assertTrue(result['recovered'])
        self.assertEqual(common.read_json(common.manifest_path(self.root, identifier))['status'], 'MERGED')

    def test_failed_merge_preserves_canonical(self):
        identifier, _ = self.prepared()
        path = common.category_path(self.root, self.names[0])
        common.atomic_json(path, [])
        before = path.read_bytes()
        review = common.read_json(common.review_path(self.root, identifier))
        review['decision'] = 'REJECT'
        common.atomic_json(common.review_path(self.root, identifier), review)
        with self.assertRaises(common.PipelineError):
            merge_dataset.merge(self.root, identifier)
        self.assertEqual(path.read_bytes(), before)

    def test_partial_validation(self):
        row = self.runtime(n=2)
        self.db[self.names[0]] = [row]
        hashes = {common.record_id(row['category'], row['word']): common.digest_bytes(common.canonical_bytes(row))}
        self.assertTrue(vd.validate(self.db, root=self.root, legacy_records=hashes)['ok'])

    def test_strict_failure_missing_review(self):
        row = self.runtime()
        self.db[self.names[0]] = [row]
        self.assertFalse(vd.validate(self.db, root=self.root, mode='strict')['ok'])

    def test_strict_synthetic_success(self):
        synthetic = {name: [] for name in self.names}
        approvals = {}
        for c, category in enumerate(self.names):
            for level in common.LEVELS:
                for n in range(100):
                    row = self.runtime(f'Kavram{c}_{level}_{n}', category, level)
                    synthetic[category].append(row)
                    approvals[common.record_id(category, row['word'])] = common.digest_bytes(common.canonical_bytes(row))
        report = vd.validate(synthetic, root=self.root, mode='strict', canonical_records=approvals)
        self.assertTrue(report['ok'], report['errors'][:3])
        self.assertEqual(report['stats']['hints'], 243000)

    def test_production_build_failure_preserves_html(self):
        # Test the production gate before any output mutation.
        old = b'working-html'
        target = self.root / 'dist/sahtekar.html'
        target.parent.mkdir()
        target.write_bytes(old)
        with self.assertRaises(build.BuildError):
            build.production_gate(self.db)
        self.assertEqual(target.read_bytes(), old)

    def test_build_with_canonical_and_legacy_in_temp(self):
        for name in ('curated.txt', 'extra.txt', 'third.txt'):
            shutil.copy(SOURCE / 'data' / name, self.root / 'data' / name)
        (self.root / 'src').mkdir()
        for name in ('index.html', 'style.css', 'game.js'):
            shutil.copy(SOURCE / 'src' / name, self.root / 'src' / name)
        identifier, _ = self.prepared(word='Yeni Deneme')
        merge_dataset.merge(self.root, identifier)
        original_root = build.ROOT
        build.ROOT = self.root
        try:
            original_argv = sys.argv
            sys.argv = ['build.py', '--mode', 'development']
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    code = build.main()
            finally:
                sys.argv = original_argv
        finally:
            build.ROOT = original_root
        self.assertEqual(code, 0)
        combined = common.read_json(self.root / 'data/words.json')
        self.assertEqual(sum(map(len, combined.values())), 451)
        self.assertEqual(sum(len(a) for rows in combined.values() for r in rows for a in r['hints'].values()), 3375)
        self.assertNotIn('record_id', (self.root / 'dist/sahtekar.html').read_text())
        before = common.digest_file(self.root / 'dist/sahtekar.html')
        build.ROOT = self.root
        original_argv = sys.argv
        sys.argv = ['build.py', '--mode', 'production']
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                failure = build.main()
        finally:
            sys.argv = original_argv
            build.ROOT = original_root
        self.assertEqual(failure, 1)
        self.assertEqual(common.digest_file(self.root / 'dist/sahtekar.html'), before)

    def test_status_counts(self):
        row = self.runtime(n=2)
        self.db[self.names[0]] = [row]
        common.atomic_json(self.root / 'data/words.json', self.db)
        result = dataset_status.status(self.root)
        self.assertEqual((result['words'], result['hints'], result['legacy_words']), (1, 6, 1))


class ReviewV2Tests(unittest.TestCase):
    setUp = PipelineTests.setUp
    tearDown = PipelineTests.tearDown
    runtime = PipelineTests.runtime
    dev = PipelineTests.dev
    review = PipelineTests.review
    prepared = PipelineTests.prepared
    def test_v2_coverage_hash_and_position_guards(self):
        identifier, batch = self.prepared()
        path = common.review_path(self.root, identifier)
        original = common.read_json(path)
        mutations = [
            lambda r: r['records'][0].pop('coverage'),
            lambda r: r['records'].append(deepcopy(r['records'][0])),
            lambda r: r.__setitem__('checkpoint_sha256', '0'*64),
            lambda r: r['records'][0].__setitem__('record_sha256', '0'*64),
            lambda r: r['hint_positions']['easy'].pop(),
            lambda r: r['records'][0]['hint_issues'].append({'difficulty': 'easy', 'index': 0,
                                                               'decision': 'REVISE', 'reason': 'somut sorun'}),
        ]
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                review = deepcopy(original)
                mutate(review)
                common.atomic_json(path, review)
                with self.assertRaises(common.PipelineError):
                    bm.review_is_approved(self.root, common.read_json(common.manifest_path(self.root, identifier)),
                                          require_v2=True)

    def test_v1_legacy_reader_and_new_gate(self):
        identifier, batch = self.prepared()
        review = self.review(identifier, batch)
        review.pop('schema_version')
        for field in ('producer', 'semantic_cross_record_check', 'hint_positions'):
            review.pop(field)
        for item in review['records']:
            for field in ('coverage', 'word_decision', 'hint_issues'):
                item.pop(field)
        common.atomic_json(common.review_path(self.root, identifier), review)
        manifest = common.read_json(common.manifest_path(self.root, identifier))
        bm.review_is_approved(self.root, manifest)
        with self.assertRaises(common.PipelineError):
            bm.review_is_approved(self.root, manifest, require_v2=True)

    def test_review_history_and_carried_pass(self):
        from review_contract import publish_review
        identifier, batch = self.prepared(target=2)
        current = self.review(identifier, batch)
        path = common.review_path(self.root, identifier)
        old_bytes = path.read_bytes()
        old_hash = common.digest_bytes(old_bytes)
        manifest_path = common.manifest_path(self.root, identifier)
        manifest = common.read_json(manifest_path)
        manifest['status'] = 'REVISION_REQUIRED'
        common.atomic_json(manifest_path, manifest)
        changed = deepcopy(batch)
        changed[0]['runtime']['hints']['easy'][0] = 'Yeni ipucu'
        common.atomic_json(common.batch_path(self.root, identifier), changed)
        manifest['checkpoint_sha256'] = common.digest_file(common.batch_path(self.root, identifier))
        common.atomic_json(manifest_path, manifest)
        new = self.review(identifier, changed)
        new['previous_review'] = {'path': f'data/review_history/{identifier}/{old_hash}.json',
                                  'sha256': old_hash}
        new['changed_record_cross_check'] = 'PASS'
        new['records'][1]['carried_from'] = {'record_id': changed[1]['record_id'],
                                             'record_sha256': common.record_digest(changed[1])}
        publish_review(self.root, identifier, new)
        history = self.root / new['previous_review']['path']
        self.assertEqual(history.read_bytes(), old_bytes)
        bm.review_is_approved(self.root, common.read_json(manifest_path), require_v2=True)
        bad = deepcopy(new)
        bad['records'][0]['carried_from'] = {'record_id': changed[0]['record_id'],
                                             'record_sha256': common.record_digest(changed[0])}
        with self.assertRaises(common.PipelineError):
            publish_review(self.root, identifier, bad)

    def test_partial_review_targeted_carry_and_merge_gate(self):
        from review_contract import publish_review
        identifier, batch = self.prepared(target=2)
        path = common.review_path(self.root, identifier)
        path.unlink()  # The first independent review has no predecessor.
        manifest_path = common.manifest_path(self.root, identifier)
        manifest = common.read_json(manifest_path)
        manifest['status'] = 'UNDER_REVIEW'
        common.atomic_json(manifest_path, manifest)
        partial = self.review(identifier, batch)
        partial['decision'] = 'REVISE'
        partial['records'][0]['decision'] = 'REVISE'
        partial['records'][0]['hint_issues'] = [
            {'difficulty': 'easy', 'index': 0, 'decision': 'REVISE', 'reason': 'Somut anlamsal sorun'}]
        misleading = deepcopy(partial)
        misleading['decision'] = 'PASS'
        with self.assertRaises(common.PipelineError):
            publish_review(self.root, identifier, misleading)
        publish_review(self.root, identifier, partial)
        with self.assertRaises(common.PipelineError):
            bm.advance(self.root, identifier, 'APPROVED')
        with self.assertRaises(common.PipelineError):
            merge_dataset.merge(self.root, identifier, dry_run=True)

        old_bytes = path.read_bytes()
        old_hash = common.digest_bytes(old_bytes)
        bm.advance(self.root, identifier, 'REVISION_REQUIRED')
        revised = deepcopy(batch)
        revised[0]['runtime']['hints']['easy'][0] = 'Düzeltilmiş ipucu'
        bm.claim(self.root, identifier, 'hint-agent')
        updated = bm.write_batch(self.root, identifier, revised, owner='hint-agent',
                                 target_state='HINTS_GENERATED',
                                 expected_hash=manifest['checkpoint_sha256'])
        bm.release(self.root, identifier, 'hint-agent')
        bm.advance(self.root, identifier, 'UNDER_REVIEW')
        final = self.review(identifier, revised)
        final['previous_review'] = {'path': f'data/review_history/{identifier}/{old_hash}.json',
                                    'sha256': old_hash}
        final['changed_record_cross_check'] = 'PASS'
        final['records'][1]['carried_from'] = {
            'record_id': revised[1]['record_id'],
            'record_sha256': common.record_digest(revised[1])}
        bad = deepcopy(final)
        bad['records'][0]['carried_from'] = {
            'record_id': revised[0]['record_id'],
            'record_sha256': common.record_digest(revised[0])}
        with self.assertRaises(common.PipelineError):
            publish_review(self.root, identifier, bad)
        no_cross_check = deepcopy(final)
        no_cross_check.pop('changed_record_cross_check')
        with self.assertRaises(common.PipelineError):
            publish_review(self.root, identifier, no_cross_check)
        publish_review(self.root, identifier, final)
        self.assertEqual((self.root / final['previous_review']['path']).read_bytes(), old_bytes)
        self.assertEqual(updated['checkpoint_sha256'], final['checkpoint_sha256'])
        bm.advance(self.root, identifier, 'APPROVED')
        bm.advance(self.root, identifier, 'VALIDATED')
        self.assertTrue(merge_dataset.merge(self.root, identifier, dry_run=True)['dry_run'])
        self.assertEqual(merge_dataset.merge(self.root, identifier)['records'], 2)

    def test_runtime_mutations_invalidate_pass(self):
        identifier, batch = self.prepared()
        original = common.read_json(common.batch_path(self.root, identifier))
        manifest_path = common.manifest_path(self.root, identifier)
        for field in ('word', 'category', 'difficulty', 'hint_order', 'hint_text'):
            changed = deepcopy(original)
            runtime = changed[0]['runtime']
            if field == 'word':
                runtime['word'] = 'Başka'
            elif field == 'category':
                runtime['category'] = self.names[1]
            elif field == 'difficulty':
                runtime['difficulty'] = 'hard'
            elif field == 'hint_order':
                runtime['hints']['easy'][0], runtime['hints']['easy'][1] = runtime['hints']['easy'][1], runtime['hints']['easy'][0]
            else:
                runtime['hints']['easy'][0] = 'Yeni ipucu'
            common.atomic_json(common.batch_path(self.root, identifier), changed)
            manifest = common.read_json(manifest_path)
            manifest['checkpoint_sha256'] = common.digest_file(common.batch_path(self.root, identifier))
            common.atomic_json(manifest_path, manifest)
            with self.subTest(field=field), self.assertRaises(common.PipelineError):
                bm.review_is_approved(self.root, manifest, require_v2=True)
            common.atomic_json(common.batch_path(self.root, identifier), original)

    def test_invalid_prior_source_rejected_without_review_replace(self):
        from review_contract import publish_review
        identifier, batch = self.prepared()
        path = common.review_path(self.root, identifier)
        before = path.read_bytes()
        review = self.review(identifier, batch)
        review['previous_review'] = {'path': 'data/review_history/missing.json', 'sha256': '0'*64}
        with self.assertRaises(common.PipelineError):
            publish_review(self.root, identifier, review)
        self.assertEqual(path.read_bytes(), before)

    def test_active_batch_duplicate_rejected(self):
        first = bm.create(self.root, self.names[0], 'easy', 1, 1)['batch_id']
        second = bm.create(self.root, self.names[0], 'easy', 2, 1)['batch_id']
        for identifier in (first, second):
            bm.claim(self.root, identifier, 'word-agent')
        bm.write_batch(self.root, first, [self.dev(self.runtime('Çakışma'), first)],
                       owner='word-agent', target_state='WORDS_GENERATED')
        with self.assertRaisesRegex(common.PipelineError, 'global kelime tekrarı'):
            bm.write_batch(self.root, second, [self.dev(self.runtime('çakışma'), second)],
                           owner='word-agent', target_state='WORDS_GENERATED')
        self.assertFalse(common.batch_path(self.root, second).exists())

    def test_turkish_exact_and_spelling_near(self):
        from word_index import screen
        first = self.root / 'a.json'
        second = self.root / 'b.json'
        common.atomic_json(first, [{'word': 'IŞIK', 'category': self.names[0]}])
        common.atomic_json(second, [{'word': 'ışık', 'category': self.names[1]},
                                    {'word': 'ışık!', 'category': self.names[1]}])
        report = screen(self.root, [first, second])
        self.assertEqual(len(report['exact_duplicates']), 1)
        self.assertGreaterEqual(len(report['near_review']), 1)

if __name__ == '__main__':
    unittest.main()
