"""Statistics for the perception bench: Wilson intervals, binomial maximum-likelihood logistic fits, bootstrap CIs,
and a model-free (isotonic) half-point estimator for degradation sweeps.

The success curve the simulator uses (assistant/sim/perception.py) is
    p(x) = 1 / (1 + exp(-(x - x50) / w))                      ("logistic2", x = cap height px or px per module)
The bench also fits a ceiling, because a decoder that systematically confuses some glyphs never reaches 1:
    p(x) = pmax / (1 + exp(-(x - x50) / w))                   ("logistic3")
x_q (the x at an absolute success rate q) is x50 + w ln(q / (pmax - q)); it does not exist when pmax <= q.
Fits are binomial maximum likelihood on per-point counts. CIs are percentile bootstraps: each point's count is
resampled Binomial(n, k/n) (the nonparametric bootstrap of independent Bernoulli outcomes), the model is refitted,
and the 2.5 / 97.5 percentiles of each quantity are reported.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import optimize, stats

Z95 = 1.959963984540054
W_MIN, W_MAX = 0.02, 50.0


def wilson(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (0.0 if k == 0 else max(0.0, c - h), 1.0 if k == n else min(1.0, c + h))


def _sig(t):
    return 0.5 * (1 + np.tanh(0.5 * t))   # overflow-free logistic


def logistic(x, x50, w, pmax=1.0, decreasing=False):
    x = np.asarray(x, float)
    t = (x - x50) / w
    return pmax * _sig(-t if decreasing else t)


def _nll(p, k, n):
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return -np.sum(k * np.log(p) + (n - k) * np.log(1 - p))


def deviance(p, k, n) -> float:
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    k, n = np.asarray(k, float), np.asarray(n, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(k > 0, k * np.log(k / (n * p)), 0.0)
        b = np.where(n - k > 0, (n - k) * np.log((n - k) / (n * (1 - p))), 0.0)
    return float(2 * np.sum(a + b))


def x_at(q: float, x50: float, w: float, pmax: float = 1.0, decreasing: bool = False):
    """x where the curve equals q (absolute); None if the curve never reaches q."""
    if not (0 < q < pmax):
        return None
    t = math.log(q / (pmax - q))
    return x50 - w * t if decreasing else x50 + w * t


def fit_logistic(x, k, n, plateau: bool = False, decreasing: bool = False, init=None) -> dict:
    """Binomial ML fit of logistic2 (plateau=False, pmax = 1) or logistic3 (plateau=True, pmax free).

    decreasing=True fits p = pmax / (1 + exp((x - x50) / w)) (a degradation sweep: x50 is where the rate falls to
    half of its ceiling pmax). Returns params, NLL, deviance and the deviance goodness-of-fit p-value.
    """
    x, k, n = (np.asarray(v, float) for v in (x, k, n))
    lo, hi = x.min(), x.max()
    span = max(hi - lo, 1e-6)

    def unpack(th):
        x50, lw = th[0], th[1]
        pm = _sig(th[2]) if plateau else 1.0
        return x50, math.exp(lw), pm

    def f(th):
        x50, w, pm = unpack(th)
        return _nll(logistic(x, x50, w, pm, decreasing), k, n)

    bounds = [(lo - 2 * span, hi + 2 * span), (math.log(W_MIN), math.log(W_MAX))]
    if plateau:
        bounds.append((-3.0, 12.0))
    starts = []
    if init is not None:
        # bootstrap refit: warm start from the point estimate, plus one data-driven start as a guard
        starts.append(np.asarray(init, float))
    r = k / np.maximum(n, 1)
    pm0 = min(max(r.max(), 0.05), 0.999)
    # empirical crossing of half the ceiling
    order = np.argsort(x)
    xs, rs = x[order], r[order]
    cross = xs[np.argmin(np.abs(rs - pm0 / 2))]
    grid = [(cross, span / 20)] if init is not None else \
        [(cross, span / 20), (cross, span / 6), ((lo + hi) / 2, span / 20), ((lo + hi) / 2, span / 6)]
    for x50, w in grid:
        th = [x50, math.log(max(w, W_MIN))]
        if plateau:
            th.append(math.log(pm0 / (1 - pm0)))
        starts.append(np.array(th))
    best = None
    for s in starts:
        s = np.array([min(max(v, b[0]), b[1]) for v, b in zip(s, bounds)])
        res = optimize.minimize(f, s, method="L-BFGS-B", bounds=bounds)
        if best is None or res.fun < best.fun:
            best = res
    x50, w, pm = unpack(best.x)
    p = logistic(x, x50, w, pm, decreasing)
    dev = deviance(p, k, n)
    df = len(x) - (3 if plateau else 2)
    return {"x50": x50, "w": w, "pmax": pm, "nll": float(best.fun), "deviance": dev, "df": df,
            "gof_p": float(stats.chi2.sf(dev, df)) if df > 0 else None, "theta": best.x.tolist(),
            "decreasing": decreasing, "plateau": plateau}


def _pct(vals, finite_only=False):
    a = np.asarray([np.inf if v is None else v for v in vals], float)
    if finite_only:
        a = a[np.isfinite(a)]
    if a.size == 0:
        return None
    lo, hi = np.percentile(a, [2.5, 97.5], method="nearest")
    return [None if not np.isfinite(lo) else float(lo), None if not np.isfinite(hi) else float(hi)]


def bootstrap_logistic(x, k, n, plateau=False, decreasing=False, B=500, seed=0, qs=(0.5, 0.9, 0.99)) -> dict:
    """Point estimate + percentile bootstrap CIs for x50, w, pmax and the x at absolute rates qs.

    A None upper CI bound means that in > 2.5 % of the resamples the curve never reached that rate (or the
    estimate ran off the tested range): the honest statement is "not reached".
    """
    x, k, n = (np.asarray(v, float) for v in (x, k, n))
    est = fit_logistic(x, k, n, plateau, decreasing)
    rng = np.random.default_rng(seed)
    p_hat = k / np.maximum(n, 1)
    draws = {"x50": [], "w": [], "pmax": []} | {f"x{q}": [] for q in qs}
    for _ in range(B):
        kb = rng.binomial(n.astype(int), p_hat)
        fb = fit_logistic(x, kb, n, plateau, decreasing, init=est["theta"])
        draws["x50"].append(fb["x50"])
        draws["w"].append(fb["w"])
        draws["pmax"].append(fb["pmax"])
        for q in qs:
            draws[f"x{q}"].append(x_at(q, fb["x50"], fb["w"], fb["pmax"], decreasing))
    out = {"model": "logistic3" if plateau else "logistic2", "decreasing": decreasing, "B": B,
           "deviance": est["deviance"], "df": est["df"], "gof_p": est["gof_p"]}
    for name in ("x50", "w", "pmax"):
        out[name] = {"v": float(est[name]), "ci95": _pct(draws[name])}
    for q in qs:
        v = x_at(q, est["x50"], est["w"], est["pmax"], decreasing)
        d = draws[f"x{q}"]
        reached = float(np.mean([e is not None for e in d]))
        ci = _pct(d)
        if ci is not None and decreasing:
            # for a decreasing curve "not reached" is the low side
            a = np.asarray([-np.inf if e is None else e for e in d], float)
            lo, hi = np.percentile(a, [2.5, 97.5], method="nearest")
            ci = [None if not np.isfinite(lo) else float(lo), None if not np.isfinite(hi) else float(hi)]
        out[f"x{q}"] = {"v": None if v is None else float(v), "ci95": ci, "share_of_resamples_reached": reached}
    # flag x_q that lie outside the tested range (extrapolation)
    for q in qs:
        v = out[f"x{q}"]["v"]
        out[f"x{q}"]["extrapolated"] = bool(v is not None and not (x.min() <= v <= x.max()))
    return out


# --------------------------------------------------------------------------------------------------- model-free
def _isotonic_decreasing(r, w):
    """Weighted pool-adjacent-violators for a non-increasing sequence."""
    blocks = [[ri, wi, 1] for ri, wi in zip(r, w)]
    out = []
    for b in blocks:
        out.append(b)
        while len(out) > 1 and out[-2][0] < out[-1][0]:
            r2, w2, c2 = out.pop()
            r1, w1, c1 = out.pop()
            ww = w1 + w2
            out.append([(r1 * w1 + r2 * w2) / ww if ww > 0 else (r1 + r2) / 2, ww, c1 + c2])
    res = []
    for r_, _, c in out:
        res += [r_] * c
    return np.array(res)


def half_point(x, k, n, frac=0.5):
    """x (ordered by increasing severity) where the isotonic (non-increasing) rate first falls to frac x baseline.

    Baseline = the isotonic rate at the first (mildest) level. Linear interpolation between levels. None if the
    rate never falls that far within the tested range.
    """
    x, k, n = (np.asarray(v, float) for v in (x, k, n))
    r = _isotonic_decreasing(k / np.maximum(n, 1), n)
    base = r[0]
    if base <= 0:
        return None
    tgt = frac * base
    for i in range(1, len(x)):
        if r[i] <= tgt:
            if r[i - 1] == r[i]:
                return float(x[i])
            return float(x[i - 1] + (r[i - 1] - tgt) / (r[i - 1] - r[i]) * (x[i] - x[i - 1]))
    return None


def crossing_bracket(x, k, n, frac=0.5):
    """The two tested levels between which the isotonic rate crosses frac x baseline (None if it does not).

    When the rate jumps from near baseline to near zero between two adjacent levels, the interpolated crossing and
    its bootstrap CI are set by the grid, not by the data: the bracket is then the honest statement.
    """
    x, k, n = (np.asarray(v, float) for v in (x, k, n))
    r = _isotonic_decreasing(k / np.maximum(n, 1), n)
    if r[0] <= 0:
        return None
    for i in range(1, len(x)):
        if r[i] <= frac * r[0]:
            return [float(x[i - 1]), float(x[i])]
    return None


def bootstrap_half_point(x, k, n, frac=0.5, B=1000, seed=0) -> dict:
    x, k, n = (np.asarray(v, float) for v in (x, k, n))
    v = half_point(x, k, n, frac)
    rng = np.random.default_rng(seed)
    p = k / np.maximum(n, 1)
    d = [half_point(x, rng.binomial(n.astype(int), p), n, frac) for _ in range(B)]
    a = np.asarray([np.inf if e is None else e for e in d], float)
    lo, hi = np.percentile(a, [2.5, 97.5], method="nearest")
    return {"v": v, "ci95": [None if not np.isfinite(lo) else float(lo), None if not np.isfinite(hi) else float(hi)],
            "frac_of_baseline": frac, "share_of_resamples_reached": float(np.mean(np.isfinite(a))),
            "max_tested": float(x.max()), "bracket": crossing_bracket(x, k, n, frac)}


# --------------------------------------------------------------------------------------------------- blur models
def equiv_factor(blur, scale):
    """Equivalent size factor of a blur `blur` px under scale parameter `scale`: 1 / sqrt(1 + (blur/scale)^2)."""
    return 1.0 / np.sqrt(1.0 + (np.asarray(blur, float) / scale) ** 2)


def fit_equiv_size(h, blur, k, n, clean: dict, relative: bool, B=500, seed=0) -> dict:
    """Fit p(h, blur) = Pclean(h * f) with f = 1/sqrt(1 + (blur/s)^2).

    relative=False: s = s0 px (a blur of fixed pixel size costs the same fraction of size at every h; this is what
    a constant `defocus_px_factor` assumes). relative=True: s = c * h (the blur matters only as a share of the
    character height). Pclean is the clean-curve logistic3 {x50, w, pmax} from the main sweep.
    Returns the scale parameter with a bootstrap CI and the NLL / deviance for comparing the two forms.
    """
    h, blur, k, n = (np.asarray(v, float) for v in (h, blur, k, n))
    x50, w, pm = clean["x50"], clean["w"], clean["pmax"]

    def pred(s):
        sc = s * h if relative else s
        return logistic(h * equiv_factor(blur, sc), x50, w, pm)

    def fit(kk):
        res = optimize.minimize_scalar(lambda ls: _nll(pred(math.exp(ls)), kk, n),
                                       bounds=(math.log(1e-3), math.log(100.0)), method="bounded")
        return math.exp(res.x), float(res.fun)

    s, nll = fit(k)
    p = pred(s)
    rng = np.random.default_rng(seed)
    ph = k / np.maximum(n, 1)
    bs = [fit(rng.binomial(n.astype(int), ph))[0] for _ in range(B)]
    dev = deviance(p, k, n)
    return {"form": "s = c * h (relative)" if relative else "s = s0 px (absolute)",
            "scale": {"v": s, "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]},
            "nll": nll, "deviance": dev, "df": len(h) - 1, "gof_p": float(stats.chi2.sf(dev, len(h) - 1))}
