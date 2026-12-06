# cwskimmer-test

CW Skimmer decode benchmark on GitHub Actions Windows runners (test only, no secrets).

- `probe.yml`: installs VB-CABLE + CW Skimmer trial, launches it once, commits the generated `CwSkimmer.ini` and audio device list back under `probe-out/`.
- `scripts/harvest.py`: Telnet spot harvester (bounded runtime).
- `scripts/score.py`: score spots vs truth + MASTER.SCP (same口径 as the local pileup benchmark).
- `scripts/make_iq.py`: mono wav -> 48kHz stereo I/Q wav for Skimmer SoftRock mode.
- `data/`: truth callsign lists + MASTER.SCP.

Test recordings are downloaded at run time from their public sources (NO5W PileUpNet practice package).
