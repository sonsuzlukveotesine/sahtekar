"""Versioned, deterministic review validation and immutable review history."""
from pathlib import Path
from pipeline_common import (LEVELS, PipelineError, atomic_json, batch_path, digest_file,
                             locked, read_json, record_digest, require, review_path)

POSITIONS = tuple((level, index) for level in LEVELS for index in range(9))


def _sha(value):
    return isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


def _source(root, review):
    previous = review.get('previous_review')
    if previous is None:
        return
    require(isinstance(previous, dict) and set(previous) == {'path', 'sha256'}, 'Önceki review kaynağı geçersiz')
    relative = previous['path']
    base = Path(root) / 'data/review_history'
    require(isinstance(relative, str) and relative.startswith('data/review_history/') and
            '..' not in Path(relative).parts and _sha(previous['sha256']), 'Önceki review kaynağı geçersiz')
    path = Path(root) / relative
    require(path.is_file() and path.resolve().is_relative_to(base.resolve()) and
            digest_file(path) == previous['sha256'], 'Önceki review hash/kaynak uyuşmuyor')
    prior = read_json(path)
    require(prior.get('batch_id') == review['batch_id'], 'Önceki review batch kimliği uyuşmuyor')
    return prior


def validate_review(root, manifest, *, require_v2=False, candidate=None, allow_partial=False):
    path = review_path(root, manifest['batch_id'])
    review = candidate if candidate is not None else read_json(path)
    batch = read_json(batch_path(root, manifest['batch_id']))
    require(isinstance(review, dict) and review.get('batch_id') == manifest['batch_id'], 'Review batch kimliği uyuşmuyor')
    require(review.get('checkpoint_sha256') == manifest['checkpoint_sha256'] == digest_file(batch_path(root, manifest['batch_id'])),
            'Review batch hash uyuşmuyor')
    require(isinstance(review.get('reviewer'), str) and review['reviewer'].strip(), 'Reviewer gerekli')
    require(review.get('decision') in ('PASS', 'REVISE', 'REJECT'), 'Kalite kararı geçersiz')
    require(allow_partial or review['decision'] == 'PASS', 'PASS kalite kararı gerekli')
    records = review.get('records')
    require(isinstance(records, list) and len(records) == len(batch), 'Her kayıt için karar gerekli')
    ids = [item.get('record_id') for item in records if isinstance(item, dict)]
    require(len(ids) == len(batch) and len(set(ids)) == len(batch), 'Eksik/çift review kararı')
    by_id = {item['record_id']: item for item in records}
    require(set(by_id) == {item['record_id'] for item in batch}, 'Review kapsamı uyuşmuyor')
    version = review.get('schema_version', '1')
    require(version in ('1', '2'), 'Review sürümü geçersiz')
    require(not require_v2 or version == '2', 'Yeni onay için review-v2 gerekli')
    if version == '2':
        require(isinstance(review.get('producer'), str) and review['producer'].strip() and
                review['producer'] != review['reviewer'], 'Bağımsız üretici/inceleyen kimlikleri gerekli')
        require(review.get('semantic_cross_record_check') in ('PASS', 'REVISE', 'REJECT'),
                'Batch semantik tekrar incelemesi gerekli')
        require(allow_partial or review['semantic_cross_record_check'] == 'PASS',
                'Batch semantik tekrar incelemesi gerekli')
        require(review.get('hint_positions') == {'easy': list(range(9)), 'medium': list(range(9)),
                                                 'hard': list(range(9))}, 'İpucu konum sözleşmesi geçersiz')
        prior = _source(root, review)
    else:
        prior = None
    for dev in batch:
        item = by_id[dev['record_id']]
        require(item.get('decision') in ('PASS', 'REVISE', 'REJECT') and
                item.get('record_sha256') == record_digest(dev),
                f"{dev['record_id']}: inceleme/hash geçersiz")
        require(allow_partial or item['decision'] == 'PASS', f"{dev['record_id']}: PASS kalite kararı gerekli")
        if version == '2':
            require(item.get('coverage') == 'all_27_hints_reviewed' and
                    item.get('word_decision') in ('PASS', 'REVISE', 'REJECT'),
                    'Kelime veya 27 ipucu kapsamı eksik')
            issues = item.get('hint_issues', [])
            require(isinstance(issues, list), 'İpucu kararları geçersiz')
            seen = set()
            for issue in issues:
                require(isinstance(issue, dict) and set(issue) == {'difficulty', 'index', 'decision', 'reason'},
                        'Konumlu ipucu kararı geçersiz')
                pos = (issue['difficulty'], issue['index'])
                require(pos in POSITIONS and pos not in seen and issue['decision'] in ('REVISE', 'REJECT') and
                        isinstance(issue['reason'], str) and issue['reason'].strip(), 'Geçersiz/çift/çelişkili ipucu kararı')
                seen.add(pos)
            if item['decision'] == 'PASS':
                require(item['word_decision'] == 'PASS' and not issues,
                        'PASS kaydında REVISE/REJECT karar var')
            else:
                require(item['word_decision'] != 'PASS' or issues,
                        'REVISE/REJECT kaydında somut sorun gerekli')
                require(not item.get('carried_from'), 'Sorunlu kayıt devralınamaz')
            carried = item.get('carried_from')
            if carried is not None:
                require(prior is not None and isinstance(carried, dict) and
                        carried == {'record_id': dev['record_id'], 'record_sha256': record_digest(dev)},
                        'Devralınan kayıt hash geçersiz')
                previous_items = [x for x in prior.get('records', []) if x.get('record_id') == dev['record_id']]
                require(len(previous_items) == 1 and previous_items[0].get('decision') == 'PASS' and
                        previous_items[0].get('record_sha256') == record_digest(dev), 'Önceki PASS geçersiz')
                require(prior.get('schema_version') == '2' and
                        prior.get('decision') in ('PASS', 'REVISE', 'REJECT') and
                        prior.get('semantic_cross_record_check') == 'PASS' and
                        prior.get('reviewer') != prior.get('producer') and _sha(prior.get('checkpoint_sha256')) and
                        prior.get('hint_positions') == {'easy': list(range(9)), 'medium': list(range(9)),
                                                       'hard': list(range(9))} and
                        previous_items[0].get('coverage') == 'all_27_hints_reviewed' and
                        previous_items[0].get('word_decision') == 'PASS' and not previous_items[0].get('hint_issues'),
                        'Önceki kapsam doğrulanamadı')
                require(review.get('changed_record_cross_check') == 'PASS', 'Değişen kayıtların batch ilişkisi incelenmeli')
        elif 'hint_reviews' in item:
            hints = item['hint_reviews']
            require(isinstance(hints, list) and len(hints) == 27, 'V1 ipucu kapsamı eksik')
            for n, (level, index) in enumerate(POSITIONS):
                hint = hints[n]
                require(isinstance(hint, dict) and hint.get('difficulty') == level and
                        hint.get('hint') == dev['runtime']['hints'][level][index] and hint.get('decision') == 'PASS',
                        'V1 ipucu kararı/kapsamı geçersiz')
    if version == '2':
        complete = (review['semantic_cross_record_check'] == 'PASS' and
                    all(item['decision'] == 'PASS' for item in records))
        require((review['decision'] == 'PASS') == complete,
                'Batch kararı kayıt ve semantik kontrolle uyuşmuyor')
    return review


