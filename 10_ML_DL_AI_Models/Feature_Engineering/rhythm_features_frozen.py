"""Study A rhythm and intensity features, FROZEN by the pre-registration (copied unchanged from the pilot, 2026-12-14). Do not edit: a change is a protocol deviation."""
import sys, numpy as np, pandas as pd
src, out = sys.argv[1:]
d = pd.read_csv(src, compression='xz', na_values=['NA'], dtype={f'min_{i:04d}': 'float32' for i in range(1, 1441)})
M = d[[f'min_{i:04d}' for i in range(1, 1441)]].to_numpy(np.float32)
valid = np.isfinite(M).sum(1) >= 1200                           # >= 20 h of wear in the day
d, M = d[valid].reset_index(drop=True), np.nan_to_num(M[valid])
H = M.reshape(len(M), 24, 60).sum(2)                             # steps per clock hour
srt = -np.sort(-M, 1)
day = pd.DataFrame({'SEQN': d.SEQN.values, 'steps': M.sum(1), 'peak30': srt[:, :30].mean(1), 'peak1': srt[:, 0],
                    'min_100': (M >= 100).sum(1), 'min_1_19': ((M >= 1) & (M < 20)).sum(1), 'active_min': (M > 0).sum(1)})
rows = []
for seqn, idx in day.groupby('SEQN').indices.items():
    if len(idx) < 3: continue
    h = H[idx]; x = h.ravel(); prof = h.mean(0); xbar = x.mean(); var = ((x - xbar) ** 2).sum()
    if var == 0: continue
    n = x.size
    IS = (n * ((prof - xbar) ** 2).sum()) / (24 * var)
    IV = (n * (np.diff(x) ** 2).sum()) / ((n - 1) * var)
    c = np.r_[prof, prof]
    m10 = np.array([c[i:i + 10].mean() for i in range(24)]); l5 = np.array([c[i:i + 5].mean() for i in range(24)])
    M10, L5 = m10.max(), l5.min()
    on = np.array([np.argmax(r > 0) if (r > 0).any() else np.nan for r in h], float)   # first hour with steps
    cc = np.corrcoef(h); reg = np.nanmean(cc[np.triu_indices(len(idx), 1)]) if len(idx) > 1 else np.nan
    g = day.iloc[idx]
    rows.append({'SEQN': seqn, 'n_days': len(idx), 'steps_mean': g.steps.mean(), 'peak30': g.peak30.mean(), 'peak1': g.peak1.mean(),
                 'min_100': g.min_100.mean(), 'min_1_19': g.min_1_19.mean(), 'active_min': g.active_min.mean(),
                 'IS': IS, 'IV': IV, 'RA': (M10 - L5) / (M10 + L5) if M10 + L5 > 0 else np.nan, 'M10_start': float(m10.argmax()),
                 'L5_start': float(l5.argmin()), 'first_step_hour_sd': np.nanstd(on), 'day_profile_corr': reg})
f = pd.DataFrame(rows); f.to_csv(out, index=False)
print(len(day), 'valid days;', len(f), 'people with >= 3 valid days;', 'SEQN range', f.SEQN.min(), f.SEQN.max())
print(f.describe().T[['mean', '50%', 'min', 'max']].round(2).to_string())
