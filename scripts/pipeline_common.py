"""Shared deterministic file and identity operations for the Sahtekar pipeline."""
from __future__ import annotations

from contextlib import contextmanager
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
LEVELS = ('easy', 'medium', 'hard')
STATES = ('PENDING', 'WORDS_GENERATED', 'HINTS_GENERATED', 'UNDER_REVIEW',
          'REVISION_REQUIRED', 'APPROVED', 'VALIDATED', 'MERGED')
SCHEMA_VERSION = '1'


class PipelineError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise PipelineError(message)


def identity(value):
    """Turkish locale casing after NFC; collapse whitespace for identity only."""
    require(isinstance(value, str), 'Metin bekleniyor')
    value = unicodedata.normalize('NFC', ' '.join(value.split()))
    return value.translate(str.maketrans({'I': 'ı', 'İ': 'i'})).lower()


def categories(root=ROOT):
    source = (Path(root) / 'REQUIREMENTS.md').read_text(encoding='utf-8')
    parts = source.split('## Kategoriler\n', 1)
    require(len(parts) == 2, 'REQUIREMENTS.md kategori bölümü yok')
    names = re.findall(r'^\d+\. (.+)$', parts[1].split('\n## ', 1)[0], re.M)
    require(len(names) == 30 and len(set(names)) == 30, 'Tam 30 benzersiz kategori gerekli')
    return names


def category_slug(category):
    return sha256(unicodedata.normalize('NFC', category).encode()).hexdigest()[:12]


def batch_id(category, difficulty, number):
    require(difficulty in LEVELS and isinstance(number, int) and number > 0, 'Geçersiz batch kimliği bileşeni')
    return f'c-{category_slug(category)}-{difficulty}-b{number:04d}'


def record_id(category, word):
    return sha256((identity(category) + '\0' + identity(word)).encode()).hexdigest()


def digest_bytes(data):
    return sha256(data).hexdigest()


def digest_file(path):
    return digest_bytes(Path(path).read_bytes())


def canonical_bytes(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')


def record_digest(record):
    return digest_bytes(canonical_bytes(record['runtime']))


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise PipelineError(f'{path}: JSON okunamadı: {exc}') from exc


def atomic_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent,
                                         prefix='.' + path.name + '.', delete=False) as handle:
            temp = Path(handle.name)
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


@contextmanager
def locked(path):
    """OS advisory lock released on crash; persistent lock file avoids unlink races."""
    lock = Path(str(path) + '.lock')
    lock.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(lock, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as exc:
        os.close(fd)
        raise PipelineError(f'{path}: kilit başka işlemde') from exc
    try:
        os.ftruncate(fd, 0)
        os.write(fd, str(os.getpid()).encode())
        os.fsync(fd)
        yield
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


def manifest_path(root, identifier):
    require(re.fullmatch(r'c-[a-f0-9]{12}-(easy|medium|hard)-b\d{4,}', identifier) is not None,
            'Geçersiz batch kimliği')
    return Path(root) / 'data/manifests' / (identifier + '.json')


def batch_path(root, identifier):
    manifest_path(root, identifier)
    return Path(root) / 'data/batches' / (identifier + '.json')


def review_path(root, identifier):
    manifest_path(root, identifier)
    return Path(root) / 'data/reviews' / (identifier + '.json')


def category_path(root, category):
    return Path(root) / 'data/categories' / (category_slug(category) + '.json')
