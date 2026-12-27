"""Numerical checks of Propositions 2 to 5, of the construction in the proof of Proposition 1(b), of Eq. (4), and of the examples used in Appendix A.
Usage:  python code/check_propositions.py   (Python 3.8 or later, standard library only)
The numbers of propositions, equations, sections, and figures refer to the survey. README.md states the propositions."""
import math, random
bad = 0


def check(what, ok, note=''):
    global bad
    bad += not ok; print('ok  ' if ok else 'FAIL', what, note)


def integrate(f, a, b, n=20000):
    h = (b - a) / n; return h * sum(f(a + (i + .5) * h) for i in range(n))


close = lambda a, b, tol=1e-6: abs(a - b) <= tol
rng = random.Random(1)

# Eq. (4): every sample is fresh with probability a (binomial mixing), estimate of a Bernoulli mean p
def exact_risk(n, a, p, rounds):
    """Exact risk from the distribution of the count, without using the recursion."""
    pmf = lambda q: [math.comb(n, k) * q ** k * (1 - q) ** (n - k) for k in range(n + 1)]
    D = pmf(p)
    M = [pmf(a * p + (1 - a) * j / n) for j in range(n + 1)]
    for _ in range(rounds): D = [sum(D[j] * M[j][k] for j in range(n + 1)) for k in range(n + 1)]
    return sum(D[k] * (k / n - p) ** 2 for k in range(n + 1))


n, a, p = 12, .2, .3; R0 = p * (1 - p) / n
check('Eq. (4), exact chain against the formula', close(exact_risk(n, a, p, 80), R0 / (1 - (n - 1) / n * (1 - a) ** 2), 1e-9))
quota = lambda n, a: 1 / (1 - (1 - a) ** 2 + (1 - a) / n)     # exactly a*n fresh samples in every round
check('Eq. (4), a fixed quota changes the coefficient by a(1-a)/n', close((1 / quota(n, a)) - (1 - (n - 1) / n * (1 - a) ** 2), a * (1 - a) / n, 1e-12))
r, seq = R0, {}
for t in range(1, 200001):                                      # fixed share 1/2, n_t = ceil(ln(t+2))
    m = math.ceil(math.log(t + 2)); r = p * (1 - p) / m + (1 - 1 / m) * .25 * r
    if t in (2000, 20000, 200000): seq[t] = r * math.log(t)
check('growing samples: error of order 1/ln t if n_t grows like ln t', max(seq.values()) / min(seq.values()) < 1.2, str({k: round(v, 3) for k, v in seq.items()}))

# Proposition 1(b): the sequence that contradicts generation i(k) at place k is learned by no generation
def predict(g, bits):   # toy generations: majority vote over the last g bits, reversed for even g
    v = sum(bits[-g:]) * 2 > len(bits[-g:]); return int(v) if g % 2 else int(not v)
bits, errors = [], {}
for block in range(1, 41):
    for g in range(1, block + 1): bits.append(1 - predict(g, bits)); errors[g] = errors.get(g, 0) + 1
check('Prop. 1(b): in 40 blocks, generation g is contradicted 41 - g times', all(errors[g] == 41 - g for g in errors))

# Proposition 2: ROC curves given as functions T(F)
A = lambda ratio, pi: ratio * pi / (ratio * pi + 1 - pi)
F = [i / 20000 for i in range(1, 20001)]
T1 = lambda f: f + f * f * (1 - f)                              # slope 1 at the origin, larger ratio inside
star = max(T1(f) / f for f in F)
check('Prop. 2, example curve: limit 1/2, accuracy 5/9 at F = 1/2', close(A(1, .5), .5) and close(A(T1(.5) / .5, .5), 5 / 9) and close(star, 1.25))
check('Prop. 2, example curve: best of two is 13/24', close(.25 + .5 * integrate(T1, 0, 1), 13 / 24))
def best_of(T, dT, pi, N):
    """Accuracy of the best of N independent candidates; the best score is the smallest F."""
    return integrate(lambda f: N * pi * dT(f) * (1 - pi * T(f) - (1 - pi) * f) ** (N - 1), 0, min(1, 60 / N))
