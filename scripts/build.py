from pathlib import Path
import json, collections, unicodedata
root=Path(__file__).resolve().parents[1]
levels=['easy','medium','hard']
db={}; seen=set(); level=0
for line in (root/'data/curated.txt').read_text().splitlines():
    if not line.strip(): continue
    if line.startswith('# '):
        cat=line[2:]; assert cat not in db; db[cat]=[]; level=0
    elif line=='--': level+=1
    else:
        word, raw=line.split('|'); hints=[x.strip() for x in raw.split(',')]; key=unicodedata.normalize('NFC',word).casefold()
        assert key not in seen, word; seen.add(key)
        assert len(hints)==6 and len(set(x.casefold() for x in hints))==6 and all(hints), word
        assert key not in [x.casefold() for x in hints], word
        db[cat].append(dict(word=word,category=cat,difficulty=levels[level],hints=dict(zip(levels,[hints[:2],hints[2:4],hints[4:]]))))
assert len(db)==30
for filename, full in [('extra.txt',True),('third.txt',False)]:
    lookup={r['word']:r for rows in db.values() for r in rows}
    for line in (root/'data'/filename).read_text().splitlines():
        word,*parts=line.split('|'); r=lookup[word]
        for level, part in zip(levels,parts):
            vals=[v.strip() for v in part.split(',')]
            r['hints'][level]=vals if full else r['hints'][level]+vals
        flat=[v.casefold() for a in r['hints'].values() for v in a]
        assert len(flat)==len(set(flat)), (word,flat)
        assert all(len(r['hints'][l])==(9 if full else 3) for l in levels),word

for cat, rows in db.items():
    counts=collections.Counter(x['difficulty'] for x in rows)
    assert len(counts)==3 and len(set(counts.values()))==1, (cat,counts)
    print(cat,dict(counts))
(root/'data/words.json').write_text(json.dumps(db,ensure_ascii=False,indent=2))
source=(root/'src/index.html').read_text()
source=source.replace('/* DATASET */',json.dumps(db,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
(root/'dist/sahtekar.html').write_text(source)
print(f'{len(seen)} words, {sum(len(a) for rows in db.values() for r in rows for a in r['hints'].values())} hints; target: 9000 words')
