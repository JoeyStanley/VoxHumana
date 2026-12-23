"""Audio checks and conversions shared by the pipeline steps and the web app.

Stereo files: Whisper hears both channels mixed together (it decodes with
ffmpeg's -ac 1), and so does the formant measurement (Praat's To Formant
averages the channels). MFA does not: given a one-tier TextGrid, which is all
VoxHumana ever gives it, it aligns only the first (left) channel, so speech
recorded on the right channel alone was aligned against whatever the left
channel held. MFA is therefore given the same mono mix the other steps hear
(write_mono_mix), so all three work from one signal.
"""

import subprocess
from pathlib import Path
from typing import Optional

import numpy as np
import soundfile as sf

# Formats some step can't read correctly, so they're converted to WAV first:
# MFA skips .m4a, the Praat inside parselmouth can't open .m4a or .ogg, and it
# reads .mp3 ~35 ms late (see the comment on web/app.py's use of this).
CONVERT_TO_WAV_EXTENSIONS = {".m4a", ".ogg", ".mp3"}

# A mix this much quieter than its channels (-20 dB) means they cancel out.
_CANCEL_RATIO = 0.1
_SAMPLE_BLOCKS = 60       # one-second blocks spread across the file
_BLOCK_SECONDS = 1.0

OUT_OF_PHASE_MESSAGE = (
    "The two channels of this stereo recording cancel each other out when they're "
    "mixed together, so the mix VoxHumana works from is nearly silent. This happens "
    "when one channel's polarity is inverted (for example, a miswired microphone "
    "cable). Export just one channel as a mono file, or invert one channel's "
    "polarity (Audacity: select the channel, then Effect → Invert), and upload that."
)


def channel_count(path) -> Optional[int]:
    """The file's number of channels, or None if soundfile can't read its header."""
    try:
        return sf.info(str(path)).channels
    except Exception:
        return None


def channels_cancel_out(path) -> bool:
    """True if a multi-channel file's channels cancel out when mixed to mono.

    Mixing an out-of-phase stereo file (one channel the inverse of the other)
    leaves near-silence, so Whisper invents text and the formant measurement
    gets nothing. Compares the loudness of the mix with that of the channels
    over up to a minute of audio sampled across the file, so it's quick even
    for long files. False for mono, silent, or unreadable files.
    """
    try:
        with sf.SoundFile(str(path)) as f:
            if f.channels < 2 or f.frames == 0:
                return False
            block = int(f.samplerate * _BLOCK_SECONDS)
            starts = np.linspace(0, max(0, f.frames - block), _SAMPLE_BLOCKS).astype(int)
            parts = []
            for start in np.unique(starts):
                f.seek(int(start))
                parts.append(f.read(block, dtype="float64", always_2d=True))
    except Exception:
        return False
    samples = np.concatenate(parts)
    channel_rms = np.sqrt((samples ** 2).mean(axis=0)).mean()
    if channel_rms < 1e-4:  # silence: nothing to compare
        return False
    mix_rms = np.sqrt((samples.mean(axis=1) ** 2).mean())
    return mix_rms < _CANCEL_RATIO * channel_rms


def write_mono_mix(src, dest) -> None:
    """Write a 16-bit mono WAV mix of src, the same downmix Whisper hears (ffmpeg -ac 1)."""
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(src),
           "-ac", "1", "-c:a", "pcm_s16le", str(dest)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg could not mix {Path(src).name} to mono: {proc.stderr.strip()}")


def write_wav(src, dest) -> None:
    """Decode src to a 16-bit WAV with ffmpeg, keeping its sample rate and channels."""
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(src),
           "-map", "0:a:0", "-c:a", "pcm_s16le", str(dest)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg could not convert {Path(src).name} to WAV: {proc.stderr.strip()}")
