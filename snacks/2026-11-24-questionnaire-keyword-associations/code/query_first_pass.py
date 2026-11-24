"""Small read-only Sketch Engine collector. Credentials are runtime-only.

Raw responses belong in the ignored private run folder. This code retrieves exact
queries and structural metadata; every semantic judgement is made separately.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = Path(__file__).resolve().parent.parent
RUN = HERE / 'private' / '2026-11-24-first-pass'


def request(endpoint, parameters, output):
    output = Path(output)
    if output.exists():
        raise RuntimeError('Refusing to replace an existing response: ' + output.name)
    url = 'https://api.sketchengine.eu/bonito/run.cgi/' + endpoint
    url += '?' + urllib.parse.urlencode(parameters, doseq=True)
    start = dt.datetime.now(dt.timezone.utc).isoformat()
    begin = time.monotonic()
    req = urllib.request.Request(url, headers={
        'Authorization': 'Bearer ' + os.environ['SKETCH_ENGINE_API_KEY'],
        'Accept': 'application/json',
    })
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            data = response.read()
            status = response.status
        payload = json.loads(data)
    except urllib.error.HTTPError as error:
        status = error.code
        data = error.read()
        try:
            payload = json.loads(data)
        except (ValueError, UnicodeError):
            payload = {'error': 'HTTP response was not JSON', 'bytes': len(data)}
    except (TimeoutError, urllib.error.URLError) as error:
        status = None
        # Do not serialise request headers or credentials with a network error.
        payload = {'error': type(error).__name__, 'message': 'Network request failed'}
        data = json.dumps(payload).encode()
    record = {
        'start_utc': start,
        'elapsed_seconds': round(time.monotonic() - begin, 3),
        'endpoint': endpoint,
        'parameters': parameters,
        'status': status,
        'response_sha256': hashlib.sha256(data).hexdigest(),
        'response': payload,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        'file': output.name, 'status': status,
        'error': payload.get('error'), 'concsize': payload.get('concsize'),
        'lines': len(payload.get('Lines', [])), 'keys': list(payload)[:12],
    }, ensure_ascii=False))
    return payload


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['probe', 'sample', 'samples', 'sketch', 'collocations', 'profiles'])
    parser.add_argument('--candidate', default='cs-noun')
    args = parser.parse_args()
    plan = json.loads((RUN / 'run-plan.json').read_text())
    candidate = next(c for c in plan['candidates'] if c['id'] == args.candidate)
    common = {'corpname': candidate['corpus'], 'format': 'json'}
    if args.mode == 'profiles':
        for item in plan['candidates']:
            noun = item['id'].endswith('-noun')
            endpoint = 'wsketch' if noun else 'collx'
            filename = ('sketch-' if noun else 'collocations-') + item['id'] + '.json'
            if (RUN / 'raw' / filename).exists():
                continue
            parameters = {'corpname': item['corpus'], 'format': 'json'}
            if noun:
                parameters.update(lemma=item['expression'], lpos='-n', maxitems='20')
            else:
                parameters.update(q='q' + item['cql'], cattr='lemma', cfromw='-5',
                                  ctow='5', cminfreq='3', cminbgr='3', cmaxitems='20')
            request(endpoint, parameters, RUN / 'raw' / filename)
            time.sleep(1.1)
    elif args.mode == 'samples':
        for item in plan['candidates']:
            request('view', {'corpname': item['corpus'], 'format': 'json',
                            'q': ['q' + item['cql'], 'r30'], 'pagesize': '30',
                            'viewmode': 'sen', 'refs': 'doc.url', 'attrs': 'word'},
                    RUN / 'raw' / ('sample-' + item['id'] + '.json'))
            time.sleep(1.1)
    elif args.mode == 'probe':
        request('view', {**common, 'q': 'q' + candidate['cql'],
                        'pagesize': '3', 'viewmode': 'sen', 'refs': 'doc.url',
                        'attrs': 'word'}, RUN / 'raw' / ('probe-view-' + candidate['id'] + '.json'))
    elif args.mode == 'sample':
        request('view', {**common, 'q': ['q' + candidate['cql'], 'r30'],
                        'pagesize': '30', 'viewmode': 'sen', 'refs': 'doc.url',
                        'attrs': 'word'}, RUN / 'raw' / ('sample-' + candidate['id'] + '.json'))
    elif args.mode == 'sketch':
        if not candidate['id'].endswith('-noun'):
            raise ValueError('Word sketches here are for the questionnaire nouns only')
        request('wsketch', {**common, 'lemma': candidate['expression'], 'lpos': '-n',
                           'maxitems': '20'}, RUN / 'raw' / ('sketch-' + candidate['id'] + '.json'))
    else:
        request('collx', {**common, 'q': 'q' + candidate['cql'], 'cattr': 'lemma', 'cfromw': '-5',
                         'ctow': '5', 'cminfreq': '3', 'cminbgr': '3',
                         'cmaxitems': '20'}, RUN / 'raw' / ('collocations-' + candidate['id'] + '.json'))


if __name__ == '__main__':
    main()
