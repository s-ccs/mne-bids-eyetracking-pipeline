"""EEG + EyeLink free viewing.

A 240 s excerpt of one subject: 28 EEG + 4 EOG channels at 250 Hz, plus the
EyeLink ``.asc`` file. It contains trials, a break, and a recalibration during
which the eye tracker did not record.
"""

import mne

bids_root = "~/mne_data/eeg_eyelink"
deriv_root = "~/mne_data/derivatives/mne-bids-pipeline/eeg_eyelink"

subjects = ["030"]
task = "freeviewing"
ch_types = ["eeg"]
data_type = "eeg"
eeg_template_montage = mne.channels.make_standard_montage("colin27_1005")
eeg_reference = "average"

l_freq = 0.1
h_freq = 40.0

# Eye-tracking synchronisation
sync_eyelink = True
et_has_task = True
# fixation dot, stimulus onset and stimulus end of each trial (>= 20 needed)
sync_eventtype_regex = r".*-trigger=0[128] "
sync_eventtype_regex_et = r"trigger=0[128] "
sync_heog_ch = ("HEOGL", "HEOGR")
sync_plot_samps = 100
sync_calibration_string = (
    r".*Recalibration (start|end) .*\| (block=\d+ \| trial=-?\d+) \|"
)

# Rough ICA, enough to exercise it on the synced data
spatial_filter = "ica"
ica_algorithm = "picard"
ica_n_components = 15
ica_l_freq = 1.0
ica_reject = {"eeg": 500e-6}
ica_use_ecg_detection = False

# Free viewing: cut the data into 1 s epochs
task_is_rest = True
rest_epochs_duration = 1.0
rest_epochs_overlap = 0.0
epochs_tmin = 0.0
epochs_tmax = 1.0
baseline = None
reject = {"eeg": 300e-6}