dT1 = lambda f: 1 + 2 * f - 3 * f * f
curves = [('non-concave', T1, dT1, 1.25), ('concave', lambda f: 1 - (1 - f) ** 6, lambda f: 6 * (1 - f) ** 5, 6.0)]
ok = all(best_of(T, dT, pi, N) <= A(L, pi) + 1e-6 for _, T, dT, L in curves for pi in (.05, .3, .5, .8) for N in (1, 2, 3, 5, 10, 50, 200))
check('Prop. 2: best of N stays below the bound with the largest ratio', ok)
check('Prop. 2: for a concave curve, the largest ratio is the slope at 0', close(max(curves[1][1](f) / f for f in F), 6, 1e-3))
check('Prop. 2: limit for many samples equals the limit of strict thresholds', close(best_of(curves[1][1], curves[1][2], .1, 3000), A(6, .1), 1e-3))

# Proposition 3
ok = True
for _ in range(20000):
    c, C, d, S = rng.uniform(.01, 2), rng.uniform(.1, 5), rng.uniform(.01, .5), rng.uniform(1, 500); L = rng.uniform(0, 30)
    odds = C * math.exp(-c * L) * S
    if odds >= (1 - d) / d: ok &= L <= math.log(C * S * d / (1 - d)) / c + 1e-9
check('Prop. 3: every size that meets the target lies below the bound', ok)

# Proposition 4 and the time to the ceiling, D = 12 ln 10 and lambda = 0.3 as in Fig. 7b
D, lam = 12 * math.log(10), .3
g = lambda u, r0: math.exp(lam * D * u) * (1 - u) ** (lam * D / r0)
for r0, time in ((3, 5.447), (1.2, 4.253)):
    U = [i / 100000 for i in range(100000)]; u = max(U, key=lambda x: g(x, r0))
    check('Prop. 4: peak at 1 - 1/r0 for r0 = %g, reached at finite time' % r0, close(u, 1 - 1 / r0, 2e-5) and close(integrate(lambda x: D / g(x, r0), 0, 1 - 1 / r0), time, 2e-3))
check('Prop. 4: the ceiling is approached only asymptotically in Fig. 7b', all(lam * D / r0 >= 1 for r0 in (3, 1.2, .7)), str([round(lam * D / r0, 2) for r0 in (3, 1.2, .7)]))

# Proposition 5: largest n allowed by the sum of the required improvements
def most(X, power, c=1.0):
    s = k = 0
    while True:
        k += 1; s += c * (k / X) ** .5 if power == 'general' else c * c * k / X
        if s > 1: return k - 1
for X in (50, 217.147, 5000, 1e6):
    check('Prop. 5: bounds for m/ln T = %g' % X, most(X, 'general') <= 1.5 ** (2 / 3) * X ** (1 / 3) and most(X, 'repair') <= (math.sqrt(1 + 8 * X) - 1) / 2, '%d and %d promotions at most' % (most(X, 'general'), most(X, 'repair')))
X = 1000 / math.log(100); check('Prop. 5: orders for m = 1000 and T = 100', round(X ** (1 / 3)) == 6 and round(X ** .5) == 15)

# Statements in the text
check('disagreement bounds the gain: |E[Y-X]| <= P(X != Y)', all(abs(sum(y - x for x, y in S)) <= sum(x != y for x, y in S) for S in ([(rng.random() < .5, rng.random() < .6) for _ in range(50)] for _ in range(2000))))
check('4.2 expected acceptances in 99 proposals', close(sum(1 / j for j in range(2, 101)), 4.187, 1e-3))
check('no failure in m tests: 95% bound of about 3/m', close(-math.log(.05), 2.9957, 1e-4))
q, L = .5, 10
def tries(checked):
    n = 0
    if checked:
        for _ in range(L):
            n += 1
            while rng.random() >= q: n += 1
        return n
    while True:
        n += 1
        if all(rng.random() < q for _ in range(L)): return n
