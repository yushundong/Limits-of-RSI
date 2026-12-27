"""Draw the nine figures of the survey.
Usage:  python code/make_figures.py   (needs matplotlib and numpy, see requirements.txt)
Input:  data/reported_values.json, data/corpus_counts.json (written by make_records.py), data/references.bib
Output: figures/Fig1 to Fig9, each as PDF and PNG"""
import json, os, re
import numpy as np
import matplotlib as mpl
mpl.use('agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib import font_manager as fm
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(HERE, 'data', 'reported_values.json'), encoding='utf-8'))
C = json.load(open(os.path.join(HERE, 'data', 'corpus_counts.json'), encoding='utf-8'))
names = {f.name for f in fm.fontManager.ttflist}
FAM = next(n for n in ('Arial', 'Helvetica', 'TeX Gyre Heros', 'Liberation Sans', 'DejaVu Sans') if n in names)
NAVY, B, R, G, T = '#0B3161', '#1F5AA6', '#C4244E', '#C08A2B', '#008A8F'
INK, MUT, GRID = '#1D2733', '#5B6573', '#E3E8EE'
W = 372 / 72.27   # width of a figure in inches
mpl.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': [FAM], 'font.size': 7.5, 'axes.labelsize': 7.5, 'xtick.labelsize': 7, 'ytick.labelsize': 7, 'legend.fontsize': 7, 'legend.frameon': False,
    'legend.title_fontsize': 7, 'axes.edgecolor': '#9AA5B1', 'axes.linewidth': .7, 'axes.spines.top': False, 'axes.spines.right': False, 'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': MUT, 'ytick.color': MUT,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': .6, 'axes.axisbelow': True, 'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'lines.linewidth': 1.6, 'pdf.fonttype': 42, 'mathtext.fontset': 'custom',
    'mathtext.rm': FAM, 'mathtext.it': FAM + ':italic', 'mathtext.bf': FAM + ':bold'})
dot = dict(marker='o', ms=4.8, mec='white', mew=.9)
DASH = (0, (4, 2.5))


def save(f, n):
    p = os.path.join(HERE, 'figures', f'Fig{n}'); os.makedirs(os.path.dirname(p), exist_ok=True)
    f.savefig(p + '.pdf', metadata={'CreationDate': None}); f.savefig(p + '.png', dpi=240, facecolor='white'); plt.close(f)


def panel(ax, l, dx=-22, dy=4):
    ax.annotate(l, (0, 1), (dx, dy), xycoords='axes fraction', textcoords='offset points', fontsize=9, fontweight='bold', va='bottom', ha='left')


def canvas(h):
    """Full-width canvas whose data units are points of the printed page."""
    f = plt.figure(figsize=(W, h / 72.27), dpi=720); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 372); ax.set_ylim(0, h); ax.axis('off'); return f, ax


def width(ax, s, **k):
    t = ax.text(0, 0, s, **k); b = t.get_window_extent(ax.figure.canvas.get_renderer()); t.remove(); return b.width / ax.figure.dpi * 72.27


def wrap(ax, s, w, **k):
    L = ['']
    for x in s.split(' '):
        c = (L[-1] + ' ' + x).strip()
        if width(ax, c.replace('~', ' '), **k) <= w or not L[-1]: L[-1] = c
        else: L.append(x)
    return [l.replace('~', ' ') for l in L]


def rbox(ax, x, y, w, h, fc='white', ec='none', lw=.7, r=2.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw))


# author-year labels are built from the reference list; the letters separate works with the same authors and year
BIB = open(os.path.join(HERE, 'data', 'references.bib'), encoding='utf-8').read()
LETTER = {'lu2026relative': 'a', 'li2026information': 'b', 'lu2026verification': 'b', 'sun2026which': 'a'}


def lab(key):
    e = re.search(r'@\w+\{' + re.escape(key) + r',(.*?)\n\}', BIB, re.S).group(1)
    a = [x.strip() for x in re.search(r'author\s*=\s*\{(.*?)\},?\n', e, re.S).group(1).split(' and ')]
    y = re.search(r'year\s*=\s*\{?(\d{4})', e).group(1) + LETTER.get(key, '')
    last = lambda n: re.sub(r'[{}]', '', n.split(',')[0] if ',' in n else n.split(' ')[-1])
    s = last(a[0]) if len(a) == 1 else f'{last(a[0])} and {last(a[1])}' if len(a) == 2 and a[1] != 'others' else last(a[0]) + ' et al.'
    return (s + ' ' + y).replace(' ', '~')


