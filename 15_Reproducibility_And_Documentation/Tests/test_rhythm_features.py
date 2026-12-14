"""Tests of the FROZEN Study A rhythm formulas (10_ML_DL_AI_Models/Feature_Engineering/rhythm_features_frozen.py).

The frozen script is run unchanged, as a program, on tiny minute-level files whose right answers are worked out by hand
or by an independent textbook implementation (Van Someren et al.: IS, IV; M10, L5, RA).

    python -m pytest 15_Reproducibility_And_Documentation/Tests -q
"""
import subprocess, sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "10_ML_DL_AI_Models" / "Feature_Engineering" / "rhythm_features_frozen.py"
COLS = [f"min_{i:04d}" for i in range(1, 1441)]


def day(seqn, minutes):
    return dict(SEQN=seqn, **dict(zip(COLS, minutes)))


def spike(start, length, value):
    m = np.zeros(1440); m[start:start + length] = value
    return m


def run(tmp_path, days):
    src, out = tmp_path / "steps.csv.xz", tmp_path / "out.csv"
    pd.DataFrame(days).to_csv(src, index=False, na_rep="NA", compression="xz")
    subprocess.run([sys.executable, "-I", str(SCRIPT), str(src), str(out)], check=True, capture_output=True)
    return pd.read_csv(out).set_index("SEQN")


def textbook(hourly_days):
    """Independent reference: hourly_days is days x 24."""
    x = hourly_days.ravel(); n, p = x.size, 24; xbar = x.mean(); var = ((x - xbar) ** 2).sum()
    prof = hourly_days.mean(0)
    IS = n * ((prof - xbar) ** 2).sum() / (p * var)
    IV = n * (np.diff(x) ** 2).sum() / ((n - 1) * var)
    c = np.r_[prof, prof]
    m10 = np.array([c[i:i + 10].mean() for i in range(24)]); l5 = np.array([c[i:i + 5].mean() for i in range(24)])
    return IS, IV, (m10.max() - l5.min()) / (m10.max() + l5.min()), int(m10.argmax()), int(l5.argmin())


def test_same_day_three_times_has_perfect_stability(tmp_path):
    f = run(tmp_path, [day(1, spike(600, 30, 100))] * 3).loc[1]
    assert f.n_days == 3 and f.steps_mean == 3000
    assert f.peak30 == 100 and f.peak1 == 100 and f.min_100 == 30 and f.min_1_19 == 0 and f.active_min == 30
    assert f.IS == pytest.approx(1.0) and f.RA == pytest.approx(1.0)
    assert f.first_step_hour_sd == 0 and f.day_profile_corr == pytest.approx(1.0)
    assert f.M10_start == 1 and f.L5_start == 0          # first window that holds the hour-10 spike; first all-zero window


def test_matches_independent_textbook_formulas_on_random_days(tmp_path):
    rng = np.random.default_rng(7)
    mins = [rng.poisson(rng.uniform(0, 30), 1440).astype(float) * (rng.random(1440) < 0.3) for _ in range(5)]
    f = run(tmp_path, [day(9, m) for m in mins]).loc[9]
    H = np.array([m.reshape(24, 60).sum(1) for m in mins])
    IS, IV, RA, m10s, l5s = textbook(H)
    assert f.IS == pytest.approx(IS) and f.IV == pytest.approx(IV) and f.RA == pytest.approx(RA)
    assert f.M10_start == m10s and f.L5_start == l5s
    assert f.peak30 == pytest.approx(np.mean([np.sort(m)[-30:].mean() for m in mins]), rel=1e-5)
    assert f.min_100 == pytest.approx(np.mean([(m >= 100).sum() for m in mins]))


def test_valid_day_needs_1200_worn_minutes_and_person_needs_3_valid_days(tmp_path):
    ok = spike(600, 30, 100)
    short = ok.copy(); short[:241] = np.nan                    # 1,199 minutes with data: not a valid day
    edge = ok.copy(); edge[:240] = np.nan                       # exactly 1,200: valid
    f = run(tmp_path, [day(1, ok), day(1, ok), day(1, short),   # only 2 valid days -> person dropped
                       day(2, ok), day(2, ok), day(2, edge),    # 3 valid days -> kept
                       day(3, ok), day(3, ok)])                 # 2 days -> dropped
    assert list(f.index) == [2] and f.loc[2].n_days == 3


def test_missing_minutes_in_a_valid_day_count_as_zero_steps(tmp_path):
    m = spike(600, 30, 100); m[0:100] = np.nan
    f = run(tmp_path, [day(4, m)] * 3).loc[4]
    assert f.steps_mean == 3000 and f.active_min == 30


def test_person_who_never_moves_is_dropped(tmp_path):
    f = run(tmp_path, [day(5, np.zeros(1440))] * 3 + [day(6, spike(0, 1, 1))] * 3)
    assert 5 not in f.index and 6 in f.index


def test_frozen_file_is_unchanged():
    import hashlib
    h = hashlib.sha256(SCRIPT.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    assert h == "ea04458173bd055d6175d46eb45b88cedc506cb259a9d04dc0d38dca3d9f738a", "protocol deviation: the frozen feature code changed"
