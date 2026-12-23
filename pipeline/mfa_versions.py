"""Which versions of MFA this computer has, and what's known to be wrong with them.

Each version of MFA lives in its own conda environment, named "aligner" or
"aligner-<something>" (e.g. "aligner-3.4.5"). The form offers whichever ones
are installed, so adding a version takes a `conda create`, not a code change,
and the site keeps working if a version is missing.
"""

import re
import shutil
import subprocess
from pathlib import Path

# Used unless the user picks another version. If it isn't installed, the newest
# version that is installed is used instead.
PREFERRED_MFA_VERSION = "3.4.5"

DEFAULT_CONDA_ENV = "aligner"

# The version the VoxHumana website ran before users could choose one.
_WEBSITE_VERSION_THROUGH_0_19 = "3.3.9"

FINE_TUNE_BUG_URL = "https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner/issues/978"


def _key(version):
    """'3.10.2' -> (3, 10, 2), so versions sort and compare as numbers."""
    return tuple(int(n) for n in re.match(r"[\d.]*", version)[0].split(".") if n)


def _conda_env_dirs():
    """Folders of the conda environments that could hold MFA."""
    dirs = []
    conda = shutil.which("conda")
    if conda:
        # <base>/bin/conda or <base>/condabin/conda
        dirs += sorted((Path(conda).resolve().parent.parent / "envs").glob("*"))
    # conda also lists every environment it has made here, wherever it put them.
    try:
        listed = (Path.home() / ".conda" / "environments.txt").read_text().splitlines()
        dirs += [Path(line.strip()) for line in listed if line.strip()]
    except OSError:
        pass
    return [
        d for d in dict.fromkeys(dirs)
        if d.name == DEFAULT_CONDA_ENV or d.name.startswith(f"{DEFAULT_CONDA_ENV}-")
    ]


def _version_in(env_dir):
    """The MFA version conda installed in this environment, or None."""
    if not (env_dir / "bin" / "mfa").exists():
        return None  # still being installed, or broken
    for record in (env_dir / "conda-meta").glob("montreal-forced-aligner-*.json"):
        match = re.match(r"montreal-forced-aligner-([^-]+)-", record.name)
        if match:
            return match[1]
    return None


def installed_mfa_versions():
    """{version: conda environment name}, newest version first.

    Reads conda's own records rather than running `mfa version` in each
    environment, which takes seconds and used to time out on a busy server.
    """
    found = {}
    for env_dir in _conda_env_dirs():
        version = _version_in(env_dir)
        if version:
            found.setdefault(version, env_dir.name)
    return dict(sorted(found.items(), key=lambda item: _key(item[0]), reverse=True))


def default_mfa_version(installed=None):
    """The version used when the user doesn't choose. None if none was found."""
    if installed is None:
        installed = installed_mfa_versions()
    if PREFERRED_MFA_VERSION in installed:
        return PREFERRED_MFA_VERSION
    return next(iter(installed), None)


def conda_env_for(version=None):
    """The conda environment with this version of MFA (default: the default version).

    Raises KeyError if a version is named and isn't installed.
    """
    installed = installed_mfa_versions()
    if version:
        return installed[version]
    return installed.get(default_mfa_version(installed), DEFAULT_CONDA_ENV)


def mfa_version_in_env(conda_env):
    """The version of MFA in a conda environment, or 'unknown'."""
    for version, env in installed_mfa_versions().items():
        if env == conda_env:
            return version
    # Not installed by conda (pip, say), or somewhere unexpected: ask MFA itself.
    try:
        proc = subprocess.run(
            ["conda", "run", "-n", conda_env, "mfa", "version"],
            capture_output=True, text=True, timeout=60,
        )
        match = re.search(r"^\d+\.\d+[\w.]*", proc.stdout, re.MULTILINE)
        if match:
            return match[0]
    except (OSError, subprocess.SubprocessError):
        pass
    return "unknown"


# ─── Known problems ───────────────────────────────────────────────────────────

def fine_tune_works(version):
    """False for versions that accept --fine_tune and then do nothing.

    Since 3.3.5, `mfa align` fine-tunes before it has collected the phone
    boundaries it's meant to adjust, so none change (MFA issue 978). Checked
    in the source of 3.3.5, 3.3.9, and 3.4.5, and by running 3.4.5. When a
    later release fixes it, give this an upper limit.
    """
    return _key(version) < (3, 3, 5) if _key(version) else True


def skips_speaker_adaptation(version):
    """True for versions that skip the second, speaker-adapted alignment pass (MFA issue 974)."""
    return (3, 3, 5) <= _key(version) < (3, 4, 3)


def guess_works(version):
    """False if "Let MFA guess" leaves unknown words unaligned despite a G2P model.

    Seen when running 3.2.3; 3.3.9 and 3.4.5 are fine. Others weren't tried.
    """
    return version != "3.2.3"


def rounds_times(version):
    """Whether VoxHumana rounds this version's boundaries to the millisecond.

    MFA 3.4.5 writes 8.81 as 8.809999. The error is tiny, but it decides which
    of the many vowels exactly 50 ms long pass new-fave's 50 ms cutoff. 3.3.9
    does it too, but it's only offered for matching results from before
    versions could be chosen, so its times are left as they are.
    """
    return _key(version) >= (3, 4)


def version_notes(version):
    """Sentences for the form and the processing log about a version's problems."""
    notes = []
    if skips_speaker_adaptation(version):
        notes.append(
            "This version has a bug that skips MFA's second alignment pass, which adapts to "
            "the speaker's voice. Some boundaries differ from the ones other versions give."
        )
    if version == _WEBSITE_VERSION_THROUGH_0_19:
        notes.append(
            "The VoxHumana website used it through version 0.19.0, so choose it to "
            "match results from then."
        )
    if not guess_works(version):
        notes.append(
            "In our tests, \"Let MFA guess\" did nothing in this version: words "
            "missing from the dictionary were left unaligned."
        )
    return notes


def describe_versions():
    """What the form needs to build its version menu."""
    installed = installed_mfa_versions()
    return {
        "default": default_mfa_version(installed),
        "versions": [
            {
                "version": version,
                "fine_tune": fine_tune_works(version),
                "note": " ".join(version_notes(version)),
            }
            for version in installed
        ],
    }
