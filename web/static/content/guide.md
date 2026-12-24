## User guide

### What you need

All you need to run VoxHumana is a browser and an audio recording. No software installation is required.
Accepted formats: WAV, MP3, FLAC, M4A, OGG, AIFF, up to 1 GB.

### Step 1: Upload your audio

Drag and drop your file onto the upload zone, or click it to browse. Click the **?** button
next to "Audio file" for tips on large files and supported formats.

### Step 2: Configure transcription

Set **Language** to the language spoken in your recording (the default is English). This also picks
the matching alignment model and dictionary. Then choose a **Whisper model**: Small is
the default because it is the fastest on the VoxHumana server. Turbo is more accurate but
slower. See the **?** button for a full speed–accuracy comparison.

### Step 3: Configure alignment

The defaults work for standard American English data. Leave them as-is unless you have a
specific reason to change the acoustic model or dictionary. See the **?** button for an explanation
of what forced alignment does and when you might need different settings.

### Step 4: Configure formant extraction

By default, VoxHumana measures vowels with **new-fave**, which finds a suitable formant ceiling for
each vowel on its own. You don't need to set anything here, and the defaults are a good place to start.

If you want more control, open **Advanced options**. All of them are optional:

- **Vowel labels:** Labov-style classes (the default for English), Philadelphia classes, MFA's own
  labels, or your own rules.
- **Where in the vowel to measure:** by default, about a third of the way through most vowels. You
  can choose a different point or upload your own rules.
- **Choosing the best measurement:** how new-fave decides between possible measurements of a vowel.
- **FastTrack analysis:** technical settings, such as the range of formant ceilings to try and the
  shortest vowel to measure.
- **Output files:** which files to include in your download.

The other extraction method, **FAVE-extract**, is there for comparing with older FAVE or DARLA
results. It only works for English, and you'll need to choose a voice type (high or low).

See the **?** button for an explanation of every setting.

### Submit and wait

Click **Submit** and keep the tab open. Once you pick a file, the page estimates how long it
will wait in the queue and how long it will take to process, based on its length, the Whisper
model, and which steps are on. While it runs, the page (and the browser tab's title) shows about
how much time is left. A 60-minute interview takes roughly 40 minutes with the default Small
model. The estimates are rough: a job can finish in a little over half the estimated time, or
take half again as long. The page updates automatically when results are ready.

### Output files

Your download is a ZIP file containing:

- **transcript.json** — Whisper output: full text plus word-level timestamps and segment confidence scores.
- **\*.TextGrid** — MFA-aligned Praat TextGrid with a word tier and a phone tier. Open in [Praat](https://www.praat.org) alongside your audio to inspect the alignment.
- **newfave_output/** — new-fave's results. The main file is `*_points.csv`, with one row per vowel token. Key columns: `label` (vowel class), `word`, `F1`–`F3` (Hz), `dur` (seconds), `time` (when in the recording it was measured), and `prop_time` (how far through the vowel). `*_tracks.csv` has the formants over the whole vowel. The formant step's Help describes the other files and how to choose which ones you get.
- **error.txt** — only if the job failed, in the "Download partial results" ZIP: which step failed, what went wrong, and which steps finished first.

### Analyzing your results

The points file imports directly into R or Python. Its name starts with your recording's name:

```r
vowels <- read_csv("newfave_output/interview_points.csv")   # R / tidyverse
```

```python
vowels = pd.read_csv("newfave_output/interview_points.csv")  # Python / pandas
```

For vowel plotting in R, [ggplot2](https://cran.r-project.org/package=ggplot2) is recommended.
The `F1` axis is conventionally plotted inverted (high values at the bottom) to match IPA vowel
chart orientation.

### If your file is over 1 GB

Split the recording into segments and run each separately, then combine the output CSVs.
Using ffmpeg (splits into 30-minute chunks):

```
ffmpeg -i interview.wav -f segment -segment_time 1800 -c copy part%03d.wav
```

Or use Audacity: File → Export → Export Multiple, splitting by time interval.

### If processing is taking too long

Whisper is the slowest step. On the VoxHumana server, the default **Small** model
transcribes in about a third of the recording's length, **Turbo** in about its full length,
and **Large** in about 1.4 times its length. Options:

- Use the **Small** (default) or **Medium** Whisper model instead of Turbo or Large (much faster, slightly less accurate on dialectal speech)
- Split into shorter segments and process them in parallel on separate machines
- Run VoxHumana locally on a machine with a GPU — see the [README](https://github.com/JoeyStanley/VoxHumana) for setup instructions

### If your transcription has errors

Minor errors — a few wrong words, fillers missed — generally have little effect on MFA
alignment. MFA is designed to be robust to small transcript mismatches. Significant errors
(whole sentences wrong, or long stretches with no corresponding transcript) can degrade
alignment quality. If alignment looks off, inspect the TextGrid in Praat and consider
correcting the transcript before rerunning.
