## User guide

### What you need

To use VoxHumana, you don't need to install anything to your computer because everything is handled within your web browser. All you need to get started is an audio file (WAV, MP3, FLAC, M4A, OGG, AIFF) up to 1 GB.

### Step 1: Upload your audio

Drag and drop your file onto the upload zone, or click it to browse. If the file is too large, you'll have to split it. See [here](#faq/large-files) for tips on how to split a file using Praat or Audacity.

### Step 2: Configure transcription

Set **Language** to the language spoken in your recording (the default is English). This also picks the matching alignment model and dictionary. 

Then choose a **Whisper model**: Small is the default because it is the fastest on the VoxHumana server. Turbo is more accurate but slower. See the **?** button for a full speed–accuracy comparison.

### Step 3: Configure alignment

If you're new to phonetic processing, you can leave the alignment settings as they are. Just make sure that the acoustic model and dictionary match the audio's language. See the **?** button for an explanation of what forced alignment does and when you might need different settings.

People familiar with the Montreal Forced Aligner (MFA) may want to configure the alignment. Click on the "advanced options." VoxHumana has multiple versions of MFA that you can toggle between. You can also customize the dictionary and how MFA handles Out-of-Vocabulary items. 

### Step 4: Configure formant extraction

By default, VoxHumana measures vowels with **new-fave**, which finds a suitable formant ceiling for each vowel on its own. You don't need to set anything here, and the defaults are a good place to start. 

If you want more control, open **Advanced options**, which contains nearly all of the configurations allowed by new-fave. 

- **Vowel transcription:** Labov-style classes (the default for English), Philadelphia classes, MFA's own labels, or your own rules.
- **Extraction points:** by default, about a third of the way through most vowels. You can choose a different point or upload your own rules.
- **Comparison settings:** how new-fave decides between possible measurements of a vowel.
- **FastTrack settings:** technical settings, such as the range of formant ceilings to try, the number of formants, and the shortest vowel to measure.
- **Output settings:** which files to include in your download.

See the **?** button for an explanation of every setting. You can read more about these settings in new-fave's [documentation](https://forced-alignment-and-vowel-extraction.github.io/new-fave/). 

The other extraction method, **FAVE-extract**, is there for comparing with older FAVE or DARLA results. It only works for English, and you'll need to choose a voice type (high or low). 

The one setting that is unique to VoxHumana is the one that treats vowels and following liquids as single units. This will find sequences like IY1 + L in words like *feel*, remove the boundary between them, label it IYL1, and will tell new-fave to extract formants from that segment as if it were a vowel. 

### Step 5: Submit and wait

Click **Submit** and keep the tab open until your file finishes uploading. After that, you can [close it](#faq/closed-tab) and come back later in the same browser. Once you pick a file, the page estimates how long it will wait in the queue and how long it will take to process, based on its length, the Whisper model, and which steps are on. While it runs, the page (and the browser tab's title) shows about how much time is left. A 60-minute interview takes roughly 40 minutes with the default Small model. The estimates are rough: a job can finish in a little over half the estimated time, or take half again as long. The page updates automatically when results are ready.

### Output files

Your download is a ZIP file that contains all the output that Whisper, MFA, and new-fave provide you, plus a log with information about the job that you just finished. Beginners will probably only need one or two files.

* If you just want a plain transcription, go to the folder called `whisper_output` and find the file that ends in `_lines.txt`. 
* If you want a sentence-level transcription to view and edit in Praat, see `whisper_output` and find the other `.txt` file. 
* If you want to examine the word- and phoneme-level transcription, go to the `mfa_output` folder and find the `.TextGrid` file.
* If you want to view the spreadsheet of formant measurements, go to `newfave_output` and find the file ending in `_points.csv`.

For more information on these and other output files, see the [FAQs](#faq/output-files). 

### Other questions?

The **?** buttons on the upload page have lots of detail on the submission options. The [FAQs](#faq) also have many more details about what goes on under-the-hood, troubleshooting, and other information about VoxHumana.