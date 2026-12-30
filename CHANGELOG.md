# Changelog

All notable changes to VoxHumana will be documented here.

## [Unreleased]
### Changed
- The recommended citation is now the software itself, Stanley (2026), instead of the LSA 2027 poster. It has a DOI that covers every version: [10.5281/zenodo.25792524](https://doi.org/10.5281/zenodo.25792524). The year will stay the same for later versions, so the Cite page now asks people to give the version they used in their text.

## [1.0.0] - 2026-12-30
This is the first stable release of VoxHumana, for the 2027 annual meeting of the Linguistic Society of America. How audio is transcribed, aligned, and measured hasn't changed since 0.22.0, so results are the same.
### Added
- `CITATION.cff`, which gives GitHub and Zenodo the details for citing VoxHumana.
- How to cite FAVE-extract, on the Cite page.
- `SERVER_SETUP.md`, a guide for anyone who wants to host their own copy of VoxHumana. It replaces `TODO_for_server.md`, which was written for one particular server. It also fixes steps that wouldn't have worked elsewhere, such as leaving out that VoxHumana always needs Praat.
### Changed
- The line under the logo, "Automated Phonetic Processing," is gone. It was never part of the name.
- The browser tab and the footer no longer mention BYU Linguistics, since VoxHumana is independent of the department.
- The user guide and the progress page now say that you can close the tab once your files have finished uploading. They used to say to keep it open, while the FAQ said that closing it was fine.
- The FAQ on data storage now says that the log kept for each job includes the recording's file name. The log has always included it, but the FAQ didn't say so.
### Fixed
- On phones, the menu at the top of the page was cut off, which hid the link to the FAQs. The links now go below the logo when there isn't room beside it.
- The user guide's two links to the FAQs went back to the upload form instead.
- The example citations on the Cite page misspelled Radford et al. (2022) as "Redford."
- The user guide gave the wrong label for a vowel combined with a following liquid: IY1 + L becomes IYL1, not IHL1.

## [0.22.0] - 2026-12-30
### Added
- A new FAQ answer, "How do I check my results?" (`#faq/check-results`), goes through where errors are most likely, how to spot them, and how to fix them.
### Security
- The FAVE-extract speaker name is now always treated as plain text. Before, a name starting with "+" was read as the path of a file on the server, whose contents could end up in the results.
- Looking up a job by its ID alone now only says whether it's queued, running, done, or failed. The names of the uploaded files, the class label, error messages, and progress details are only sent to the browser that submitted the job. Job IDs are short enough to guess, so before this, someone who guessed one could see those details (but not the results, which have needed the job's secret download token, no longer included in status responses, since 0.18.3).
- A new job can no longer be given the ID of an earlier job whose results are still on the server. After a restart this was possible, though unlikely, and the new job's download would have included the earlier job's files.
- Results are now deleted on schedule, about 72 hours after a job finishes. Before, old results were only deleted when another job finished, so they could stay longer when the site was quiet. Copies of the audio left behind if the server stops mid-job are now deleted when it starts again.
- The server now enforces limits that only the page did: 8 hours of audio per file, 250 unfinished files per person, and the four Whisper models on the form. There are also new limits of 50 MB per TextGrid and 1,000 unfinished files in total, and no new jobs are accepted when the disk is nearly full.
- Updated several packages with known vulnerabilities, including the ones that handle uploads.
### Fixed
- FAVE-extract never worked on the server. It wasn't installed there, and once it was, it stopped with "'praat' is not in your path" because it looks for a program named "Praat" with a capital P, while on Linux the name is "praat". Macs ignore the difference, so it always worked in local testing.
- A file could be deleted while it was still being submitted if someone else's job finished at that moment.
- Results couldn't be downloaded if the uploaded file's name had characters outside the Latin alphabet, such as Chinese or Arabic.
### Removed
- The note at the top of the page saying that VoxHumana is still in beta-testing mode.