def ladder():
    f, ax = canvas(218); S = lambda x: 'Sect. ' + x
    rows = [('Nothing', 'fixed point of its own judgment', '6', '#E9EFF6', 236), ('+ Scaffold', 'best level of the frozen weights', '7', '#D3DFEC', 246), ('+ Weights', 'starting data or verifier knowledge', '5', '#B4C8DF', 257),
            ('+ Reliable verifier', 'residual verifier error, search cost', '6', '#8DABCD', 268), ('+ Environment', 'flow of fresh information', '5', '#5F87B5', 279), ('+ Compute and effort', 'best software for the given hardware', '8', '#3D669A', 290),
            ('+ Hardware and energy', 'power supply, energy per operation', '8', '#214A7D', 300), ('Everything', 'computability, information, task, physics', '4, 5, 7, 8', NAVY, 310)]
    ty = ['conditional'] * 6 + ['conditional', 'fundamental']
    for i, (a, b, s, c, w) in enumerate(rows):
        y = 27 + i * 21; tc = 'white' if i > 3 else NAVY
        rbox(ax, 16, y, w, 18, fc=c); ax.text(22, y + 8.6, a, color=tc, fontweight='bold', va='center', fontsize=7.5); ax.text(10 + w, y + 8.6, b, color=tc, va='center', ha='right', fontsize=7.5)
        ax.text(332, y + 8.6, s, color=MUT, va='center', fontsize=7.5)
    rbox(ax, 16, 3, 310, 18, fc='#F9E6EA'); ax.text(22, 11.6, 'At every step', color=R, fontweight='bold', va='center'); ax.text(320, 11.6, 'what can be confirmed, and what stays under control', va='center', ha='right', color=NAVY); ax.text(332, 11.6, '4, 9', color=MUT, va='center')
    ax.text(22, 202, 'What the loop may change', color=R, fontweight='bold', va='center'); ax.text(320, 202, 'Where it then stops', color=R, fontweight='bold', va='center', ha='right'); ax.text(332, 202, 'Section', color=R, fontweight='bold', va='center')
    ax.annotate('', (9, 192), (9, 27), arrowprops=dict(arrowstyle='-|>', color=R, lw=1)); ax.text(3.5, 109, 'stopping point can move outward', rotation=90, color=R, va='center', ha='center', fontsize=7)
    save(f, 1)


def timeline():
    f, ax = canvas(202); K = {'p': MUT, 'g': G, 'i': B, 'y': R}
    E = [('1965', 'Good', 'p', 'Machines design better machines'), ('1985', 'Solomonoff', 'g', 'Growth equation reaches infinity in finite time'), ('1993', 'Vinge', 'p', 'Progress flattens if design is not automated'), ('2007', 'Hall', 'p', 'Less general systems stop below a threshold'),
         ('2010', 'Mahoney', 'i', 'Closed programs gain at most logarithmic information'), ('2010', 'Sandberg', 'y', 'Speed of light bounds growth in any region'), ('2010', 'Chalmers', 'p', 'Obstacles exist, and returns may diminish'), ('2012', 'Hutter', 'i', 'Formal intelligence has an upper bound'),
         ('2015', 'Yampolskiy', 'p', 'Taxonomy of limits before LLMs'), ('2024', 'Schaul', 'i', 'Closed systems can master aligned tasks'), ('2025', 'Davidson, Houlden', 'g', 'Strength of research feedback is estimated'), ('2026', 'Ord', 'y', 'No divergence if generations take a minimum time')]
    y0 = 111; ax.annotate('', (371, y0), (0, y0), arrowprops=dict(arrowstyle='-|>', color='#B9C3CE', lw=2, mutation_scale=11)); w, h = 56, 55
    for i, (yr, n, k, t) in enumerate(E):
        x = 30.5 + i * 28.1; up = i % 2 == 0; s = 1 if up else -1; c = K[k]
        ax.plot([x, x], [y0, y0 + s * 24], color=c, lw=.8); ax.plot(x, y0, 'o', color=c, ms=5); ax.text(x, y0 - s * 11, yr, ha='center', va='center', color='white', fontsize=7, fontweight='bold', bbox=dict(boxstyle='round,pad=.22', fc=c, ec='none'))
        yb = y0 + 24 if up else y0 - 24 - h; rbox(ax, x - w / 2 + 1, yb, w - 2, h, ec=c)
        L = wrap(ax, n, w - 7, fontsize=7, fontweight='bold')
        yy = yb + h - 5
        for l in L: ax.text(x - w / 2 + 4, yy, l, fontsize=7, fontweight='bold', va='top'); yy -= 8.6
        for l in wrap(ax, t, w - 7, fontsize=7): ax.text(x - w / 2 + 4, yy, l, fontsize=7, va='top'); yy -= 8.4
    x = 6
    for k, l in (('p', 'Philosophical argument'), ('g', 'Growth and returns'), ('i', 'Information and computability'), ('y', 'Physics and time')):
        ax.plot(x, 9, 'o', color=K[k], ms=4.5); ax.text(x + 5, 8.6, l, va='center', fontsize=7); x += width(ax, l, fontsize=7) + 19
    save(f, 2)


