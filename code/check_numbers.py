"""Recompute the numbers that the survey derives itself and compare them with the printed values.
Usage:  python code/check_numbers.py   (Python 3.8 or later, standard library only)
Input:  data/records.csv and data/corpus_counts.json (written by make_records.py), data/reported_values.json, data/references.bib
Every line gives the section of the survey, the statement, and the recomputed value. A check passes if the
value lies in the range that rounds to the printed number."""
import csv, json, math, os, re
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(HERE, 'data', 'corpus_counts.json'), encoding='utf-8'))
P = json.load(open(os.path.join(HERE, 'data', 'reported_values.json'), encoding='utf-8'))['pooled']
bib = re.findall(r'@\w+\{([^,]+),', open(os.path.join(HERE, 'data', 'references.bib'), encoding='utf-8').read())
bad = 0


def check(section, statement, value, low, high):
    global bad
    ok = low <= value <= high; bad += not ok
    print('%s  %-11s %s  [%.4g]' % ('ok  ' if ok else 'FAIL', section, statement, value))


# Section 2.4 and Table C2: composition of the literature
r, c, Y, F = C['read'], C['cited_by_read'], {int(k): v for k, v in C['year'].items() if k}, C['limit']
REC = list(csv.DictReader(open(os.path.join(HERE, 'data', 'records.csv'), encoding='utf-8')))
share = lambda fam, test: 100 * sum(test(int(x['year'])) for x in REC if x['limit'] in fam) / sum(x['limit'] in fam for x in REC)
check('Sect. 2.4', '1,191 records before duplicates were merged', C['raw'], 1191, 1191)
check('Sect. 2.4', '949 distinct works', len(REC), 949, 949)
check('Sect. 2.4', '347 cited works, all of them in the reference list and in the records', C['cited_found'] if len(set(bib)) == len(bib) == C['cited_keys'] else 0, 347, 347)
check('Sect. 2.4', '156 works before 2020', sum(v for k, v in Y.items() if 0 < k < 2020), 156, 156)
check('Sect. 2.4', '34 works before 2000', sum(v for k, v in Y.items() if 0 < k < 2000), 34, 34)
check('Sect. 2.4', '611 works from 2025 and 2026', Y[2025] + Y[2026], 611, 611)
check('Sect. 2.4', 'almost two thirds of the works are from 2025 and 2026 (in percent)', 100 * (Y[2025] + Y[2026]) / len(REC), 63, 66.6)
check('Sect. 2.4', '187 works on evaluation and oversight', F['evaluation'], 187, 187)
check('Sect. 2.4', '175 works on feedback and optimization', F['feedback'] + F['optimization'], 175, 175)
check('Sect. 2.4', '52 works on computability and logic', F['computability'], 52, 52)
check('Sect. 2.4', '48 works on physics', F['physical'], 48, 48)
for name, fam in (('evaluation and oversight', ('evaluation',)), ('feedback and optimization', ('feedback', 'optimization'))):
    check('Sect. 2.4', 'more than half of the works on %s are from 2026 (in percent)' % name, share(fam, lambda y: y == 2026), 50.1, 100)
for name, fam in (('computability and logic', ('computability',)), ('physics', ('physical',))):
    check('Sect. 2.4', 'most works on %s are from before 2025 (in percent)' % name, share(fam, lambda y: y < 2025), 50.1, 100)
TABLE = {'kind': dict(empirical=266, theorem=240, position=108, survey=81, system=70, model=69, report=68, benchmark=40, book=7),
         'limit': dict(evaluation=187, compute=108, feedback=106, data=84, optimization=69, safety=65, architecture=61, social=60, none=59, computability=52, information=50, physical=48),
         'stance': dict(limit=476, neutral=262, counter=211)}
for k, row in TABLE.items():
    check('Table C2', 'values of the column %s agree with the table and add up to 949 works' % k, sum(row.values()) if row == C[k] else 0, 949, 949)
for k, n, m in (('full', 567, 347), ('abstract', 327, 0), ('snippet', 55, 0)):
    check('Data', '%d records and %d cited works with the value %s in the column read' % (n, m, k), r[k] if c.get(k, 0) == m else 0, n, n)