check('blind sampling needs q^-L attempts, checked steps need L/q', abs(sum(tries(0) for _ in range(4000)) / 4000 / q ** -L - 1) < .06 and abs(sum(tries(1) for _ in range(4000)) / 4000 / (L / q) - 1) < .03)
Z = 1.0; from statistics import NormalDist; N01 = NormalDist(); gate = lambda N, B=1.0: N * N01.cdf(N01.inv_cdf(B / N) + Z)
check('bounded risk with normal scores one deviation apart: 87 of one million', 86 < gate(10 ** 6) < 88, '%.1f' % gate(10 ** 6))
summed = lambda N, ev: N * min(1, ev / N)                        # equal shares F = 1/N, two-verdict gate with ratio ev
check('bounded risk: evidence of 0.5 ln N lets the accepted share vanish, evidence of ln N keeps it at one', [round(summed(N, N ** .5) / N, 6) for N in (100, 10 ** 4, 10 ** 6)] == [.1, .01, .001] and all(summed(N, N) == N for N in (100, 10 ** 4, 10 ** 6)))
ok = True
for _ in range(5000):                                          # sum of T_k never exceeds the largest ratio if the F_k sum to one
    N = rng.randint(2, 60); w = [rng.random() for _ in range(N)]; F_ = [x / sum(w) for x in w]; R_ = [math.exp(rng.uniform(0, 6)) for _ in range(N)]
    ok &= sum(min(1, r * f) for r, f in zip(R_, F_)) <= max(R_) + 1e-9
check('bounded risk: summed acceptance rates stay below the largest evidence ratio', ok)
wide = lambda N, s: N * N01.cdf((N01.inv_cdf(1 / N) + 1) / s)    # beneficial scores with standard deviation s
check('bounded risk: with unequal variances the growth can follow a power', math.log(wide(1e12, 1.5) / wide(1e9, 1.5)) / math.log(1e3) > .4, '%.2f' % (math.log(wide(1e12, 1.5) / wide(1e9, 1.5)) / math.log(1e3)))
def pick(N):
    """Best of N for candidates correct with probability 1/2 and a verifier that accepts all correct and half of the wrong ones, ties broken at random."""
    return sum(math.comb(N, j) * .5 ** N * sum(math.comb(N - j, w) * .5 ** (N - j) * j / (j + w) for w in range(N - j + 1)) for j in range(1, N + 1))
check('Prop. 3 is an upper bound: with pi = 1/2 and ratio 2, accuracy rises with the number of samples toward 2/3', pick(1) == .5 and pick(1) < pick(2) < pick(3) < pick(20) < 2 / 3, str([round(pick(N), 4) for N in (1, 2, 3, 20)]))
kT = 1.380649e-23 * 300 * math.log(2); check('Landauer limit at 300 K, 10^12 operations per joule: 350 to 11 bits per operation for 6 to 7.5 orders', close(math.log10(1 / (350 * kT)) - 12, 6, .02) and close(math.log10(1 / (11 * kT)) - 12, 7.5, .02))
def accumulated(first, batch, rounds=100000):                    # variance of the mean of all data, relative to the first batch
    N, v = first, 1 / first
    for _ in range(rounds): N += batch; v += batch / N ** 2
    return v * first
check('accumulation: factor pi^2/6 for equal batches, more for smaller ones', close(accumulated(1000, 1000), math.pi ** 2 / 6, 1e-4) and 1.9 < accumulated(100, 10) < 2)
r = 1.0
for t in range(1, 16): last, r = r, .64 * r * (1 - 10.0 ** -t) + 10.0 ** -t
check('fresh share of 0.2: the error falls by the factor 0.64 per round at best, however fast the samples grow', close(r / last, .64, 1e-6))
def items(l, q):
    """Smallest number M of differing items such that winning a share q of them has p value at most exp(-l) under a fair coin (exact sums)."""
    def logp(M):
        k = math.ceil(q * M - 1e-9); t = math.comb(M, k); S = 0
        for i in range(k, M + 1):
            S += t; t = t * (M - i) // (i + 1)
        return math.log(S) - M * math.log(2)
    lo, hi = 1, 2
    while logp(hi) > -l: lo, hi = hi, 2 * hi
    while hi - lo > 1: m = (lo + hi) // 2; lo, hi = (m, hi) if logp(m) > -l else (lo, m)
    return hi