def corpus():
    f = plt.figure(figsize=(W, 2.2)); a = f.add_axes([.085, .31, .39, .61]); b = f.add_axes([.765, .17, .225, .75])
    Y = {int(k): v for k, v in C['year'].items() if k and k != '0'}; bins = [('Before 2000', 0, 1999), ('2000–2009', 2000, 2009), ('2010–2019', 2010, 2019)] + [(str(y), y, y) for y in range(2020, 2027)]; v = [sum(n for y, n in Y.items() if l <= y <= h) for _, l, h in bins]
    y = np.arange(len(v)); a.bar(y, v, width=.7, color=[('#9FB4CC' if i < 3 else B) for i in y]); a.set_xticks(y); a.set_xticklabels([x[0] for x in bins], rotation=90); a.grid(axis='x', visible=False); a.set_ylabel('Works', labelpad=2); a.set_ylim(0, 460)
    for i, n in enumerate(v): a.text(i, n + 7, n, ha='center', fontsize=6.6)
    panel(a, 'a')
    fam = [('Evaluation and oversight', ('evaluation',)), ('Feedback and optimization', ('feedback', 'optimization')), ('Information and data', ('data', 'information')), ('Compute and economics', ('compute',)), ('Safety and control', ('safety',)), ('Architecture and task', ('architecture',)), ('Social and human', ('social',)), ('Computability and logic', ('computability',)), ('Physics', ('physical',)), ('Several or none', ('none',))]
    y = np.arange(len(fam))[::-1]; v = np.array([sum(C['limit'].get(k, 0) for k in ks) for _, ks in fam]); b.barh(y, v, height=.68, color=[(B if ks != ('none',) else '#9FB4CC') for _, ks in fam])
    for i, n in zip(y, v): b.text(n + 4, i, int(n), va='center', fontsize=6.6)
    b.set_yticks(y); b.set_yticklabels([x[0] for x in fam], color=INK); b.grid(axis='y', visible=False); b.set_xlim(0, 228); b.set_xticks([0, 100, 200]); b.set_ylim(-.6, len(fam) - .4); b.set_xlabel('Works')
    panel(b, 'b', -100); assert v.sum() == sum(C['year'].values()) == C['distinct']; save(f, 3)