# Sections 4 to 7: information, feedback, and architecture
check('Sect. 4.4', 'about 20 bits after one million generations', math.log2(1e6), 19.5, 20.5)
check('Sect. 5.2', 'accumulated data: at most 1.645 times the error of the first generation', math.pi ** 2 / 6, 1.6445, 1.6455)
check('Sect. 5.3', 'best long-run weight on real data of 0.618, the reciprocal of the golden ratio', 2 / (1 + math.sqrt(5)), .6175, .6185)
check('Sect. 5.3', '1% of fresh data: about 50 times the error of a model trained once on n real samples', 1 / (1 - .99 ** 2), 49.5, 50.5)
check('Sect. 5.3', '1% of fresh data and 10,000 samples per round: equivalent to about 200 real samples', 1e4 * (1 - .9999 * .99 ** 2), 195, 205)
check('Sect. 6.1', 'self-correction that keeps 95% and repairs 20%: accuracy approaches 80%', 100 * .2 / (1 - .95 + .2), 79.5, 80.5)
A = lambda L, p: 100 * L * p / (L * p + 1 - p)
check('Sect. 6.2', 'evidence factor 100, half of the candidates correct: about 99% of the accepted answers are correct', A(100, .5), 98.5, 99.5)
check('Sect. 6.2', 'evidence factor 100, one in a thousand correct: about 9% of the accepted answers are correct', A(100, .001), 8.5, 9.5)
check('Sect. 6.6', '20 steps that succeed half of the time, only complete solutions checked: about a million attempts (in millions)', 2 ** 20 / 1e6, .95, 1.05)
check('Sect. 6.6', '20 steps that succeed half of the time, every step checked: about 40 attempts', 20 / .5, 40, 40)
check('Sect. 7.2', 'error rate of 1% per step: 100 steps succeed with a probability of 37%', 100 * .99 ** 100, 36.5, 37.5)

# Section 8: resources. Baselines for the end of 2026: 3e10 W for AI systems, 1e12 floating-point operations per joule
check('Sect. 8.2', 'growth peaks after 17% of the logarithmic distance for r0 = 1.2', 100 * (1 - 1 / 1.2), 16.5, 17.5)
check('Sect. 8.2', 'growth peaks after 67% of the logarithmic distance for r0 = 3', 100 * (1 - 1 / 3), 66.5, 67.5)
power, sun = math.log10(2e13 / 3e10), math.log10(1.7e17 / 3e10)     # world primary energy use, sunlight that reaches the Earth
check('Sect. 8.4', 'world energy use exceeds the power of AI systems by less than three orders of magnitude', power, 2.75, 2.85)
check('Sect. 8.4', 'this margin is used up after about nine yearly doublings', power / math.log10(2), 8.9, 9.9)
check('Sect. 8.4', 'CMOS and world energy use: about 5 orders of magnitude at the lower end', power + 2.3, 4.9, 5.3)
check('Sect. 8.4', 'CMOS and world energy use: about 6.5 orders of magnitude at the upper end', power + 3.7, 6.3, 6.7)
check('Sect. 8.4', 'the same with a software ceiling of 6 orders: about 11', power + 2.3 + 6, 10.8, 11.5)
check('Sect. 8.4', 'the same with a software ceiling of 16 orders: about 23', power + 3.7 + 16, 22, 23)
check('Sect. 8.4', 'Landauer limit, sunlight, and a software ceiling of 6 orders: about 19', sun + 6 + 6, 18.5, 19.5)
check('Sect. 8.4', 'Landauer limit, sunlight, and a software ceiling of 16 orders: about 30', sun + 7.5 + 16, 29.5, 30.5)

# Section 9: certification
m = lambda gain: 2 * .1 * math.log(1000) / gain ** 2                 # Eq. (8) with d = 0.1 and an error probability of 1/1000
check('Sect. 9.1', 'about 14,000 items certify a gain of one percentage point', m(.01), 13500, 14500)
check('Sect. 9.1', 'about 1.4 million items certify a gain of a tenth of a point', m(.001), 1.35e6, 1.45e6)
check('Sect. 9.1', 'a thousandfold larger test set raises the bound on promotions about tenfold', 1000 ** (1 / 3), 9.95, 10.05)

# Section 10: pooled gains of the meta-analysis
check('Sect. 10.1', 'three constant increments of about 0.23 in log odds would give 0.68 (computed from the rounded increment)', 3 * P['mean'][0], .67, .70)
for v, a in zip(P['mean'], (56, 57, 58, 59)):
    check('Sect. 10.1', 'a gain of %.2f in log odds raises an accuracy of 50%% to about %d%%' % (v, a), 100 / (1 + math.exp(-v)), a - .5, a + .5)
print('all checks passed' if not bad else '%d checks failed' % bad); raise SystemExit(bad > 0)
