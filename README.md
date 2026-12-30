# VoxHumana

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25792524.svg)](https://doi.org/10.5281/zenodo.25792524)

VoxHumana (VxH) is a web-based pipeline for processing sociolinguistic speech recordings.
With just a few clicks, VxH will transcribe your audio, force-align it, and extract vowel formant
measurements automatically. In a short time, you can go from raw audio to a spreadsheet
of formant measurements without having to download software or code anything yourself.

## The pipeline

Every recording submitted to VxH goes through three steps:

1. **Transcription** — [Whisper](https://openai.com/index/whisper/) converts your audio to text with utterance-level timestamps.
2. **Forced alignment** — [Montreal Forced Aligner (MFA)](https://montreal-forced-aligner.readthedocs.io) gets the precise start and end time of every word and phone.
3. **Formant extraction** — [new-fave](https://forced-alignment-and-vowel-extraction.github.io/new-fave/) measures F1, F2, F3, and F4 for every vowel token.

## Output

Results are delivered as a zip file containing:

| File | Contents |
|------|----------|
| `*_points.csv` | One row per vowel token — the main file for most analyses |
| `*_tracks.csv` | Formant trajectories across each vowel (multiple time points per token) |
| `*_param.csv` | DCT coefficients of the formant tracks (Hz scale) |
| `*_logparam.csv` | DCT coefficients of the formant tracks (log Hz scale) |
| `*_recoded.TextGrid` | Praat TextGrid with vowels relabeled in Labov vowel-class notation |
| `processing_log.txt` | Full record of every parameter used and how to replicate the run offline |
| `oovs_found.txt` | Words not found in MFA's dictionary (included only if any were found) |
| `error.txt` | Only if the job failed (in "Download partial results"): which step failed, what went wrong, and which steps finished first |

Output files are organized into subdirectories by pipeline step (`whisper_output/`, `mfa_output/`, `newfave_output/`).

## Privacy

All processing happens entirely on BYU's server — your audio is never sent to OpenAI or any other external service. Whisper, MFA, and new-fave all run locally. Uploaded audio is deleted from the server as soon as processing finishes. Result files are available for download for 72 hours, then deleted automatically. No audio or transcripts are retained, shared, or used for any other purpose.

## Comparison to DARLA

VxH is a [spiritual successor](https://en.wikipedia.org/wiki/Spiritual_successor) to [DARLA](http://darla.dartmouth.edu). It is clearly inspired by DARLA and seeks to replicate much of its functionality. However, the creators of DARLA were not involved in the development of VxH (outside of a small consulting role), and it is an independent development by its creator, Joey Stanley.

Key differences:

- Transcriptions are done using Whisper instead of an in-house system, YouTube, or BedWord.
- Formant extractions are done using new-fave, the modern successor to [FAVE-Extract](https://github.com/JoFrhwld/FAVE).
- VxH is fully open-source; everything is available on GitHub, which means you can download it and run it offline if you have the necessary software.

## Running locally

VoxHumana can run entirely on your own computer. Your audio never leaves your machine, which matters if your IRB protocol or data agreement doesn't allow uploading recordings to an outside server. Running locally also skips the upload and the queue, and Whisper is much faster on a computer with an NVIDIA GPU. VoxHumana has been run on macOS and Linux; Windows is untested.

Setup is a one-time process.

**1. Install the supporting software.**

- [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs the right version of Python (3.13+) and all of VoxHumana's Python packages for you.
- [ffmpeg](https://ffmpeg.org), for reading audio (`brew install ffmpeg` on Mac, `sudo apt install ffmpeg` on Linux).
- [Praat](https://www.praat.org), which VoxHumana uses to build the transcript and the final TextGrid. On a Mac, having Praat.app in your Applications folder is enough. Otherwise, put `praat` on your `PATH` or set the `VXH_PRAAT_PATH` environment variable to its location.
- [Miniconda](https://www.anaconda.com/docs/getting-started/miniconda/install) (or another conda), which MFA needs.

**2. Download VoxHumana and its Python packages.**

```bash
git clone https://github.com/JoeyStanley/VoxHumana.git
cd VoxHumana
uv sync
```

**3. Install the Montreal Forced Aligner and its models.** MFA needs its own conda environment, named `aligner`:

```bash
conda create -n aligner -c conda-forge montreal-forced-aligner=3.4.5 -y
bash scripts/setup_mfa_models.sh
```

The setup script downloads the acoustic models, dictionaries, and G2P models for every language VoxHumana supports. It's safe to run again; it skips anything already downloaded.

To choose between versions of MFA, install each one in its own environment with a name that starts with `aligner-`, such as `conda create -n aligner-3.3.9 -c conda-forge montreal-forced-aligner=3.3.9 -y`. They share the same models, and VoxHumana lists every version it finds in the form.

**4. (Optional) Install FAVE-extract.** You only need this for the legacy FAVE-extract option in the formant step. Run `bash scripts/setup_fave_extract.sh`. FAVE-extract also needs `praat` on your `PATH`, even on a Mac.

**Start VoxHumana:**

```bash
uv run uvicorn web.app:app --port 8000
```

Then open [http://localhost:8000](http://localhost:8000) in your browser. It's the same interface as the online version. The first time you use a Whisper model, it downloads (about 460 MB for Small, the default), so that first job takes a few extra minutes.

Accepted audio formats: `.wav`, `.mp3`, `.flac`, `.ogg`, `.m4a`, `.aiff`, `.aif`. `.mp3`, `.m4a`, and `.ogg` uploads are converted to WAV with ffmpeg, since MFA can't read `.m4a`, the Praat bundled with new-fave can't read `.m4a` or `.ogg`, and it reads `.mp3` about 35 ms late. Stereo files are mixed to mono for MFA, which otherwise aligns only the left channel; Whisper and the formant measurement already hear both channels mixed. Maximum file size: 1 GB.

**Command-line use.** You can also run all three steps on one file without the web interface:

```bash
uv run python main.py path/to/audio.wav path/to/output/dir --language en
```

`--language` can be `en`, `es`, `fr`, `de`, or `pt` (English is the default). The command line uses the default settings for every step; for any other options, use the web interface. It also doesn't convert `.m4a` or `.ogg` files, so convert those to WAV first.

## Running on a server

You can also host your own copy of VoxHumana for a lab, class, or department. [SERVER_SETUP.md](SERVER_SETUP.md) goes through the whole process, from a fresh Linux server to a public web address.

## Citing VoxHumana

If you use VoxHumana in your research, please cite it, and give the version you used in your text:

> Joey Stanley (2026). *VoxHumana* [Computer software]. Zenodo. <https://doi.org/10.5281/zenodo.25792524>

Please also cite the software that it runs. The [Cite page](https://stanley.byu.edu/VoxHumana/#cite) has those citations, along with examples of how to write it all up.

## The name

*Vox Humana* is Latin for "human voice" (Modern Ecclesiastical [pronunciation](https://en.wiktionary.org/wiki/vox_humana): [ˈvɔks uˈmaː.na]).
It is also the name of a classic pipe organ stop. This organ motif appears in several places in VxH — the color palette is inspired by the façade of the [Salt Lake Tabernacle organ](https://en.wikipedia.org/wiki/Salt_Lake_Tabernacle_organ).
This theme is shared with [Pipeline](https://stanley.byu.edu/pipeline/), another web-based tool that takes the output of VxH and creates interactive vowel plots.

I chose the organ theme in part because of the play on words with *pipeline*, but also because I play the organ and wanted to add a personal flair to this tool. *Vox Humana* was a natural choice for a project that intersects nerdy organ knowledge with the human voice; you can learn more about the Vox Humana organ stop [here](http://www.organstops.org/v/VoxHumana.html).

## AI disclosure

Much of VxH was written using [Claude](https://claude.ai/) by [Anthropic](https://www.anthropic.com). This includes pretty much all of the back-end and the UI. The documentation is my own.

I used AI to write VxH because I felt that there was great need for a replacement for DARLA and that it would be best written in Python. But my Python skills are extremely limited. Ideally, I would learn Python well enough to code everything by hand or hire someone else to do so. But I do not have the time or resources for those options, and the growing pressure for a tool like this means the field couldn't wait.

I acknowledge that some users may feel uncomfortable with this use of AI; I recognize your concerns. Please make the best choice for you and your data.

## About the project

VoxHumana is developed and maintained by [Joey Stanley](https://joeystanley.com), associate professor in the [linguistics department](https://ling.byu.edu) at [Brigham Young University](https://www.byu.edu). Please send questions and bug reports to [voxhumana.ling@gmail.com](mailto:voxhumana.ling@gmail.com).

## License

MIT — see [LICENSE](LICENSE)