def taxonomy():
    X = [('Formal limits', '4', NAVY, [('Computability class', 'Stays inside the initial class, and no general procedure recognizes the arrival', 'lu2026relative putnam1965trial'), ('Universal certification', 'If every case is decided, some improvements are missed or some errors accepted', 'moser2026self mezquita2026algorithmic'), ('Descriptive complexity', 'Grows at most logarithmically in closed deterministic loops', 'mahoney2010model legg2006there')]),
         ('Information limits', '5', B, [('Conservation of information', 'Ends at the initial plus the incoming information', 'zenil2026shannon li2026information'), ('Closed self-training', 'Ends at the starting data or the knowledge of the verifier', 'shumailov2023curse yi2025escaping bakshi2026collapse'), ('Flow of fresh information', 'Error tends to zero if samples grow and the fresh share does not shrink to zero', 'gerstgrasser2024collapse kanabar2025non'), ('Supply of human text', 'Slows down pretraining, after which experiments matter', 'villalobos2022will')]),
         ('Feedback limits', '6', R, [('Systematic verifier error', 'Ends at an accuracy set by the evidence of the verifier', 'dorner2025roc gao2022scaling'), ('Coverage and search', 'Solvable size grows with the logarithm of compute under blind sampling', 'huang2024self yue2025reinforcement'), ('Evaluators that improve', 'Endpoint unresolved', 'iacob2026red lu2026verification')]),
         ('Architecture and task', '7', T, [('Frozen weights', 'Ends at the best level reachable by scaffolds', 'bobadillasuarez2026audit'), ('Expressiveness', 'Bounded per pass, removed by reasoning steps and tools', 'merrill2023parallelism merrill2023expressive'), ('Optimum of the task', 'Cannot exceed a perfect solution or a noise floor', 'schaeffer2007checkers')]),
         ('Resource limits', '8', '#A87418', [('Supply and economics', 'Slows growth through memory, power, and funding', 'sevilla2024can somala2026introducing'), ('Software efficiency', 'Ends at the best software for the given hardware', 'davidson2025quick erdil2025gate'), ('Physics', 'Ends at the available energy, and resources grow at most cubically', 'lloyd2000ultimate sandberg2010overview')]),
         ('Oversight limits', '9', MUT, [('Statistical certification', 'Finitely many certified promotions per fixed test set', 'dwork2015generalization sun2026which'), ('Bounded total risk', 'Accepted share of beneficial changes tends to zero for fixed, overlapping scores', 'scrivens2026information'), ('Range of instruments', 'Measured progress saturates before real progress', 'akhtar2026benchmarks'), ('Weaker overseers', 'Success is predicted to fall as the capability gap grows', 'engels2025scaling')])]
    H = 500; f, ax = canvas(H); x1, w1, x2, w2, x3 = 22, 50, 79, 82, 166; w3 = 372 - x3 - 1; lh = 8.1; gap = 2.6; big = 6
    sp = width(ax, 'a b', fontsize=7) - width(ax, 'ab', fontsize=7)

    def flow(t, keys, w):
        """Running text followed by the works in grey, as lines of (word, is_reference, width)."""
        words = [(x, 0) for x in (t + '.').split(' ')] + [(x.replace('~', ' '), 1) for x in '; '.join(lab(k) for k in keys.split()).split(' ')]; L = [[]]; n = 0
        for x, r in words:
            u = width(ax, x, fontsize=7)
            if n + u > w and L[-1]: L.append([]); n = 0
            L[-1].append((x, r, u)); n += u + sp
        return L
    blocks = []
    for fam in X:
        it = []
        for n, t, keys in fam[3]:
            L = flow(t, keys, w3 - 9); N = wrap(ax, n, w2 - 8, fontsize=7, fontweight='bold'); it.append((N, L, max(len(L), len(N)) * lh + 4.5))
        blocks.append((fam, it, sum(q[2] for q in it) + gap * (len(it) - 1)))
    tot = sum(b[2] for b in blocks) + big * (len(blocks) - 1); H = tot + 2; f.set_size_inches(W, H / 72.27); ax.set_ylim(0, H); y = H - 1; mids = []
    assert H <= 500, H
    for fam, it, h in blocks:
        ym = y - h / 2; mids.append(ym); hb = 34; rbox(ax, x1, ym - hb / 2, w1, hb, fc=fam[2])
        for j, l in enumerate(wrap(ax, fam[0], w1 - 6, fontsize=7.6, fontweight='bold') + ['(Sect. ' + fam[1] + ')']): ax.text(x1 + w1 / 2, ym + 9.2 - j * 9.6, l, color='white', fontweight='bold' if j < 9 and '(' not in l else 'normal', ha='center', va='center', fontsize=7.4)
        for N, L, hh in it:
            yc = y - hh / 2; rbox(ax, x2, y - hh, w2, hh, ec=fam[2], lw=.9); rbox(ax, x3, y - hh, w3, hh, fc='#F2F5F9')
            for j, l in enumerate(N): ax.text(x2 + 4, yc + (len(N) - 1) * lh / 2 - j * lh, l, fontsize=7, fontweight='bold', va='center')
            for j, l in enumerate(L):
                xx = x3 + 4.5
                for word, ref, u in l: ax.text(xx, yc + (len(L) - 1) * lh / 2 - j * lh, word, fontsize=7, va='center_baseline', color=B if ref else INK); xx += u + sp
            m = (x1 + w1 + x2) / 2; ax.plot([x1 + w1, m, m, x2], [ym, ym, yc, yc], color='#9AA5B1', lw=.7, zorder=0); ax.plot([x2 + w2, x3], [yc, yc], color='#9AA5B1', lw=.7, zorder=0); y -= hh + gap
        y += gap - big
    c = (mids[0] + mids[-1]) / 2; rbox(ax, 1, c - 62, 15, 124, fc=NAVY); ax.text(8.7, c, 'Limits of self-improvement', rotation=90, color='white', fontweight='bold', ha='center', va='center', fontsize=8)
    for m in mids: ax.plot([16, 20, 20, x1], [c, c, m, m], color='#9AA5B1', lw=.7, zorder=0)
    save(f, 4)


