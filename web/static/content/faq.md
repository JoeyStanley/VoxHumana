<!--
How this file becomes the FAQ page:

  ## Topic                       a heading in the question list
  ### Question? {#short-name}    a question; everything below it is its answer

{#short-name} sets the question's link: https://…/#faq/short-name. Reword the
question freely, but keep the short name so links you've shared still work.
If you leave it out, the link is made from the question's wording instead.

To link to a question from any page: [how the queue works](#faq/queue)
To link to a whole page: [User Guide](#guide), also #about, #cite, and #faq
-->

## Preparing your files

### My file is larger than 1 GB. What do I do? {#large-files}

It's probably best to split the recording into segments and process each one separately. (You can [submit them all together](#faq/multiple-files).) You'll then need to combine the output CSVs afterwards. 

For most people, the split is probably easiest using Audacity (Tools → Regular Interval Labels, then File → Export Audio and choose Multiple Files) or Praat. 

If you have many files to split, I recommend [ffmpeg](https://www.ffmpeg.org). Here is a command line script that creates 30-minute chunks. 

```
ffmpeg -i interview.wav -f segment -segment_time 1800 -c copy interview%03d.wav
```

For a 75-minute file named `interview.wav`, you'll end up with three new files called `interview000.wav` (30 minutes), `interview001.wav` (30 minutes), and `interview002.wav` (15 minutes) with the same audio quality as the original. See ffmpeg's [documentation](https://ffmpeg.org/ffmpeg-formats.html#segment_002c-stream_005fsegment_002c-ssegment) on the `segment` function for more information.  

The caveat is that this might split a recording mid-word, so you may need to check your work. A safer route would be to write a Praat script that identifies the midpoint of the recording, and then splits the recording somewhere where speech is not detected. 

### What languages are supported? {#languages}

Currently, VoxHumana works on English, Spanish, Portuguese, French, and German.

For transcription, each Whisper model (Small, Medium, Turbo, and Large) can handle all of these languages. None of the models are tied to a particular variety of that language. You can tell Whisper which language is being spoken, but not which variety.

Whisper is usually more accurate in languages it had more training data for, and it had far more English than anything else. The original models were trained to transcribe with about 438,000 hours of English, compared to about 13,300 of German, 11,100 of Spanish, 9,800 of French, and 8,600 of Portuguese ([Radford et al. 2022:27](https://arxiv.org/abs/2212.04356)). OpenAI also notes that accuracy varies by variety and that Whisper sometimes hallucinates, so it's important to check your transcription. Its [model card](https://github.com/openai/whisper/blob/main/model-card.md) has more about its training and limitations.

As for forced alignment, here is some information about each language model.

| Language | Variety | Model | Trained on |
|---|---|---|---|
| English | General American | [english_us_arpa](https://mfa-models.readthedocs.io/en/latest/acoustic/English/English%20%28US%29%20ARPA%20acoustic%20model%20v3_0_0.html) | About 980 hours of audiobooks |
| French | Not specified | [french_mfa](https://mfa-models.readthedocs.io/en/latest/acoustic/French/French%20MFA%20acoustic%20model%20v3_0_0.html) | About 1,010 hours, including 20 hours of African-accented French |
| German | Not specified | [german_mfa](https://mfa-models.readthedocs.io/en/latest/acoustic/German/German%20MFA%20acoustic%20model%20v3_0_0.html) | About 1,315 hours |
| Portuguese | Not specified | [portuguese_mfa](https://mfa-models.readthedocs.io/en/latest/acoustic/Portuguese/index.html) | Several collections, including one of Brazilian Portuguese |
| Spanish | Not specified | [spanish_mfa](https://github.com/MontrealCorpusTools/mfa-models/releases/tag/acoustic-spanish_mfa-v3.3.0) | About 1,950 hours, including small sets from Chile, Colombia, Peru, Puerto Rico, and Venezuela |

These are the models that MFA uses to line up the transcript with the audio. "Not specified" means that MFA doesn't tie the model to a particular variety.

Some things to keep in mind:

- **Regional variation.** The Spanish and Portuguese dictionaries list pronunciations from more than one region. For example, Spanish *gracias* is listed with both /s/ and /θ/, and Portuguese *noite* with both /t/ and /tʃ/. MFA chooses whichever one best fits the audio.
- **Style of speech.** MFA notes that its models were trained on read speech recorded in quiet settings. Conversational speech, noisy recordings, and other varieties may not align as well, so check the TextGrid before relying on the measurements.
- **Phone labels.** English output uses ARPABET (such as `AE1`). The other languages use [MFA's own phone set](https://mfa-models.readthedocs.io/en/latest/mfa_phone_set.html), which is based on the IPA. Labov-style vowel labels are only the default for English.
- **Words that aren't in the dictionary.** MFA can guess how they're pronounced in English, French, and German. In Spanish and Portuguese, they're left unaligned unless you add their pronunciations under the alignment step's Advanced options.

You can also browse all of MFA's [acoustic models](https://mfa-models.readthedocs.io/en/latest/acoustic/index.html) and [pronunciation dictionaries](https://mfa-models.readthedocs.io/en/latest/dictionary/index.html), including ones that VoxHumana doesn't offer yet.

I intend to add support for many more languages and language varieties in the future. If you are interested in using VoxHumana for a language that is not currently supported and you see that both Whisper and MFA support it, please let me know at [voxhumana.ling@gmail.com](mailto:voxhumana.ling@gmail.com) and I can try to add it.

### Can VoxHumana handle multi-speaker recordings? {#multiple-speakers}

It depends on how you use VoxHumana. For transcription, multi-speaker diarization (i.e. detecting who says what when) is not yet supported. So, Whisper assumes single-speaker recordings. This means that all words that Whisper transcribes will appear in a single tier in the Praat [TextGrid](#faq/textgrid). If this is sent down the pipeline to MFA and new-fave, it means vowel measurements from multiple people will be mixed, which can lead to bad results. 

Processing audio with multiple speakers will require human intervention to get good results. My recommendation is to run VoxHumana with only Transcribe turned on. Take the resulting TextGrid, open it in Praat, and manually move each person's speech to its own tier. (This is a good way to correct any transcription errors too.) Then, upload that same audio and the newly corrected TextGrid to VoxHumana with the Transcribe option turned off. VoxHumana will detect that there are multiple tiers, so you'll be asked which tier to use. Pick one speaker, then repeat the process for each speaker/tier. 

### Can I process multiple files at once? {#multiple-files}

VoxHumana allows you to upload and process multiple files, so long as they use the exact same settings for transcription, forced alignment, and formant extraction. These same settings apply to everything including idiosyncratic things like transcription hints and (if using FAVE-extract) speaker name. 

To get started, start one job as you normally would. On the processing screen, there is a space at the bottom where you can upload additional files. For each one, you can click **Begin processing** to officially start the process. They'll be added to [the queue](#faq/queue) and will be processed using the settings that you set for the first ones. 

You can add up to eight hours of audio or 200 files at once. If you have many files that need to be transcribed, please consider spreading them out over several days or weeks so that others can get their results back in a timely manner. 

If you are uploading audio and TextGrid pairs for MFA and/or new-fave, VoxHumana will look at the filenames and guess which files go together. If the tiers are in the same order in every file, the **Apply to all** button copies your tier choice to the other files. This should save you some time if you have many files to process. If VoxHumana gets it wrong, you can always manually override the audio-TextGrid pairing. 

If your job hasn't finished yet, you can also add files after reloading the page or [reopening VoxHumana](#faq/closed-tab) in the same browser. They'll use the settings of the job named above the upload area. The exception is if that job used a transcription hint, a speaker name, pronunciations you typed in, or any uploaded settings files (such as a dictionary or rules file). Your browser doesn't save those, so you won't be able to add more files to that job after reloading. If you use any of them, add all your files and start them before you reload or close the page. Otherwise, you can click **Start Over**, fill in what's missing, and submit a new job.

If you need to process additional files but with different settings, you can click on **Start Over** but be sure to download any completed results before doing so. 

## Wait times and the queue

### Why is my file taking so long? {#slow}

Transcription is the slowest step. On the VoxHumana server, the default **Small** model takes about 20 minutes to transcribe a 60-minute interview. The **Large** model takes about 85 minutes. Aligning and measuring vowels add roughly 20 minutes more. If someone else has recently submitted a job to VoxHumana, you'll be put into [a queue](#faq/queue). If you have your own TextGrid already, skip Whisper entirely and save a considerable amount of time. 

Near the submit button, there is an estimate of how long the job will take once it begins processing. If there is a queue, there is also information about the length of the queue and about how long you'll wait.

You can also [run VoxHumana locally](#faq/run-locally) on a machine with an NVIDIA GPU, where Whisper is much faster.

So far, I have not encountered a case where VoxHumana has stalled entirely. I've seen people waiting for days, but all the jobs did go through eventually. Be patient and appreciate that this is still much faster than processing these files manually! 

### How does the queue work? {#queue}

There are two queues, one for each half of the work: a **transcription** queue for Whisper, and an **alignment** queue for MFA and formant extraction. They run at the same time, so while one recording is being transcribed, another can be aligned. A job that needs Whisper goes through the transcription queue first, then moves to the back of the alignment queue. A job that skips transcription (because you uploaded your own TextGrid) goes straight to the alignment queue, so it doesn't wait behind anyone's transcription.

Neither queue is strictly first-come, first-served. When a spot opens up, the next job goes to whoever has used the least processing time recently, and each person's shorter files go before their longer ones. This keeps one person who submits many long recordings from blocking everyone else. Their files still get processed, just interleaved with other people's files.

Because of this, your place in line can change while you wait. Someone who submits a short file after you may start before you do. No one waits indefinitely: anyone who hasn't had a turn in 24 hours goes next.

### Can I get a class code? {#class-code}

Instructors can request a class code by emailing Joey Stanley at [voxhumana.ling@gmail.com](mailto:voxhumana.ling@gmail.com) with requested times and dates. These codes can be entered in the **Class code** field above the Submit button.

When a job is submitted with a valid class code, it cuts the entire queue and gets put next in line. Additional jobs with class codes are put in line by the usual [fair-share rules](#faq/queue) (which prioritize shorter files and newcomers). Class codes can't interrupt a job in progress, so students may still need to wait for that job to finish first. When a class code is live, there will be a message to all users saying so, which is meant to discourage others from submitting. 

Since the intent for these codes is to facilitate demonstrating VoxHumana in a classroom setting, I'm happy to grant a class code for a few hours. If you want to incorporate VoxHumana into a homework assignment, I can possibly also open up a class code for a few days. Please do not abuse class codes or share them beyond your class.

### Can I cancel a job? {#cancel}

Yes. Click **Cancel job** on the processing screen, whether the job is still waiting or
already running. Processing stops within a few seconds and your uploaded file is deleted.

### I accidentally closed the tab! Did I lose my files? {#closed-tab}

Probably not! Once your file has finished uploading, you can close the tab and VoxHumana will keep working on it. When you reopen VoxHumana in the same browser on the same computer, you'll be taken back to your job, whether it's waiting, processing, or finished. Results are available for [72 hours](#faq/data-storage) after the job finishes.

Your browser also remembers most of the job's settings, so if the job is still going, you can usually [add more files](#faq/multiple-files) with the same settings. It doesn't save transcription hints, speaker names, or pronunciations you typed in, since those might identify someone.

There are a few cases where you would need to submit a file again:

* You closed the tab before the file finished uploading.
* You added additional files but hadn't clicked **Begin processing** on them yet.
* You were using a private window, or you've cleared your browser data since then.

If you want to submit another file, click **Start Over**. Download any finished results first, because you won't be able to get back to them afterward. Jobs that are still waiting or processing will keep going, and you can reload the page to see them again.

In very rare circumstances, you might lose the job completely if the server restarts, but deliberate restarts are timed to avoid interrupting work. I also have the ability to [cancel a job](#faq/cancel) at my discretion. 

## Understanding your results

### How do I check my results? {#check-results}

Automatic processing is fast, but it isn't perfect. Each step builds on the one before it, so a mistake early on can carry through to your vowel measurements. Before you trust the spreadsheet, I recommend going through this list. If you only have a few minutes, do number 4.

1. **Read the transcript.** Whisper can mishear words, and it tends to leave out fillers and repetitions. The easiest file to read is `*_lines.txt` in the `whisper_output` folder. A few small errors are usually fine, but longer stretches that are wrong or missing should be fixed.

2. **Look for numbers.** Whisper often writes numbers as digits, like "18." MFA doesn't know how to pronounce those, so it can't align them and none of their vowels are measured. Spell them out ("eighteen") if you need them.

3. **Look at the words MFA didn't know.** These are mostly names, slang, and local terms, and they're listed in `oovs_found.txt`. For English, French, and German, MFA guesses how to pronounce them, but the guesses aren't always right. In one of my recordings, it guessed that *salsa* has the vowel in *caught*. For Spanish and Portuguese, these words aren't aligned at all. In either case, you can add the right pronunciations under the alignment step's **Advanced options**.

4. **Check the alignment.** Open the [TextGrid](#faq/textgrid) from the `mfa_output` folder in Praat along with your audio, and look at several places throughout the recording. To find likely problems faster, start with the first few rows of `alignment_analysis.csv`. The utterances with the most unusual sound durations are at the top.

5. **Make sure you only measured one person.** VoxHumana doesn't tell speakers apart, so an interviewer's vowels will be mixed in with your participant's. Here's [how to handle multiple speakers](#faq/multiple-speakers).

6. **Look for missing vowels.** By default, new-fave skips vowels shorter than 50 milliseconds, and there can be a lot of them. In four of my English test recordings, that was between 13% and 28% of the vowels. Unstressed syllables and common words like *good* and *too* are affected the most. You can lower the minimum to 40 milliseconds under the formant step's **Advanced options**, but measurements of vowels that short are less reliable.

7. **Plot your vowels.** Outliers are easy to spot in a vowel plot, and they often come from a misplaced boundary or a mistracked formant. For English data, you can upload your `*_tracks.csv` file to [Pipeline](https://stanley.byu.edu/pipeline/) to make one. Be especially careful with vowels that only have a few tokens. new-fave compares each vowel to the speaker's other tokens of that same vowel to catch bad measurements, so with only a few of them, more mistakes get through. Longer recordings help.

To fix a problem in the transcript, open the TextGrid from the `whisper_output` folder in Praat and correct it there. Then upload it to VoxHumana with the same audio and turn off **Transcribe**. That way, only the alignment and the formant extraction are redone.

Finally, keep `processing_log.txt` with your data. It has the settings and software versions you'll need for your methods section.

### Why do my results look bad? {#bad-results}

VoxHumana is not responsible for the errors because it merely sends files from one existing software to another and does virtually zero additional processing on its own. If there are problems with transcription, blame Whisper. If there are problems with alignment, MFA is the culprit. If there are issues with formants, that's on new-fave. (If new-fave appears to be your only issue though, Joe Fruehwald said he can help: [josef.fruehwald@uky.edu](mailto:josef.fruehwald@uky.edu).)

If you're concerned about minor errors in the transcription, like a few wrong words or fillers missed, those generally have little effect on MFA alignment because MFA is designed to be robust to small mismatches. Significant errors like whole sentences wrong or long stretches with no corresponding transcript can degrade alignment quality, which in turn affects formant accuracy. If alignment looks off in the TextGrid, consider correcting the transcript and rerunning. The [output files](#faq/output-files) include a few that can help you find problems, and if more than one person is speaking, see [the tips for multi-speaker recordings](#faq/multiple-speakers). For a full list of things to look for, see [How do I check my results?](#faq/check-results)

### What do the output files contain? {#output-files}

When you download your results, you get everything that the three pieces of software provide: 

* `whisper_output` contains files related to the transcription
    - `*.json` is the raw output from Whisper. 
    - `*.txt` is a plain text version of that raw output
    - `*.TextGrid` is the Praat TextGrid version of the transcription. This was created using the TextGridTools Python package (Buschmeier & Włodarczak 2013). 
    - `*_lines.txt` is a plain text version, but broken up by utterance/sentence. This is perhaps the most human-readable format and is suitable for sharing or archiving. Each line starts with how far into the recording the beginning of the utterance is. This was generated based on the `*.TextGrid` file using a Praat script I wrote.
* `mfa_output` contains files from the forced alignment
    - `*.TextGrid` is the main output file from MFA. Tier 1 contains the phoneme-level alignment. Tier 2 has the word-level alignment. If Whisper was run before MFA for this job, then Tier 3 is the original utterance-level alignment supplied to MFA. If you uploaded your own TextGrid, there are only two tiers: words, then phones.
    - `alignment_analysis.csv` has one row per utterance with several measures of how well the alignment went, which can help you find places worth double-checking. See [MFA's documentation](https://montreal-forced-aligner.readthedocs.io/en/latest/user_guide/implementations/alignment_analysis.html) for what each column means.
    - `oovs_found.txt` (if applicable) is a list of any out-of-vocabulary words, or rather, any word in the transcription that wasn't in the pronunciation dictionary that MFA used. You should go back and make sure they were transcribed and aligned properly. 
    - `output_errors.txt` only appears if MFA had trouble writing the TextGrid. It describes what went wrong.
* `newfave_output` contains files from the formant extraction. You'll get all of these unless you turned some off under the formant step's Advanced options. See [new-fave's documentation](https://forced-alignment-and-vowel-extraction.github.io/new-fave/usage/outputs/index.html) for what each column means.
    - `*_points.csv` is the main file, and the one most people will want. It has one row per vowel, with F1–F3 (in Hz) measured at a single point, plus the word, the vowel's label, its duration, the neighboring sounds, and other information.
    - `*_tracks.csv` has the formants over the whole vowel, for analyzing formant trajectories. By default, there's a row for every 2 milliseconds of each vowel, so this file can get very large. `F1`–`F3` are the raw measurements and `F1_s`–`F3_s` are the smoothed ones.
    - `*_param.csv` describes the shape of each formant track with just a few numbers, called [DCT coefficients](https://jofrhwld.github.io/blog/posts/2025/06/2025-06-17_dct-in-tidynorm/), instead of hundreds of measurements. There are several rows per vowel, one for each coefficient. In this file, the `F1`–`F3` columns are coefficients, so don't treat them as ordinary formant measurements. 
    - `*_logparam.csv` is the same thing, but based on the log of the formants instead of Hz. See Fruehwald ([2025](https://www.degruyterbrill.com/document/doi/10.1515/lingvan-2024-0095/html)). If you might use this recording as reference values for future jobs, keep this file or `*_param.csv`.
    - `*_recoded.TextGrid` is a copy of the aligned TextGrid with the vowel labels that new-fave used, such as `ay` instead of `AY1`. It's handy for checking in Praat which vowels got which label.
    - `*_preliquid.TextGrid` only appears if you turned on **Treat vowels and following liquids as single units**. It has the original phones and the combined ones in separate tiers so you can compare them.
* `fave_output` appears instead of `newfave_output` if you chose FAVE-extract. The results are in a tab-delimited `.txt` file with one row per vowel, and the `.formantlog` file is FAVE-extract's own log of the run.

See the [User Guide](#guide) for a fuller description of the CSV columns.

In addition to these files, there are two informational files:

* `processing_log.txt` is a record of how your files were processed. It lists the settings used at each step (including the defaults you didn't change), the version of each piece of software, and code for repeating the analysis on your own computer. It's important that you this file with your results, because 1) it has the details you'll need for a methods section and 2) it's good for reproducibility and transparency.

* `error.txt` only appears if the job failed. You can get it by clicking **Download partial results**. It explains which step failed, what went wrong, which steps finished first, and what to do next. If you email me about a problem, please include this file.

### What is a TextGrid? {#textgrid}

A TextGrid is the standard annotation format for [Praat](https://www.praat.org), the acoustic
phonetics software. The MFA output has one tier for words and one for phones (and sometimes a third for utterances), each
with a start time, end time, and label for every token. Opening the TextGrid in Praat alongside
your audio lets you inspect the forced alignment before relying on the formant measurements. See [what the output files contain](#faq/output-files) for the TextGrids that VoxHumana makes.

## Privacy and running locally

### Are my files being sent to OpenAI? {#openai}

No. While an AI product from OpenAI, VoxHumana accesses Whisper through the open-source [Python package](https://github.com/openai/whisper), which runs entirely on the computer it's installed on. If you use the online version of VoxHumana, that computer is BYU's server. If you [run VoxHumana locally](#faq/run-locally), it's your own.

Here is some evidence, in case you need it for an IRB protocol or a data agreement:

- **From OpenAI's developer.** Jong Wook Kim, who works at OpenAI and is the main contributor to the package, was [asked about this on GitHub](https://github.com/openai/whisper/discussions/1100) in 2023. The reply was, "You can rest assured that your audio data is not being uploaded to anywhere." I haven't found a formal statement about it on OpenAI's website though.
- **From the code.** Whisper's code is public, so anyone can check it. In the version VoxHumana uses, the only part that connects to the internet is [the function that downloads the model](https://github.com/openai/whisper/blob/v20250625/whisper/__init__.py).
- **From a test.** With all network access blocked, Whisper still transcribed a recording normally. 

Whisper does need the internet the first time it uses a particular model (Small, Turbo, etc.), because it has to download it. No audio is sent when that happens.

Some of the confusion may be because OpenAI also sells a [transcription service](https://developers.openai.com/api/docs/guides/speech-to-text) that does send audio to its servers. But that's not what VoxHumana uses.

### Is my data stored on the server? {#data-storage}

Sociolinguistic recordings contain identifiable personal conversations. I take this seriously and have made efforts to protect the privacy of your participants. (See also: [Are my files being sent to OpenAI?](#faq/openai)) Therefore, your audio file is automatically deleted as soon as processing completes, even if the processing failed. I suppose I and the server administrators could access your audio if we really wanted to, if we happened to find it between the time you uploaded it and when the job finishes, but I don't see us ever needing to do that. 

All output files produced by VoxHumana (transcript, TextGrids, formant spreadsheets, etc.) remain available for download for a limited time. This means you have 72 hours to download the files. And should you lose access to the downloads page, you can email me at [voxhumana.ling@gmail.com](mailto:voxhumana.ling@gmail.com) with your job ID and I can access them for you. After around 72 hours, those files are deleted as well.

I do retain logs for each job indefinitely. However, the information that I retain is mostly about the job (submission time, settings, etc.). Part of that includes your recording's file name and the transcription hints, if you use them, either of which may contain people's names. I do, however, record IP addresses so that I can get a feel for where in the world VoxHumana is being used and to spot potential bots. 

### Can I run VoxHumana locally? {#run-locally}

Yes. Clone the repository and run:

```
uv run python main.py <audio_path> <output_dir>
```

Running locally lets you use an NVIDIA GPU for faster Whisper transcription and avoids upload time for large files. See the [README](https://github.com/JoeyStanley/VoxHumana) for full setup instructions, including MFA environment setup.

Please note that I haven't tested this myself. You may run into unexpected problems and I'm not equipped to handle them. You can probably ask Claude to help, because that's what I'd do if you did reach out. 

If you do run VoxHumana locally, please [cite it](#cite) still. 
