"""Merge the raw search records into distinct records and count the values of the classification.
Usage:  python code/make_records.py   (Python 3.8 or later, standard library only)
Input:  data/records_raw.csv (1,191 records, one row per topic and work), data/references.bib (the 347 cited works)
Output: data/records.csv (distinct records), data/corpus_counts.json"""
import collections, csv, json, os, re
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = list(csv.DictReader(open(os.path.join(HERE, 'data', 'records_raw.csv'), encoding='utf-8')))
nt = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())


def nu(u):
    u = re.sub(r'^https?://(www\.)?', '', u.strip().lower()).split('#')[0].rstrip('/')
    return re.sub(r'(arxiv\.org/(abs|pdf)/[\w./-]*?\d)(v\d+)?(\.pdf)?$', r'\1', u).replace('arxiv.org/pdf', 'arxiv.org/abs')


# union of records that share a title and first author, an address, or an arXiv number
par = list(range(len(raw)))


def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x


seen = {}
for i, r in enumerate(raw):
    keys = [('t', nt(r['title']), re.split(r'[;,]| and ', r['authors'])[0].strip().lower()[-5:])]
    keys.append(('u', nu(r['url'])))
    if r['arxiv']: keys.append(('a', re.sub(r'v\d+$', '', r['arxiv'])))
    for k in keys:
        if k in seen: par[find(i)] = find(seen[k])
        else: seen[k] = i
groups = collections.defaultdict(list)
for i, r in enumerate(raw): groups[find(i)].append(r)
depth = {'full': 3, 'abstract': 2, 'snippet': 1}
out = []
for rs in groups.values():
    best = sorted(rs, key=lambda r: (r['topic'] == 'Surveys and history', -int(r['importance']), -depth[r['read']]))[0]
    out.append(dict(best, importance=max(r['importance'] for r in rs), read=max((r['read'] for r in rs), key=depth.get), topic='; '.join(sorted({r['topic'] for r in rs}))))
# two surveys and one manuscript that were found after the ten searches had been merged
base = dict(topic='Surveys and history', year='2026', arxiv='', kind='survey', limit='none', stance='neutral', read='abstract', importance='2')
out += [dict(base, title='A Survey of Self-Evolving Embodied Agents: On the Path to Real-World Physical Intelligence', authors='Xiangyu Dong; Zirong Zhang; et al.', month='11', venue='Preprints.org', url='https://doi.org/10.20944/preprints202611.0739.v1'),
        dict(base, title='Levels of Recursive Self-improvement for Operationalizing Progress on the Path to AGI', authors='Hongxuan Liu; Xiaoran Cai; et al.', month='', venue='SSRN', url='https://doi.org/10.2139/ssrn.7682579'),
        dict(base, title='An Upper Bound of 9/4 for the Matrix Multiplication Exponent', authors='OpenAI', month='10', venue='OpenAI mathematics manuscripts', url='https://github.com/openai/math/tree/main/preprints/Matrix-Multiplication-Nine-Fourths-October-2-2026', topic='Implemented systems', kind='theorem', limit='optimization', stance='counter', read='full', importance='3')]
# mark the records that are cited in the survey
bib = open(os.path.join(HERE, 'data', 'references.bib'), encoding='utf-8').read()
cited = set(re.findall(r'@\w+\{([^,]+),', bib))
arx, tit = {}, {}
for m in re.finditer(r'@\w+\{([^,]+),(.*?)\n\}', bib, re.S):
    for a in re.findall(r'(\d{4}\.\d{4,5})', m.group(2)): arx[a] = m.group(1)
    t = re.search(r'title\s*=\s*\{(.*?)\},?\n', m.group(2), re.S)
    n = re.search(r'author\s*=\s*\{(.*?)\},?\n', m.group(2), re.S).group(1).split(' and ')[0]
    n = n.split(',')[0] if ',' in n else n.split()[-1]   # surname of the first author separates different works with the same title
    if t: tit[nt(re.sub(r"\\['\"`^~a-z]+", '', t.group(1)))] = (m.group(1), nt(re.sub(r"\\['\"`^~a-z]+", '', n)))
for r in out:
    k, n = tit.get(nt(r['title']), ('', ''))
    r['key_in_survey'] = arx.get(re.sub(r'v\d+$', '', r['arxiv'])) or (k if n[-4:] in nt(r['authors']) else '')
out.sort(key=lambda r: (-int(r['year'] or 0), r['title'].lower()))
cols = ['title', 'authors', 'year', 'month', 'venue', 'arxiv', 'url', 'topic', 'kind', 'limit', 'stance', 'read', 'importance', 'key_in_survey']
with open(os.path.join(HERE, 'data', 'records.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, cols, lineterminator='\n'); w.writeheader(); w.writerows(out)
C = {k: dict(collections.Counter(r[k] for r in out).most_common()) for k in ('kind', 'limit', 'stance', 'read', 'year')}
C.update(raw=len(raw), distinct=len(out), cited_keys=len(cited), cited_found=len({r['key_in_survey'] for r in out if r['key_in_survey']}), per_topic=dict(collections.Counter(r['topic'] for r in raw)),
         limit_by_read={k: dict(collections.Counter(r['read'] for r in out if r['limit'] == k)) for k in C['limit']}, cited_by_read=dict(collections.Counter({r['key_in_survey']: r['read'] for r in sorted(out, key=lambda r: depth[r['read']]) if r['key_in_survey']}.values())))
with open(os.path.join(HERE, 'data', 'corpus_counts.json'), 'w', encoding='utf-8', newline='\n') as f: json.dump(C, f, indent=1); f.write('\n')
print('raw records %d, distinct records %d, cited works %d, cited works found in the records %d' % (C['raw'], C['distinct'], C['cited_keys'], C['cited_found']))
for k in ('read', 'kind', 'limit', 'stance'): print(k + ':', ', '.join('%s %d' % x for x in C[k].items()))
