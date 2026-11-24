"""Convert saved concordances into stable passage records; no meaning classification."""
import hashlib
import html
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

RUN = Path(__file__).resolve().parent.parent / 'private' / '2026-11-24-first-pass'
plan = json.loads((RUN / 'run-plan.json').read_text())
for candidate in plan['candidates']:
    key = candidate['id']
    source = RUN / 'raw' / ('sample-' + key + '.json')
    if not source.exists():
        continue
    raw = json.loads(source.read_text())
    data = raw['response']
    if data.get('error') or raw['status'] != 200:
        raise ValueError('Failed sample ' + key)
    rows = []
    for number, line in enumerate(data.get('Lines', []), 1):
        parts = [''.join(s.get('str', '') for s in line.get(p, [])
                         if s.get('class') != 'attr') for p in ['Left', 'Kwic', 'Right']]
        text = html.unescape(re.sub(r'</?p>', '', ''.join(parts))).strip()
        refs = line.get('Refs', [])
        urls = [s[4:] for s in refs if s.startswith('URL=')]
        url = urls[0] if urls else None
        rows.append({
            'id': f'{key}-{number:02d}', 'candidate': key,
            'language': candidate['language'], 'expression': candidate['expression'],
            'text': text, 'match': html.unescape(parts[1]).strip(),
            'token': line.get('toknum'), 'refs': refs, 'url': url,
            'domain': urlsplit(url).netloc.lower() if url else None,
            'text_sha256': hashlib.sha256(text.encode()).hexdigest(),
            'raw_response_sha256': raw['response_sha256'],
        })
    if len(rows) > 30:
        raise ValueError('Unexpected sample length')
    dest = RUN / ('passages-' + key + '.json')
    rendered = json.dumps(rows, ensure_ascii=False, indent=2) + '\n'
    if dest.exists() and dest.read_text() != rendered:
        raise ValueError('Would change saved normalised passages')
    dest.write_text(rendered)
    print(key, 'passages', len(rows), 'domains', len({r['domain'] for r in rows}),
          'unique_documents', len({r['url'] for r in rows}),
          'unique_texts', len({r['text_sha256'] for r in rows}))
