"""Check saved evidence joins and build a text-free supplementary profile table."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / 'private' / '2026-11-24-first-pass'
plan = json.loads((RUN / 'run-plan.json').read_text())
readings = list(csv.DictReader((RUN / 'readings.tsv').open(), delimiter='\t'))
assert len(readings) == 240
assert len({r['id'] for r in readings}) == 240
assert all(r['confidence'] in ['high', 'medium', 'low'] and r['reading'] for r in readings)
stats = []
passage_ids = set()
for candidate in plan['candidates']:
    key = candidate['id']
    raw = json.loads((RUN / 'raw' / ('sample-' + key + '.json')).read_text())
    rows = json.loads((RUN / ('passages-' + key + '.json')).read_text())
    assert raw['status'] == 200 and not raw['response'].get('error')
    assert len(rows) == len(raw['response']['Lines']) == 30
    for row in rows:
        assert row['raw_response_sha256'] == raw['response_sha256']
        assert hashlib.sha256(row['text'].encode()).hexdigest() == row['text_sha256']
        assert row['token'] is not None and row['url']
        assert row['id'] not in passage_ids
        passage_ids.add(row['id'])
    stats.append({'candidate': key, 'passages': len(rows),
                  'domains': len({r['domain'] for r in rows}),
                  'document_urls': len({r['url'] for r in rows}),
                  'unique_texts': len({r['text_sha256'] for r in rows})})
assert passage_ids == {r['id'] for r in readings}
(RUN / 'sample-checks.json').write_text(json.dumps(stats, indent=2) + '\n')

profiles = []
def relations(groups):
    for group in groups:
        words = group.get('Words', [])
        for word in words:
            if 'word' in word:
                yield group['name'], word
        yield from relations([w for w in words if 'Words' in w])

for file in sorted((RUN / 'raw').glob('sketch-*.json')):
    raw = json.loads(file.read_text())
    assert raw['status'] == 200 and not raw['response'].get('error')
    for relation, word in relations(raw['response']['Gramrels']):
        profiles.append({'candidate': file.stem.replace('sketch-', ''),
                         'kind': 'word-sketch', 'relation': relation, 'lemma': word['word'],
                         'cooccurrences': word['count'], 'score': word['score'],
                         'source': file.name, 'response_sha256': raw['response_sha256']})
for file in sorted((RUN / 'raw').glob('collocations-*.json')):
    raw = json.loads(file.read_text())
    if raw['status'] != 200 or raw['response'].get('error'):
        continue
    for word in raw['response']['Items']:
        profiles.append({'candidate': file.stem.replace('collocations-', ''),
                         'kind': 'window', 'relation': '-5 to +5 tokens', 'lemma': word['str'],
                         'cooccurrences': word['freq'],
                         'score': next(s['s'] for s in word['Stats'] if s['n'] == 'd'),
                         'source': file.name, 'response_sha256': raw['response_sha256']})
with (RUN / 'profile-associations.csv').open('w') as stream:
    writer = csv.DictWriter(stream, fieldnames=list(profiles[0]))
    writer.writeheader()
    writer.writerows(profiles)
print(json.dumps({'passages': len(passage_ids), 'manual_readings': len(readings),
                  'sample_checks': stats, 'profile_rows': len(profiles)}, indent=2))
