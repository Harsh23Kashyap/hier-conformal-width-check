"""HCP and the three Dunn et al. baselines for the Section 2.4 simulation of
Lee, Barber and Willett, "Distribution-free inference with hierarchical data".

The four interval constructions and the weighted quantile are ported from
Simulation_1.ipynb at commit 8ac427c of
github.com/rebeccawillett/Distribution-free-inference-with-hierarchical-data
(MIT License, Copyright (c) 2023 Anonymous; full notice in LICENSE-upstream.txt).
The per-test-point loop is vectorised; random draws happen in the notebook's order,
so a RandomState seeded 1234 replays the notebook's stream.
"""
import math

import numpy as np
from scipy.stats import norm

METHODS = ("HCP", "Pooling CDFs", "Double Conformal", "Subsampling Once")


def f_mu_quadratic(x):
    return 1 + x + 0.1 * (x ** 2)


def quantile(probs, values, level):
    ind = [np.sum(np.multiply(probs, (values <= v))) >= 1 - level for v in values]
    return np.min(values[np.where(np.array(ind))[0]])


def hcp_threshold(scores, alpha):
    k = len(scores)
    values, prob = [], []
    for s in scores:
        values += s.tolist()
        prob += [1 / ((k + 1) * len(s))] * len(s)
    return quantile(np.array(prob + [1 / (k + 1)]), np.array(values + [np.inf]), alpha)


def pooling_threshold(scores, alpha):
    k = len(scores)
    values, prob = [], []
    for s in scores:
        values += s.tolist()
        prob += [1 / (k * len(s))] * len(s)
    return quantile(np.array(prob), np.array(values), alpha)


def double_conformal(residuals, alpha):
    k = len(residuals)
    n = np.shape(residuals[0])[0]
    r0 = np.max([1, math.floor((n + 1) * alpha / 2)]) - 1
    s0 = np.min([math.ceil((n + 1) * (1 - alpha / 2)), n]) - 1
    lo = np.array([np.sort(r)[r0] for r in residuals])
    hi = np.array([np.sort(r)[s0] for r in residuals])
    # the notebook uses (K+1)alpha/4 for the lower index and (K+1)(1-alpha/2) for the upper; kept as released
    r = np.max([1, math.floor((k + 1) * alpha / 4)]) - 1
    s = np.min([math.ceil((k + 1) * (1 - alpha / 2)), k]) - 1
    return np.array([np.sort(lo)[r], np.sort(hi)[s]])


def subsampling_once(residuals, alpha, rs):
    k = len(residuals)
    sub = np.sort(np.array([rs.choice(residuals[i], 1)[0] for i in range(k)]))
    r = int(np.floor((k + 1) * alpha / 2) - 1)
    s = int(np.ceil((k + 1) * (1 - alpha / 2)) - 1)
    return np.array([sub[r], sub[s]])


def draw_groups(rs, k, n):
    sigma = np.ones((n, n)) + np.eye(n)
    x = rs.multivariate_normal(np.zeros(n), sigma, k)
    mu = f_mu_quadratic(x)
    y = [rs.multivariate_normal(mu[i], sigma, 1)[0] for i in range(k)]
    return x, y


def fit_linear(x, y):
    xv = np.concatenate(x)
    yv = np.concatenate(y)
    design = np.column_stack((np.ones(len(xv)), xv))
    return np.linalg.solve(design.T @ design, design.T @ yv)


def one_trial(rs, beta, k1, n, alpha, muhat_test, mu_test):
    """Draw one calibration set, build all four intervals, score them on the fixed test points.

    Coverage is the analytic N(mu(x), 2) probability, as in the notebook.
    Returns {method: (mean coverage, mean width)} over the test points.
    """
    x1, y1 = draw_groups(rs, k1, n)
    muhat_cal = beta[0] + beta[1] * x1
    residuals = [y1[i] - muhat_cal[i] for i in range(k1)]
    scores = [np.abs(y1[i] - muhat_cal[i]) for i in range(k1)]
    q_hcp = hcp_threshold(scores, alpha)
    q_pool = pooling_threshold(scores, alpha)
    ci_dc = double_conformal(residuals, alpha)
    ci_so = subsampling_once(residuals, alpha, rs)
    sd = np.sqrt(2)
    bounds = {
        "HCP": (muhat_test - q_hcp, muhat_test + q_hcp),
        "Pooling CDFs": (muhat_test - q_pool, muhat_test + q_pool),
        "Double Conformal": (muhat_test + ci_dc[0], muhat_test + ci_dc[1]),
        "Subsampling Once": (muhat_test + ci_so[0], muhat_test + ci_so[1]),
    }
    out = {}
    for m, (lo, hi) in bounds.items():
        cov = norm.cdf((hi - mu_test) / sd) - norm.cdf((lo - mu_test) / sd)
        out[m] = (float(np.mean(cov)), float(np.mean(hi - lo)))
    return out


def notebook_replay(seed=1234, k0=10, k1=10, n=2, n_trial=500, m=1000, alpha=0.2):
    """Same draws in the same order as Simulation_1.ipynb: one training fit, then n_trial calibration sets."""
    rs = np.random.RandomState(seed)
    x0, y0 = draw_groups(rs, k0, n)
    beta = fit_linear(x0, y0)
    x_test = rs.normal(0, np.sqrt(2), m)
    mu_test = f_mu_quadratic(x_test)
    muhat_test = beta[0] + beta[1] * x_test
    trials = [one_trial(rs, beta, k1, n, alpha, muhat_test, mu_test) for _ in range(n_trial)]
    return beta, trials


def summarise(trials):
    """Mean and standard error over trials, with the notebook's np.std (ddof=0)."""
    res = {}
    for meth in METHODS:
        cov = np.array([t[meth][0] for t in trials])
        wid = np.array([t[meth][1] for t in trials])
        r = np.sqrt(len(trials))
        res[meth] = {"coverage": float(cov.mean()), "coverage_se": float(cov.std() / r),
                     "width": float(wid.mean()), "width_se": float(wid.std() / r)}
    return res