## [0.21.0] - 2026-12-24
### Fixed
- Files added under "Process additional files" after reloading the page, or from a new tab, ran with the default settings instead of the settings of the job above, as the page promised. That included which steps to run and the class code. The settings are now saved in your browser with the job and used for the files you add. The transcription hint, typed pronunciations, and FAVE-extract speaker name aren't saved, since they may name people, and uploaded settings files can't be. If the job used any of those, the page says so and doesn't let you add files to it; "Start over" brings back the form with the job's other settings filled in.
- After reloading the page, "Start over" and "Submit another file" bring back the form with the job's settings, as they already did without a reload. Before, the form went back to the defaults. The saved settings, including the class code and FAVE-extract's High/Low voice choice, stay in your browser until you download or dismiss the job.
- Some start times in the transcript's `*_lines.txt` file were written wrong, such as `0:010` or `0:60`, when an utterance began less than half a second before :10 or a new minute. Start times are now rounded down to the second, so many will be one second earlier than before.
### Added
- Every FAQ question has its own link (such as `#faq/queue`), so you can send someone straight to an answer. The other documentation pages have links too (`#about`, `#guide`, `#cite`), and the browser's Back button now works between them.
- The FAQ page has a search box that looks through both questions and answers.
### Changed
- The FAQ page is wider and shows one answer at a time, with all the questions listed by topic on the left, instead of one long page.
- "Formant ceiling" and "Number of formants" are now with the other FastTrack settings under the formant step's Advanced options. Most people don't need them, and they were confusing to beginners. They work the same as before.
- The formant step's Advanced options have clearer headers: Vowel transcription, Extraction points, Comparison settings, FastTrack settings, and Output settings.

## [0.20.0] - 2026-12-23
### Added
- The browser tab's title now shows how your job is doing: its place in line, the step it's on (transcribing, aligning, extracting formants), and whether it finished or failed. With several jobs, it shows how many are running, queued, done, and failed.
- When a job fails, "Download partial results" now includes `error.txt`: which step failed, the same explanation shown on screen, which steps finished first and how long they took, and what to do next. The technical details still stay on the server.
- Time estimates. Once you pick a file, the form says about how long it will wait in the queue and how long it will take to process, based on its length, the Whisper model, and which steps are on. The wait comes from the queue's own fair-share prediction, so a short file can be told it starts right away even when other people's jobs are waiting. While a job runs, the progress screen, each additional file's panel, and the browser tab's title show about how much time is left. The estimates are rough: most jobs finish within about 0.6–1.6× of them.
- **Nearly all of new-fave's settings are now on the form**, under the formant step's Advanced options. Everything is optional. The new settings are:
  - **Vowel labels:** Labov-style (the default), Philadelphia, MFA's own labels, or an uploaded rules file, used before the default rules or instead of them. Capitalization doesn't matter in rules about words.
  - **Where in the vowel to measure:** FAVE's rules (the default), the same percentage in every vowel, or an uploaded rules file.
  - **How new-fave chooses among FastTrack's candidates:** steer front vowels toward higher ceilings and back vowels toward lower ones (now on by default; see Changed), set the highest F1 and F2 to accept, skip the comparison with the speaker's other vowels, or upload new-fave output from other recordings as reference values.
  - **FastTrack analysis:** lowest ceiling, number of ceilings, smoothing order, time step, and window length.
  - **Output files:** choose which ones to get.
