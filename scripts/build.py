"""Build the offline Sahtekar HTML from preserved text sources."""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata

from pipeline_common import PipelineError, canonical_bytes, digest_bytes, identity, read_json, record_id
from validate_dataset import canonical_approvals, validate

ROOT = Path(__file__).resolve().parents[1]
LEVELS = ('easy', 'medium', 'hard')

class BuildError(Exception):
    pass

def check(ok, message):
    if not ok:
        raise BuildError(message)

def key(value):
    return unicodedata.normalize('NFC', value.strip()).replace('I', 'ı').replace('İ', 'i').casefold()

def lines(name, root=None):
    path = (ROOT if root is None else Path(root)) / 'data' / name
    return enumerate(path.read_text(encoding='utf-8').splitlines(), 1)

def hints(raw, where):
    values = [part.strip() for part in raw.split(',')]
    check(all(values), f'{where}: boş ipucu')
    return values

def load_dataset(root=None):
    root = ROOT if root is None else Path(root)
    db, seen, category, level = {}, set(), None, 0
    for number, line in lines('curated.txt', root):
        where = f'curated.txt:{number}'
        if not line.strip():
            continue
        if line.startswith('# '):
            category = line[2:].strip()
            check(bool(category) and category not in db, f'{where}: boş veya tekrarlı kategori')
            db[category], level = [], 0
            continue
        check(category is not None, f'{where}: kategori eksik')
        if line == '--':
            level += 1
            check(level < 3, f'{where}: fazla zorluk ayıracı')
            continue
        parts = line.split('|')
        check(len(parts) == 2, f'{where}: kelime|ipucu biçimi bekleniyor')
        word, raw = parts
        check(bool(word) and word == word.strip(), f'{where}: geçersiz kelime')
        identity = key(word)
        check(identity not in seen, f'{where}: tekrarlı kelime {word}')
        values = hints(raw, where)
        check(len(values) == 6, f'{where}: 6 ipucu bekleniyor')
        hint_keys = [key(value) for value in values]
        check(len(set(hint_keys)) == 6 and identity not in hint_keys, f'{where}: tekrarlı veya kelimeyle aynı ipucu')
        seen.add(identity)
        db[category].append({'word':word, 'category':category, 'difficulty':LEVELS[level],
                             'hints':dict(zip(LEVELS, (values[:2], values[2:4], values[4:])) )})
    requirements = (root / 'REQUIREMENTS.md').read_text(encoding='utf-8')
    category_section = requirements.split('## Kategoriler\n', 1)
    check(len(category_section) == 2, 'REQUIREMENTS.md kategori bölümü bulunamadı')
    category_lines = category_section[1].split('\n## ', 1)[0]
    expected_categories = re.findall(r'^\d+\. (.+)$', category_lines, re.MULTILINE)
    check(len(expected_categories) == 30, 'REQUIREMENTS.md içinde 30 kategori bekleniyor')
    check(list(db) == expected_categories,
          'Kategori adları veya sırası REQUIREMENTS.md ile eşleşmiyor: '
          f'beklenen={expected_categories}, bulunan={list(db)}')
    lookup = {record['word']: record for rows in db.values() for record in rows}
    augmented = set()
    for filename, replace in (('extra.txt', True), ('third.txt', False)):
        for number, line in lines(filename, root):
            where = f'{filename}:{number}'
            parts = line.split('|')
            check(len(parts) == 4, f'{where}: kelime ve 3 ipucu grubu bekleniyor')
            word = parts[0]
            check(word in lookup, f'{where}: bilinmeyen kelime {word}')
            check(word not in augmented, f'{where}: tekrar eklenen kelime {word}')
            record = lookup[word]
            for difficulty, raw in zip(LEVELS, parts[1:]):
                values = hints(raw, where)
                check(len(values) == (9 if replace else 1), f'{where}: yanlış {difficulty} ipucu sayısı')
                record['hints'][difficulty] = values if replace else record['hints'][difficulty] + values
            augmented.add(word)
            flat = [key(hint) for group in record['hints'].values() for hint in group]
            check(len(flat) == len(set(flat)) and key(word) not in flat, f'{where}: tekrarlı veya cevap ipucu')
            check(all(len(record['hints'][difficulty]) == (9 if replace else 3) for difficulty in LEVELS),
                  f'{where}: yanlış ipucu dağılımı')
    for category, rows in db.items():
        counts = Counter(record['difficulty'] for record in rows)
        check(len(set(counts.get(difficulty, 0) for difficulty in LEVELS)) == 1,
              f'{category}: dengesiz kelime zorluğu')
    return db

