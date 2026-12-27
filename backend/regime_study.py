"""Offline preregistered study. Run from backend with python regime_study.py /path/to/inputs.
NumPy is used only here for resampling, never in the app or market execution study.
"""
from datetime import date, timedelta
from pathlib import Path
import json
import sys
import numpy as np

from app.regime import validate, classify, WINDOW, DAY
from regime_check import reference

SEED = 3027
EPOCH = date(1970, 1, 1)
N = 10000


def series(rows):
    end = int(rows[-1][0]) + DAY
    bars = validate(rows, end)
    start = EPOCH + timedelta(days=int(rows[0][0]) // DAY)
    result = {}
    for i in range(WINDOW-1, len(rows)):
        window = bars[i-WINDOW+1:i+1]
        result[start+timedelta(days=i)] = (
            classify(window, legacy=True)["state"],
            classify(window)["state"], reference(window))
    return start, result


def side_score(labels, model):
    actual = sum(x[2] == "sideways" for x in labels)
    flagged = sum(x[model] == "sideways" for x in labels)
    tp = sum(x[model] == x[2] == "sideways" for x in labels)
    return dict(n=len(labels), target=actual, flagged=flagged, tp=tp,
                unclear=sum(x[model] == "unclear" for x in labels),
                agree=sum(x[model] == x[2] for x in labels),
                precision=tp/flagged if flagged else None, recall=tp/actual if actual else None,
                f1=2*tp/(flagged+actual) if flagged+actual else None)


def schedule(rows, origin, states, first, last):
    events = []
    for day, labels in states.items():
        # Sunday closes at Monday 00 UTC. Buy Tuesday, exit next Sunday.
        if day.weekday() != 6 or day+timedelta(days=2) < first or day+timedelta(days=7) > last:
            continue
        i = (day-origin).days+2
        buy = float(rows[i][1])
        marks = [buy] + [float(x[4]) for x in rows[i:i+5]]
        sell = float(rows[i+5][1])
        events.append((labels, np.array(marks+[sell])/buy))
    if not events:
        raise ValueError("no complete trades")
    flags, paths = zip(*events)
    return np.array(paths), {
        "all": np.ones(len(events), dtype=bool),
        "v1_bull": np.array([a=="bull" for a,_,_ in flags]),
        "v2_bull": np.array([b=="bull" for _,b,_ in flags]),
        "v2_no_side": np.array([b!="sideways" for _,b,_ in flags])}


def path_factors(paths, slip=0.0005, fee=0.002):
    # Fee in purchased BTC on entry, in proceeds on exit.
    ratios = paths * ((1-fee)/(1+slip))
    ratios[:, -1] *= (1-slip)*(1-fee)
    return 0.5 + 0.5 * ratios


def metrics(factors):
    # Independent capital per pair. Initial wealth participates in the peak.
    end = np.cumprod(factors[..., -1], axis=-1)
    prior = np.concatenate((np.ones_like(end[..., :1]),end[..., :-1]), axis=-1)
    equity = (prior[..., None] * factors).reshape(*end.shape[:-1], -1)
    peak = np.maximum(1, np.maximum.accumulate(equity, axis=-1))
    return 100*(end[..., -1]-1), 100*(1-equity/peak).max(axis=-1)


def apply(factors, mask):
    return np.where(mask[...,None], factors, 1.0)


def resample(factors, mask, repeats=N):
    n = len(mask)
    rng = np.random.default_rng(SEED)
    filtered = apply(factors, mask)
    boot, null = [], []
    for offset in range(0,repeats,250):
        k = min(250,repeats-offset)
        starts = rng.integers(0,n,(k,(n+3)//4))
        idx = ((starts[...,None]+np.arange(4)) % n).reshape(k,-1)[:,:n]
        a, b = metrics(factors[idx]), metrics(filtered[idx])
        boot.append(np.column_stack((b[0]-a[0], a[1]-b[1])))
        random_mask = np.argsort(np.argsort(rng.random((k,n)),axis=1),axis=1)<mask.sum()
        null.append(np.column_stack(metrics(apply(factors,random_mask))))
    dist = np.vstack(null)
    net, dd = metrics(filtered)
    return dict(ci95_delta_net_and_dd=np.quantile(np.vstack(boot),[.025,.975],axis=0).T.tolist(),
                random_median_net_dd=np.median(dist,axis=0).tolist(),
                random_at_least_as_profitable=float(np.mean(dist[:,0]>=net)))


def evaluate(rows, origin, states, first, last):
    obs = [r for d,r in states.items() if first<=d<=last]
    paths, masks = schedule(rows, origin, states, first,last)
    out = {"side":[side_score(obs,i) for i in (0,1)]}
    for model, mask in masks.items():
        f = path_factors(paths)
        net, dd = metrics(apply(f,mask))
        data = dict(trades=int(mask.sum()),net=float(net),dd=float(dd),
                    exposure=500*int(mask.sum())/((last-first).days+1),
                    cost_sensitivity=[float(metrics(apply(path_factors(paths,s),mask))[0])
                                      for s in (0,0.001)])
        if model in ("v2_bull","v2_no_side"):
            data.update(resample(f,mask))
        out[model] = data
    return out,obs


def run(folder):
    groups = {"development":[],"control":[],"older":[]}
    results = {}
    for pair in ("BTC-EUR","ETH-EUR","ZEC-USDT","BTC-USDT","ETH-USDT"):
        rows = json.loads((folder/(pair+".json")).read_text())
        origin, states = series(rows)
        if pair.endswith("EUR"):
            tests=[("development",date(2025,1,1),date(2025,12,31)),
                   ("control",date(2026,1,1),date(2026,12,26))]
        elif pair=="ZEC-USDT":
            tests=[("short",min(states),date(2026,12,26))]
        else:
            tests=[("older",date(2020,1,1),date(2023,12,31))]
        for name, first, last in tests:
            if min(states)>first or max(states)<last:
                raise ValueError("missing dates "+pair)
            result, obs = evaluate(rows,origin,states,first,last)
            results[name+" "+pair] = result
            if name in groups:
                groups[name].extend(obs)
    results["pooled_side"] = {k:[side_score(v,i) for i in (0,1)] for k,v in groups.items()}
    return results


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])),indent=2,allow_nan=False))