def info():
    f, (a, b) = plt.subplots(1, 2, figsize=(W, 2.2)); f.subplots_adjust(.085, .185, .99, .92, wspace=.27)
    al = np.logspace(-4, 0, 400)
    for n, c in ((200, B), (2000, T), (2000000, R)): a.loglog(al, 1 / (1 - (n - 1) / n * (1 - al) ** 2), color=c, label=f'{n:,}')
    a.loglog(al, 1 / (2 * al), color=MUT, lw=1, ls=DASH, label=r'$1/(2\alpha)$'); a.legend(loc='upper right', title=r'Samples per round, $n$', handlelength=1.5, borderaxespad=0, labelspacing=.3); a.set_ylim(.8, 1.6e4); a.set_xlim(1e-4, 1)
    a.set_xlabel(r'Share of fresh data per round, $\alpha$'); a.set_ylabel(r'Long-run error, $R_\infty/R_0$', labelpad=2); panel(a, 'a')
    for k, c, x, y, t in (('R-Zero', R, 5.0, 50.4, 'R-Zero, self-generated labels'), ('ATRI', G, 9.3, 38.9, 'Vanilla loop (Wang et al.)'), ('GRSP', B, 10.5, 60.4, 'GRSP, self-play signal')):
        b.plot(*D['rounds'][k], color=c, **dot); b.text(x, y, t, fontsize=7, va='center')
    b.set_xlim(-.7, 24); b.set_ylim(25, 70); b.set_xlabel('Self-improvement round'); b.set_ylabel('Reported accuracy (%)', labelpad=2); panel(b, 'b'); save(f, 5)


def feedback():
    f, (a, b) = plt.subplots(1, 2, figsize=(W, 2.3), gridspec_kw=dict(width_ratios=[1.05, 1])); f.subplots_adjust(.085, .185, .995, .92, wspace=.25)
    L = np.logspace(0, 5, 400)
    for p, c in ((.5, B), (.1, T), (.01, G), (.001, R)): a.semilogx(L, 100 * L * p / (L * p + 1 - p), color=c, label=f'{p:g}'); a.plot(100, 1e4 * p / (100 * p + 1 - p), color=INK, marker='o', ms=3.6, mec='white', mew=.6, zorder=5)
    a.legend(loc='lower right', title=r'Initial accuracy $\pi$', handlelength=1.4, borderaxespad=.1, labelspacing=.3); a.axvline(100, color=MUT, lw=.8, ls=DASH); a.set_xlim(1, 1e5); a.set_ylim(0, 103)
    a.set_xlabel(r'Evidence factor of the verifier, $\Lambda$'); a.set_ylabel(r'Limiting accuracy, $A_\infty$ (%)', labelpad=2); panel(a, 'a')
    c, s = D['selection']['covered'], D['selection']['selected']
    for i in range(3):
        b.plot([i, i], [s[i], c[i]], color='#C9D5E3', lw=5, solid_capstyle='round', zorder=1); b.plot(i, c[i], color=B, marker='o', ms=6.2, mec='white', mew=.9); b.plot(i, s[i], color=R, marker='s', ms=5.8, mec='white', mew=.9)
        b.text(i + .13, c[i], f'{c[i]:.1f}', va='center', fontsize=7); b.text(i + .13, s[i], f'{s[i]:.1f}' if i else '≈41', va='center', fontsize=7)
    b.plot([], [], color=B, marker='o', ls='', label='At least one candidate correct'); b.plot([], [], color=R, marker='s', ls='', label='Selected answer correct'); b.legend(loc='upper right', handletextpad=.2, borderaxespad=0, labelspacing=.3)
    b.set_xticks(range(3)); b.set_xticklabels(['MATH,\n10,000 samples', 'AppWorld,\nround 1', 'AppWorld,\nround 10'], color=INK); b.set_xlim(-.55, 2.6); b.set_ylim(0, 128); b.set_yticks(range(0, 101, 25)); b.grid(axis='x', visible=False); b.set_ylabel('Share of problems (%)', labelpad=2); panel(b, 'b'); save(f, 6)


