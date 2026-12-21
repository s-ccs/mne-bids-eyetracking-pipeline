"""Test the Eyelink synchronisation helpers."""

import numpy as np

from mne_bids_pipeline.steps.preprocessing._05b_sync_eyelink import _xcorr_portions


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
