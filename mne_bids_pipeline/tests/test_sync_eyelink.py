"""Test the Eyelink synchronisation helpers."""

from types import SimpleNamespace

import mne
import numpy as np

from mne_bids_pipeline.steps.preprocessing._05b_sync_eyelink import (
    _mark_calibration_as_bad,
    _xcorr_portions,
)


def test_xcorr_portions():
    """Test that the first and last thirds pick up a drifting delay."""
    rng = np.random.default_rng(0)
    n = 3000
    et = rng.standard_normal(n + 100)
    # HEOG lags ET by 5 samples in the first third and by 20 in the last third
    heog = np.concatenate([et[45:1045], et[1040:2040], et[2030:3030]])
    et = et[50:3050]
    out = _xcorr_portions(heog=heog, et=et)
    assert list(out) == ["full", "first 1/3", "last 1/3"]
    delays = {label: lags[np.abs(corr).argmax()] for label, (lags, corr) in out.items()}
    assert delays["first 1/3"] == 5
    assert delays["last 1/3"] == 20
    lags, corr = out["full"]
    assert len(lags) == len(corr) == n
    assert lags[n // 2] == 0
    assert len(out["first 1/3"][1]) == len(out["last 1/3"][1]) == n // 3


def test_mark_calibration_as_bad_two_pairs():
    """Every recalibration pair gets its own BAD_Recalibrate annotation."""
    cfg = SimpleNamespace(
        sync_calibration_string=r".* Recalibration (start|end) \| (.*)"
    )
    raw = mne.io.RawArray(np.zeros((1, 1000)), mne.create_info(1, 100.0))
    raw.set_annotations(
        mne.Annotations(
            [1.0, 2.0, 3.0, 4.0],
            0.0,
            [
                "x Recalibration start | 1",
                "x Recalibration end | 1",
                "x Recalibration start | 2",
                "x Recalibration end | 2",
            ],
        )
    )
    bad = [
        (a["onset"], a["duration"])
        for a in _mark_calibration_as_bad(raw, cfg).annotations
        if a["description"].startswith("BAD_Recalibrate")
    ]
    assert bad == [(1.0, 1.0), (3.0, 1.0)]