def trajectory(r0, ceiling, lam=.3, H=12, tmax=60, dt=.002):
    """x: progress in orders of magnitude; g: growth rate relative to its initial value; time in units of 1/g0"""
    x, g, t, X, TT = 0., 1., 0., [0.], [0.]
    while t < tmax and x < H * (.995 if ceiling else 1):
        r = r0 * (1 - x / H) if ceiling else r0; h = min(dt, .004 / g); g *= np.exp(lam * (1 - 1 / max(r, 1e-3)) * g * h); x += g * h / np.log(10); t += h; X.append(x); TT.append(t)
    return np.array(TT), np.array(X)


def resource():
    f, (a, b, c) = plt.subplots(1, 3, figsize=(W, 2.35), gridspec_kw=dict(width_ratios=[.86, 1, 1.3])); f.subplots_adjust(.07, .18, .995, .925, wspace=.27)
    t = np.linspace(0, 10, 20000)
    for k, col, l in ((.12, R, r'$\kappa>0$'), (0, G, r'$\kappa=0$'), (-.3, B, r'$\kappa<0$')):
        z = 1 - k * t; a.plot(t, (t if k == 0 else np.where(z > 1e-3, -np.log(np.where(z > 1e-3, z, 1)) / k, np.nan)) / np.log(10), color=col, label=l)
    a.legend(loc='upper left', handlelength=1.2, borderaxespad=.1, labelspacing=.25); a.set_xlim(0, 10); a.set_ylim(0, 12.4); a.set_yticks(range(0, 13, 3)); a.set_xlabel(r'Time (units of $1/g_0$)'); a.set_ylabel('Gain (orders of magnitude)', labelpad=2); panel(a, 'a', -20)
    for r0, col in ((3.0, R), (1.2, G), (.7, B)):
        T1, X1 = trajectory(r0, True); T2, X2 = trajectory(r0, False); b.plot(T1, X1, color=col, label=r'$r_0=%g$' % r0); b.plot(T2, X2, color=col, lw=1, ls=DASH)
        if r0 > 1: i = np.argmin(abs(X1 - 12 * (1 - 1 / r0))); b.plot(T1[i], X1[i], color=col, **dot)
    b.axhline(12, color=MUT, lw=.8); b.text(39.5, 12.2, 'software ceiling', fontsize=7, ha='right', color=MUT); b.legend(loc='lower right', handlelength=1.2, borderaxespad=.1, labelspacing=.3); b.set_xlim(0, 40); b.set_ylim(0, 13.6); b.set_yticks(range(0, 13, 3)); b.set_xlabel(r'Time (units of $1/g_0$)'); panel(b, 'b', -14)
    y = np.arange(5)[::-1]
    for i, (n, lo, hi, k) in enumerate(D['distances']):
        col = R if k == 'power' else B; c.barh(y[i], lo, height=.46, color=col)
        if hi > lo: c.barh(y[i], hi - lo, left=lo + .06, height=.46, color=col, alpha=.35)
        c.text(hi + .35, y[i], f'{lo:g}' if hi == lo else f'{lo:g}–{hi:g}', va='center', fontsize=7); c.text(0, y[i] + .29, n, fontsize=7, va='bottom')
    c.barh(9, 0, color=R, label='power'); c.barh(9, 0, color=B, label='efficiency'); c.legend(loc='upper right', handlelength=.9, handleheight=.8, handletextpad=.5, borderaxespad=0); c.set_ylim(-.5, 4.95); c.set_xlim(0, 18.8); c.set_yticks([]); c.grid(axis='y', visible=False); c.set_xlabel('Distance (orders of magnitude)'); panel(c, 'c', -8); save(f, 7)