D = lambda q: math.log(2) + q * math.log(q) + ((1 - q) * math.log(1 - q) if q < 1 else 0)
check('items to certify an improvement: exact counts follow l / D(q)', all(abs(items(1500, q) * D(q) / 1500 - 1) < .01 for q in (.6, .75, .9, 1)), str([round(items(1500, q) * D(q) / 1500, 4) for q in (.6, .75, .9, 1)]))
check('items to certify an improvement: Eq. (8) is the limit for small gains, and 1/ln 2 = 1.44 holds for repairs only', close(D(.505) / (.01 ** 2 / 2), 1, 1e-3) and close(1 / D(1), 1.4427, 1e-3))
partial = lambda n: sum(1 / n(t) for t in range(10 ** 5, 10 ** 6))    # growth of the squared error between rounds 10^5 and 10^6
check('mean estimated anew without fresh data: linear growth of the samples is not sufficient, growth like t^1.5 is', partial(lambda t: t) > 2.3 and partial(lambda t: t ** 1.5) < .005)
def loop(floor, rounds=4000, n=20):                                   # Bernoulli model refitted to n of its own samples
    p = .5
    for _ in range(rounds): p = min(1 - floor, max(floor, sum(rng.random() < p for _ in range(n)) / n))
    return p
check('replacement: refitting the observed frequencies ends at one output, a floor on the probabilities prevents this', all(loop(0) in (0, 1) for _ in range(20)) and all(.25 <= loop(.25, 400) <= .75 for _ in range(20)))
strict = lambda k: .9 ** k / (.1 * .95 ** k + .9 * .1 ** k)              # some wrong answers pass more often (0.95) than correct ones (0.9)
check('repetition: with one rate per class the ratio grows, with a deceptive minority it falls below one in the end', strict(3) > strict(1) > 1 > strict(50) and all((.9 / .185) ** (k + 1) > (.9 / .185) ** k for k in range(1, 50)), '%.2f %.2f %.2f' % (strict(1), strict(3), strict(50)))
ratio = lambda n: n * (math.sinh(math.pi / n ** .5) / (math.pi / n ** .5) - 1)   # exponential distribution, mean of all accumulated data
check('accumulation: factor pi^2/6 for regular models only in the limit of many samples per round', ratio(10) > 1.7 and close(ratio(10 ** 5), math.pi ** 2 / 6, 1e-3), '%.3f %.3f' % (ratio(10), ratio(10 ** 5)))
v = 1.0
for _ in range(60): w = (1 + v) / (2 + v); v = w * w + (1 - w) ** 2 * (1 + v)
check('optimal long-run weight on real data for equal batches: reciprocal of the golden ratio', close(w, (5 ** .5 - 1) / 2, 1e-9))
bias, var = 1.0, 0.0
for _ in range(1000): var = (100 / 110) ** 2 * var + 100 / 110 ** 2; bias *= 100 / 110
check('replacement in linear regression: with regularization in every round the error stays bounded', (1 - bias) ** 2 + var < 1.06)
def kept(S):                                                          # least squares on all data, S = sum of squared inputs of each round
    total, e = S[0], 1 / S[0]
    for x in S[1:]: total += x; e += x / total ** 2
    return e * S[0]
check('accumulation in least squares: at most pi^2/6 with the same inputs in every round, 1.715 after 20 rounds if the inputs change', kept([64] * 5000) < math.pi ** 2 / 6 and close(kept([64] + [16] * 19), 1.715105, 1e-5))
check('replacement in least squares: proportional to the rounds with the same inputs, bounded if the inputs grow', close(sum(1 / 64 for _ in range(50)), 50 / 64, 1e-9) and sum(4.0 ** -k for k in range(50)) < 4 / 3 + 1e-9)
print('all checks passed' if not bad else '%d checks failed' % bad); raise SystemExit(bad > 0)