def publish_review(root, identifier, incoming):
    """Install a v2 review while preserving the prior bytes under their digest."""
    path = review_path(root, identifier)
    from pipeline_common import manifest_path
    with locked(path):
        manifest = read_json(manifest_path(root, identifier))
        require(manifest['status'] in ('UNDER_REVIEW', 'REVISION_REQUIRED'), 'Review yazma durumu geçersiz')
        old = path.read_bytes() if path.exists() else None
        history = None
        if old is not None:
            from pipeline_common import digest_bytes
            digest = digest_bytes(old)
            history = Path(root) / 'data/review_history' / identifier / (digest + '.json')
            if history.exists():
                require(history.read_bytes() == old, 'Review history hash çakışması')
            require(incoming.get('previous_review') == {'path': str(history.relative_to(root)), 'sha256': digest},
                    'Önceki review kaynağı gerekli')
        elif incoming.get('previous_review') is not None:
            _source(root, incoming)
        require(incoming.get('schema_version') == '2', 'Yalnız review-v2 yayınlanabilir')
        if history is not None and not history.exists():
            history.parent.mkdir(parents=True, exist_ok=True)
            with history.open('xb') as handle:
                handle.write(old)
        validate_review(root, manifest, require_v2=True, candidate=incoming, allow_partial=True)
        atomic_json(path, incoming)
        return incoming