- **You can choose which version of MFA aligns your recording**, under the alignment step's Advanced options. The menu lists every version installed on the server and says what's known to be wrong with each. The command-line version (`main.py`) has a matching `--mfa-version` option. The processing log now gives the version with the other settings, and its offline instructions start with installing that same version. (Server: this needs a new conda environment. See "Offering more than one version of MFA" in `SERVER_SETUP.md`. Until it exists, the site keeps using 3.3.9.)
- Uploaded rules files are checked when you submit, and a problem is explained by rule number. They're included in the download, and reference files are deleted with the audio. The processing log records every setting, and the formants help page explains each one.
### Changed
- **Recordings are now aligned with MFA 3.4.5 instead of 3.3.9.** A bug in 3.3.9 skipped MFA's second alignment pass, the one that adapts to the speaker's voice. So the same recording can come out slightly different than before: on two test recordings, 31 of 725 vowels had an edge move by more than 20 ms. Of the 517 vowels measured both ways, 377 changed by less than 10 Hz in both F1 and F2, and 23 changed by more than 100 Hz in F2. To match results from version 0.19.0 or earlier, choose MFA 3.3.9 in the new menu.
- **The "Fine tune" checkbox is grayed out for versions of MFA where it does nothing**, which includes both 3.3.9 and 3.4.5, because of [a bug in MFA](https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner/issues/978). If you checked it on the website before, it had no effect. The alignment help page no longer says it makes boundaries more accurate.
- With MFA 3.4 and later, times in the aligned TextGrid are rounded to the millisecond. MFA writes 8.81 as 8.809999, a tiny difference that decided which vowels exactly 50 ms long were measured.
- **new-fave now steers front vowels toward higher formant ceilings and back vowels toward lower ones by default**, as its own command line does. Previous versions of VoxHumana had this option off, so the same recording can give different measurements than before. In our tests most vowels changed by less than 10 Hz, and the largest changes corrected mistracked vowels. To measure the way earlier versions did, uncheck "Use what's expected of front and back vowels" under the formant step's Advanced options.
- **Words like *father*, *spa*, *calm*, *taco*, and *Utah* are now labeled `ah` in new-fave's output for English, instead of `o` like *cot*.** new-fave's Labov-style rules have always meant to do this, but they list the words in capitals, and MFA writes words in lowercase, so they never matched. VoxHumana now uses a copy of the rules that ignores case, with and without "Treat vowels and following liquids as single units." It also covers *fathers*, which new-fave's list leaves out by mistake (it has *father* twice). To compare with earlier results, treat `ah` as `o`. Since new-fave compares vowels that share a label, a few others can move slightly: in our tests, 14 of 1,692 vowels changed by more than 10 Hz, and none by more than 75 Hz.
- The README's instructions for running VoxHumana locally now cover everything it needs: uv, ffmpeg, Praat, and the MFA conda environment and models.
- The processing-time estimates are refitted to the current server (6 CPU cores since Dec 3), using its 493 successful jobs so far. The old ones, from the 2-core server, were about twice too long for files over a minute, and three times too long for Turbo. The queue orders jobs by these estimates, so its order may shift slightly. The User Guide and FAQ give the new typical times: about 40 minutes for a 60-minute interview with the default Small model.
- The Whisper model menu no longer says Turbo is "~3× slower." That holds for transcription alone, but aligning and measuring vowels take the same time with either model, so a whole job takes well under three times as long, which didn't match the new estimates. The Whisper help instead gives how long each model takes to transcribe a 1-hour recording on the current server.
- The numeric new-fave fields are checked before the upload starts, with the problem shown next to the field. A formant ceiling or number of formants that wasn't a number used to cause a server error.
### Removed
- The "Include vowels during overlapping speech" checkbox. It never did anything: new-fave finds overlaps by comparing speakers' tiers, and VoxHumana gives it one speaker per recording.
### Fixed
- Some processing logs gave MFA's version as "unknown." VoxHumana asked MFA for it at the end of each job and gave up after 15 seconds, which was most likely too short when the server was busy. It now reads the version from conda's records, which is instant.
- The offline MFA command in the processing log gives the full path to the model that guesses pronunciations. It gave only the model's name, which older versions of MFA don't accept.
- Long Advanced panels are no longer cut off partway down the form.
- The User Guide and FAQ now describe the new-fave output files you really get. They named a `results.csv` file and normalized values that don't exist.
- The script in the processing log for repeating a new-fave run yourself now gives the same results as the job. It passed new-fave the downloaded TextGrid as is, whose tiers are in a different order than new-fave expects, so it measured whole words instead of vowels.
- **MP3 measurements were shifted.** The Praat that new-fave and FAVE-extract measure formants with reads MP3 files about 35 ms late: it ignores the encoder delay stored in the file, which Whisper and MFA account for. So every vowel in an MP3 upload was measured about 35 ms away from where MFA aligned it. On a test file, F2 was off by a median of 236 Hz. MP3 uploads are now converted to WAV on upload, like M4A and OGG already were, so every step reads the same audio. Results from MP3 files processed before this version should be rerun. WAV, FLAC, and AIFF were never affected.
- **Stereo files with speech on the right channel.** MFA aligns only the first (left) channel of a stereo file, while Whisper and the formant measurement hear both channels mixed. Speech recorded only on the right channel, or one speaker per channel as in many interview setups, was aligned against the wrong audio. On a test file with one speaker per channel, MFA aligned 9 of 246 words. MFA now gets the same mono mix the other steps hear, and that file aligns fully. Stereo files with the same audio on both channels were never affected.
- A stereo file whose channels cancel out when mixed (one channel's polarity inverted) is now refused when you submit it, with an explanation and how to fix it. Before, Whisper transcribed near-silence and the job failed later with a vague error.
- When a file is refused at submit (one VoxHumana can't read, say), the error screen no longer offers "Download partial results" or asks for a Job ID that doesn't exist. It lists the file you picked instead.
- The command-line version (`main.py`) now converts MP3, M4A, and OGG files to WAV first and checks stereo phase, the same way the website does.
- After an update, browsers could keep using their cached copy of the page's stylesheet, so new parts of the page showed up unstyled. The stylesheet's address now includes a tag that changes whenever the file does.
- When a recording has no vowels long enough for new-fave to measure, the job now says so instead of failing with "Something went wrong while extracting vowel formants." The message gives the length of the longest vowel and the cutoff that applied, and points to the Minimum vowel duration option when lowering it could help. A recording with no vowels at all (or an uploaded TextGrid whose phone labels don't match the selected language) gets its own explanation. This mostly affects very short clips or ones with little speech; with silent audio, Whisper sometimes transcribes a stray word whose one vowel is too short to measure.

## [0.19.0] - 2026-12-16
### Added
- A "Minimum vowel duration" option for new-fave, under the formant step's Advanced options. Enter a number of milliseconds (40 or more) to measure every vowel at least that long. By default new-fave skips vowels under 50 ms, and because of floating-point rounding it also skips about half of the vowels that are exactly 50 ms long; entering 50 keeps all of them. The setting is recorded in the processing log and in the reproduction code.
- The formants help page explains the 50 ms cutoff, and why vowels under 40 ms can't be measured with new-fave at all.
### Fixed
- M4A uploads now work. MFA skips .m4a files, so every M4A job failed at the alignment step with "There were no files found for this corpus"; the Praat that new-fave uses can't open them (or OGG files) either. M4A and OGG uploads are now converted to WAV with ffmpeg on upload, keeping the original sample rate and channels, and the processing log says so and gives the ffmpeg command. .aif uploads are saved as .aiff (the same format), since MFA skipped those too.
- The help pages no longer list AAC as an accepted format (.aac uploads have been rejected since 0.18.3), and now list AIFF.
- Uploaded TextGrids saved by Praat as UTF-16 (which Praat does whenever a label has IPA or other non-ASCII characters) are now accepted. They used to fail with "'utf-8' codec can't decode byte 0xfe". The file is converted to UTF-8 on upload, for every step that takes an uploaded TextGrid, including FAVE-extract and new-fave.
- The "server sent back something other than a normal response" error now shows the HTTP status and the start of what came back, lists the likely causes (a timeout, a problem with one particular file or setting, or a busy server), and says what to email in if it keeps happening. It used to blame only a proxy or connection timeout, but a crash inside VoxHumana produces the same error. These failures happen before a job ID exists, so the status and time are what's needed to find them in the server log.

## [0.18.3] - 2026-10-06
### Security
- Uploaded audio is now checked on the server. It must have a supported extension (.wav, .mp3, .flac, .m4a, .ogg, .aiff, .aif) and actually decode as audio, or it's rejected immediately and nothing is kept. Previously any file was saved and queued, then failed later in Whisper.
- Error messages no longer include internal details such as tool output, server file paths, or software versions. Problems you can fix (no speech detected, wrong TextGrid tiers, bad phone symbols, timeouts) still get a specific message; anything else says which step failed, and the details go to the server's error log. The "Download partial results" zip no longer includes that log.
- Browser-internal job status responses no longer include the job's download token. 

## [0.18.2] - 2026-10-05
### Added
- Two additional cores added to processing on the server, which allows for greater speed and processing multiple jobs in parallel.
- Two queues that run at the same time: a transcription queue (Whisper) and an alignment queue (MFA and formant extraction), each with the same fair-share ordering. While one job is in Whisper, another can be aligned, and jobs that skip Whisper (uploaded TextGrids) go straight to the alignment queue instead of waiting behind long transcriptions.
- Core sharing between the two queues. While Whisper is running, the alignment queue gets 1 core and Whisper gets the rest. When the alignment queue is idle, Whisper borrows that core back, re-checking before each 30-second window. When nothing needs Whisper, alignment steps may use every core.
- Each job's server log now records the server's core count, memory, whether the two-queue pipeline was on, and how long the job waited between queues, so time estimates can be refit per hardware setup.
- The admin page shows which queue each job is in, and how many cores Whisper is currently using.
### Changed
- Servers with fewer than 3 cores keep the old single queue (each job runs start to finish). `VXH_PIPELINE=0/1` and `VXH_CPU_CORES` override the automatic choice.

## [0.18.1] - 2026-10-05
### Added
- Users can cancel their own job, whether it's waiting or already running, from the processing screen, and the admin can cancel any job from the admin page. A running job stops within a few seconds, even partway through Whisper, and the uploaded file is deleted.
- The admin queue view now shows each job's audio length and which steps (Whisper and model, MFA, new-fave/FAVE-extract) it will run.
- The admin queue table can be sorted by any column, and shows each job's estimated processing time (plus time left for the running job).
### Changed
- Whisper **Small** is now the default model. On the VoxHumana server, Small transcribes in about 0.8× the recording's length, versus about 2.7× plus ~4.5 minutes of startup for Turbo. This should increase processing speed and reduce the queue and wait times.
- Processing-time estimates (used to order the queue) are now fitted to real timings from the server's job logs instead of rough guesses.
- The admin page is wider so the whole queue table fits.
- New wording for the queue note beside Submit. During an active class window, it also tells people without the code how long class jobs will take priority.
- The Submit button now says "Adding to queue…" after the upload reaches 100%, instead of sitting on "100%" while the server saves the file.
- Whisper, MFA, and formant extraction now each run in their own process. This makes cancelling possible and keeps the web server responsive while a job runs. A server restart now stops the running job immediately instead of waiting for it to finish.

## [0.18.0] - 2026-10-04
### Added
- A note saying that it's still in beta-testing mode.
- voxhumana.ling@gmail.com as a dedicated place for VxH correspondence.
- Fair-share job queue. Instead of first-come, first-served, the next job goes to whoever has used the least processing time recently, with each person's shorter (or non-Whisper) files first. One heavy user can no longer block everyone else. Anyone who hasn't had a turn in 24 hours goes next.
- Class codes. An instructor's code puts their students' jobs ahead of the regular queue during a set time window. Codes are created on a new password-protected admin page (`/admin`), which also shows the current queue.
### Changed
- Queue messages now say how many jobs are ahead of yours. The note beside Submit shows how many jobs are running and waiting, and from how many people.

## [0.17.1] - 2026-10-01
### Fixed
- Fixed a crash introduced in 0.17.0: "Let MFA guess" out-of-vocabulary handling (the default) was passing `--g2p_model_path` to MFA unconditionally, which fails outright if the server doesn't have that G2P model downloaded, and even once downloaded was passing the model's bare name instead of its file path, which MFA also rejects. Alignment now checks the model is actually installed before using it, and falls back to the old no-op behavior if not, instead of failing every job.

## [0.17.0] - 2026-09-30
### Added
- Ability to customize the dictionary that MFA uses and handle out of dictionary words. The default is for MFA to guess. But you can upload a custom dictionary file that can substitute or merge with the existing one, or if there are one-off words that you want to add, you can type those in manually. 
- Display the queue length at the bottom of the submit page so that people can see the current status.

## [0.16.5] - 2026-09-24
### Removed
- A trivial change to check deployment

## [0.16.4] - 2026-09-18
### Added
- A trivial change to check deployment.

## [0.16.3] - 2026-09-15
### Fixed
- Added robustness to trailing newline characters by changing from "short" to "long" TextGrids in backend. Added note about being careful with pasted text in transcriptions. (Thanks, Peggy!)

## [0.16.2] - 2026-09-15
### Added
- Visual cues when uploading large files in the upload button.
- Citation information to LSA talk.

## [0.16.1] - 2026-09-07
### Added 
- Minor visual changes like moving non-required elements to advanced options

## [0.16.0] - 2026-09-04
- Added fun pipe-organ--themed loading messages

## [0.15.0] - 2026-08-29
### Added
- The ability to run FAVE-extract, which is what DARLA used, as an optional legacy alternative to new-fave in the Extract step. This is only available for English. 

## [0.14.5] - 2026-08-10
### Added
- File size and file duration information to internal logs so I can get a better idea of how long jobs take as a function of their duration. (This will eventually feed into a guess for how long the queue will be.)
- IP addresses and how users access VoxHumana now stored in internal logs so that I can spot potential bots or malicious users.
- VoxHumana version number now expoted as well.

## [0.14.4] - 2026-08-06
### Fixed
- Jobs that ended in errors and jobs that were otherwise Xed out do not continue to reload when a new tab/page is opened. Unfinished jobs and finished jobs that haven't been Xed out remain in case of accidental or premature closure.

## [0.14.3] - 2026-07-30 (BETA)
- This is the version of the first live test and what the first beta testers initially saw on August 5, 2026.
### Fixed
- Trager & Bloch codes for preliquids now use capitals (e.g. "iyL", "iyR") instead of lowercase to avoid clash with existing codes like "iyr".

## [0.14.2] - 2026-07-29
### Fixed
- Preliquids now return results in Trager & Bloch rather than ARPABET to make it more consistent with the nonpreliquid option. 

## [0.14.1] - 2026-07-27
### Fixed
- Some issues with batch file uploads not displaying information.
- Cut down on processing time on batch file uploads.

## [0.13.0] - 2026-07-24
### Added
- When uploading a TextGrid to MFA, users can now specify which tier to use.
- Upload files for multiple jobs at once.
### Fixed
- Correct version number displayed at the bottom of the app. 

## [0.12.0] - 2026-07-23
### Added
- In English analyses, prelaterals and prerhotics can be combined with their following liquids in new-fave analysis.

## [0.11.0] - 2026-07-22
### Added
- new-fave formant extraction for French, German, and Portuguese (previously English and Spanish only)
- Queue information to the UI and logs
- Version of the Whisper output that has time stamps and line breaks
- Whisper utterance tier to MFA's TextGrid, yielding a three-tier TextGrid with phonemes, words, utterances. 
- Ability to specify tiers when doing new-fave only.

## [0.10.1] - 2026-06-17
### Fixed
- Removed hard-coded paths to make it run on the server. 

## [0.10.0] - 2026-06-16
### Added
- If the job crashes, you can still download whatever files were produced.
- Show name of the file on the download screen. (Useful if you've got multiple going.)
- Play a sound when the job finishes.

## [0.9.0] - 2026-06-12
### Added 
- new-fave in Spanish
- information about position in line when multiple jobs are in the queue

## [0.8.0] - 2026-06-09
### Added 
- Support for Spanish, French, German, and Portuguese for the Whisper and MFA steps

## [0.7.0] - 2026-06-02
### Added
- Trolley feature: users can now enter or exit the pipeline at any stage (e.g., start from an existing TextGrid, or stop after transcription)
### Fixed
- Bug fixes in output from extract-only runs
- Reset user options on job reset to prevent unexpected reprocessing
- Warning shown for invalid stage combinations
- Clearer error message when required files are not submitted

## [0.6.0] - 2025-06-02
### Added
- Server automatically deletes job files after 72 hours
- Detailed log file written out per job for debugging
- Out-of-vocabulary (OOV) file returned to users after alignment
- Job IDs replaced with organ stop combinations (from the SLC Tabernacle organ)
### Fixed
- Orphaned audio files are scanned and removed at job completion

## [0.5.0] - 2025-05-26
### Added
- Configurable parameters for Whisper, MFA, and new-fave via `ft_config.yml`
- FastTrack citation added to output

## [0.4.0] - 2025-05-26
### Added
- Contextual help drawers throughout the UI
- Documentation tab panels
- Clarified UI prompts and instructions

## [0.3.0] - 2025-05-26
### Added
- Per-job MFA temp directory isolation
- File size limit raised to 1 GB with user-facing guidance
### Fixed
- Whisper segment boundaries clamped to audio duration
- MFA alignment step now includes timeout and proper process cleanup
- TextGrid glob results sorted; error raised on unexpected multiples
- Error responses sanitized; error screen UX improved
- Large intermediate files cleaned up after each pipeline run

## [0.2.0] - 2026-05-26
### Added
- First working UI (FastAPI + web frontend)
- Full pipeline: Whisper transcription → MFA alignment → new-fave formant extraction
- Single-command pipeline runner

## [0.1.0] - 2026-05-16
### Added
- Initial project setup
- README with project background
- Whisper portion implemented. 
- Convert Whisper output to TextGrid.