def oversight():
    f, (a, b, c) = plt.subplots(1, 3, figsize=(W, 2.25), gridspec_kw=dict(width_ratios=[1.12, .9, 1.05])); f.subplots_adjust(.075, .19, .99, .92, wspace=.47)
    m = np.logspace(2, 6, 200); a.loglog(m, (m / 100) ** (1 / 2), color=B, label='only repairs'); a.loglog(m, (m / 100) ** (1 / 3), color=R, label='fixed disagreement')
    a.legend(loc='upper left', handlelength=1.3, borderaxespad=.1, labelspacing=.3); a.set_ylim(.8, 500); a.set_xlim(100, 1e6); a.set_xlabel('Items in the fixed test set, $m$'); a.set_ylabel('Bound relative to $m=100$', labelpad=2); panel(a, 'a', -20)
    v = D['accepted_changes']; b.bar([0, 1], v, width=.5, color=[R, B]); b.set_yscale('log'); b.set_ylim(1, 1e7); b.set_xticks([0, 1]); b.set_xticklabels(['Classifier\ngate', 'Verifier\ngate'], color=INK); b.set_xlim(-.6, 1.75); b.grid(axis='x', visible=False)
    for i, l in enumerate(('≈87', '≈500,000')): b.text(i, v[i] * 1.4, l, ha='center', fontsize=7)
    b.set_ylabel('Summed acceptance rate', labelpad=2); panel(b, 'b', -24)
    N = list(D['oversight']); v = [D['oversight'][n] for n in N]; y = np.arange(4)[::-1]; c.barh(y, v, height=.5, color=[G] + [B] * 3)
    for i in range(4): c.text(v[i] + 1.4, y[i], f'{v[i]:.1f}', va='center', fontsize=7)
    c.plot([50, 50], [2.62, 3.38], color=INK, lw=1.2); c.annotate('chance level', (50, 2.62), (48, 2.12), fontsize=7, ha='center', va='center', color=MUT, arrowprops=dict(arrowstyle='-', color=MUT, lw=.6)); c.set_yticks(y); c.set_yticklabels([n.replace(' ', '\n') for n in N], color=INK); c.set_xlim(0, 72); c.grid(axis='y', visible=False); c.set_xlabel('Predicted success (%)'); panel(c, 'c', -36); save(f, 8)


def evidence():
    f, (a, b) = plt.subplots(1, 2, figsize=(W, 2.2), gridspec_kw=dict(width_ratios=[1, 1.02])); f.subplots_adjust(.085, .185, .99, .92, wspace=.55)
    m, lo, hi = (np.array(D['pooled'][k]) for k in ('mean', 'low', 'high')); a.plot([1, 2, 3], np.array([1, 2, 3]) * .227, color=MUT, lw=1.1, ls=DASH); a.text(2.3, .625, 'constant\nincrements', fontsize=7, ha='right', va='center', color=MUT)
    a.errorbar([1, 2, 3, 4], m, yerr=[m - lo, hi - m], color=B, ecolor=B, elinewidth=1.1, capsize=2.2, **dot); a.set_xticks([1, 2, 3, 4]); a.set_xticklabels(['1', '2', '3', '4+']); a.set_xlim(.6, 4.4); a.set_ylim(0, .75); a.set_xlabel('Round'); a.set_ylabel('Cumulative gain (log odds)', labelpad=2); panel(a, 'a')
    y = [3, 2, 1, 0]; V = D['omega']; b.axvline(V[2][1], color=MUT, lw=.9, ls=DASH, zorder=1)
    for i, (n, v) in enumerate(V):
        b.plot(v, y[i], color=[B, B, MUT, R][i], marker='D' if i == 2 else 'o', ms=5 if i == 2 else 6, mec='white', mew=.9)
        if i < 2: b.text(v + .004, y[i] + .2, f'{v}', va='bottom', ha='right', fontsize=7)
        else: b.text(v + .007, y[i], f'{v}', va='center', fontsize=7)
    b.set_yticks(y); b.set_yticklabels(['Before\noptimization', 'After AI-assisted\noptimization', 'Barrier of\nthe method', 'After a change\nof method'], color=INK); b.set_xlim(2.235, 2.39); b.set_ylim(-.5, 3.6); b.set_xticks([2.25, 2.30, 2.35]); b.grid(axis='y', visible=False); b.set_xlabel(r'Matrix multiplication exponent, $\omega$'); panel(b, 'b', -66); save(f, 9)


if __name__ == '__main__':
    for g in (ladder, timeline, corpus, taxonomy, info, feedback, resource, oversight, evidence): g()
