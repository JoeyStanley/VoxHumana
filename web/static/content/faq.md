## Frequently asked questions

### My file is larger than 1 GB. What do I do?

Split the recording into segments and process each one separately, then combine the output CSVs.
You can split with Audacity (File → Export → Export Multiple, split by time) or with ffmpeg:

```
ffmpeg -i interview.wav -f segment -segment_time 1800 -c copy part%03d.wav
```

This creates 30-minute chunks. Adjust `-segment_time` as needed (value is in seconds).

### Processing is taking a very long time.

Transcription is the slowest step. On the VoxHumana server, the default **Small** model takes
about 20 minutes to transcribe a 60-minute interview, and **Turbo** takes about an hour; aligning
and measuring vowels add roughly 20 minutes more. The page shows an estimate before you submit
and the time left while your job runs. Your job may also wait in the queue behind other people's. If you don't need a transcript, uploading your own
TextGrid skips Whisper entirely. You can also run VoxHumana locally on a GPU-equipped machine,
where Whisper is much faster.

### How does the queue work?

There are two queues, one for each half of the work: a **transcription** queue for Whisper,
and an **alignment** queue for MFA and formant extraction. They run at the same time, so
while one recording is being transcribed, another can be aligned. A job that needs Whisper
goes through the transcription queue first, then moves to the alignment queue. A job that
skips transcription (because you uploaded your own TextGrid) goes straight to the alignment
queue, so it doesn't wait behind anyone's transcription.

Neither queue is strictly first-come, first-served. When a spot opens up, the next job goes
to whoever has used the least processing time recently, and each person's shorter files go
before their longer ones. This keeps one person who submits many long recordings from
blocking everyone else. Their files still get processed, just interleaved with other
people's.

Because of this, your place in line can change while you wait. Someone who submits a short
file after you may start before you do. No one waits indefinitely: anyone who hasn't had a
turn in 24 hours goes next.

**Using VoxHumana with a class?** Instructors can request a class code by emailing
[voxhumana.ling@gmail.com](mailto:voxhumana.ling@gmail.com). Jobs submitted with the code
during your class time go ahead of the regular queue. Enter it in the **Class code** field
above the Submit button. A job that's already running can't be interrupted, so students may
still wait for that job to finish first.

### Can I cancel a job?

Yes. Click **Cancel job** on the processing screen, whether the job is still waiting or
already running. Processing stops within a few seconds and your uploaded file is deleted.

### My transcription has errors. Will that affect the results?

Minor errors — a few wrong words, fillers missed — generally have little effect on MFA
alignment. MFA is designed to be robust to small mismatches. Significant errors (whole
sentences wrong, or long stretches with no corresponding transcript) can degrade alignment
quality, which in turn affects formant accuracy. If alignment looks off in the TextGrid,
consider correcting the transcript and rerunning.

### What languages are supported?

Whisper supports 99 languages for transcription. Forced alignment currently uses MFA's English
US model, so phone-level alignment is only reliable for English at this time. Support for
additional MFA language models is planned for future releases.

### What do the output files contain?

Your ZIP download includes:

- **transcript.json** — Whisper's transcript: text, word-level timestamps, and segment confidence scores.
- **\*.TextGrid** — Praat TextGrid with word and phone tiers from MFA forced alignment.
- **newfave_output/** — new-fave's CSV files of vowel formant measurements: one row per vowel in `*_points.csv` (F1–F3 in Hz, duration, time, word, and vowel label), and the formants over the whole vowel in `*_tracks.csv`.
- **error.txt** — only if the job failed, in the "Download partial results" ZIP: which step failed, what went wrong, and which steps finished first.

See the User Guide for a fuller description of the CSV columns.

### Can I run VoxHumana locally?

Yes. Clone the repository and run:

```
python main.py <audio_path> <output_dir>
```

Running locally lets you use a GPU for faster Whisper transcription and avoids upload time for
large files. See the [README](https://github.com/JoeyStanley/VoxHumana) for full setup
instructions, including MFA environment setup.

### Is my audio stored on the server?

Your audio file is automatically deleted as soon as processing completes — success or failure.
The server retains only the output files (transcript, TextGrid, formants CSV), which remain
available for download for a limited time. Sociolinguistic recordings contain identifiable
personal conversations; we take this seriously and do not retain audio.

### What is a TextGrid?

A TextGrid is the standard annotation format for [Praat](https://www.praat.org), the acoustic
phonetics software. The MFA output contains two tiers: one for words and one for phones, each
with a start time, end time, and label for every token. Opening the TextGrid in Praat alongside
your audio lets you inspect the forced alignment before relying on the formant measurements.

### Can VoxHumana handle multi-speaker recordings?

VoxHumana is currently optimized for single-speaker recordings. Multi-speaker diarization is
not yet supported. For best results, use a recording of a single speaker, or a recording where
you want measurements across all audible speech.