def totals(db):
    rows = [record for group in db.values() for record in group]
    return len(db), len(rows), sum(len(hints) for record in rows for hints in record['hints'].values())

def production_gate(db):
    check(totals(db) == (30, 9000, 243000), f'production veri hedefi karşılanmadı: {totals(db)}')
    for category, rows in db.items():
        levels = Counter(record['difficulty'] for record in rows)
        check(len(rows) == 300 and all(levels[difficulty] == 100 for difficulty in LEVELS),
              f'{category}: 300 kelime ve 100/100/100 gerekli')
        for record in rows:
            check(all(len(record['hints'][difficulty]) == 9 for difficulty in LEVELS),
                  f"{record['word']}: 9/9/9 ipucu gerekli")


def with_canonical(legacy):
    """Canonical PASS records take priority only when overlap is byte-equivalent."""
    db = {category: list(rows) for category, rows in legacy.items()}
    approvals = canonical_approvals(ROOT)
    existing = {identity(item['word']): (category, item) for category, rows in db.items() for item in rows}
    for path in sorted((ROOT / 'data/categories').glob('*.json')):
        records = read_json(path)
        check(isinstance(records, list), f'{path}: liste bekleniyor')
        for dev in records:
            record = dev['runtime']
            category = record['category']
            check(category in db, f'{path}: kategori bilinmiyor')
            normalized = identity(record['word'])
            if normalized in existing:
                old_category, old = existing[normalized]
                check(old_category == category and old == record,
                      f'{path}: legacy/kanonik kelime çakışması {record["word"]}')
                db[category] = [record if identity(item['word']) == normalized else item for item in db[category]]
            else:
                db[category].append(record)
            existing[normalized] = category, record
    return db, approvals

def build_html(db):
    template = (ROOT / 'src/index.html').read_text(encoding='utf-8')
    css = (ROOT / 'src/style.css').read_text(encoding='utf-8')
    game = (ROOT / 'src/game.js').read_text(encoding='utf-8')
    payload = json.dumps(db, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    script = f'window.SAHTEKAR_DATA={payload};\n{game}'
    try:
        result = subprocess.run(['node', '--check'], input=script, text=True, capture_output=True)
    except OSError as exc:
        raise BuildError(f'Node.js syntax kontrolü çalışmadı: {exc}') from exc
    check(result.returncode == 0, f'JavaScript syntax hatası: {result.stderr.strip()}')
    css_ref, js_ref = '<link rel="stylesheet" href="style.css">', '<script src="game.js"></script>'
    check(template.count(css_ref) == 1 and template.count(js_ref) == 1, 'HTML kaynak referansları geçersiz')
    check('</style' not in css.lower() and '</script' not in script.lower(), 'Gömülü kaynak kapanış etiketi içeriyor')
    output = template.replace(css_ref, f'<style>\n{css}</style>').replace(js_ref, f'<script>\n{script}</script>')
    check('src="' not in output and 'href="' not in output, 'Nihai HTML harici kaynak içeriyor')
    return output

def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', newline='\n', dir=path.parent,
                                         prefix=f'.{path.name}.', suffix='.tmp', delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('development', 'production'), default='development')
    args = parser.parse_args()
    try:
        legacy = load_dataset()
        db, approvals = with_canonical(legacy)
        legacy_hashes = {record_id(category, item['word']): digest_bytes(canonical_bytes(item))
                         for category, rows in legacy.items() for item in rows}
        report = validate(db, root=ROOT, mode='strict' if args.mode == 'production' else 'partial',
                          canonical_records=approvals, legacy_records=legacy_hashes)
        check(report['ok'], 'Veri doğrulama başarısız: ' + '; '.join(report['errors'][:3]))
        if args.mode == 'production':
            production_gate(db)
        output = build_html(db)
        data_output = json.dumps(db, ensure_ascii=False, indent=2)
        data_path = ROOT / 'data/words.json'
        if not data_path.exists() or data_path.read_text(encoding='utf-8') != data_output:
            atomic_write(data_path, data_output)
        output_path = ROOT / 'dist/sahtekar.html'
        atomic_write(output_path, output)
        output_bytes = output.encode('utf-8')
        print(f'{args.mode} build: {totals(db)} kategori/kelime/ipucu; '
              f'{len(output_bytes)} byte; SHA-256 {hashlib.sha256(output_bytes).hexdigest()}')
        return 0
    except (BuildError, PipelineError, OSError, UnicodeError, KeyError, TypeError, ValueError) as exc:
        print(f'Build başarısız: {exc}', file=sys.stderr)
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
