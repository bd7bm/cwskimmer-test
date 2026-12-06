#!/usr/bin/env python3
"""Convert mono CW pileup wav -> 48kHz stereo I/Q wav for CW Skimmer SoftRock mode.
Method (verified vs locally prepared kc99-iq48k.wav, corr 0.9999):
analytic signal (Hilbert) -> freq shift +3000 Hz -> resample to 48k -> L=Re(I), R=Im(Q), 16-bit.
Usage: make_iq.py <in.wav> <out.wav>
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import hilbert, resample_poly

def main():
    sr, x = wavfile.read(sys.argv[1])
    if x.ndim > 1:
        x = x[:, 0]
    x = x.astype(np.float64)
    peak = np.max(np.abs(x)) or 1.0
    x = x / peak * 0.9
    a = hilbert(x)
    t = np.arange(len(x)) / sr
    z = a * np.exp(2j * np.pi * 3000 * t)
    # resample to 48000
    from math import gcd
    g = gcd(48000, sr)
    z = resample_poly(z, 48000 // g, sr // g)
    out = np.stack([z.real, z.imag], axis=1)
    out = np.clip(out, -1.0, 1.0)
    wavfile.write(sys.argv[2], 48000, (out * 32767).astype(np.int16))
    print(f"{sys.argv[1]} ({sr}Hz) -> {sys.argv[2]} (48000Hz stereo I/Q, {len(out)} frames)")

if __name__ == "__main__":
    main()
