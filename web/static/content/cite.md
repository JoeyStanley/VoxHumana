## How to cite

If you use VoxHumana in published research, please cite both the tool itself and the underlying components that you used to do the work. Verify all citations before submission since software versions and publication details may change.

### VoxHumana

> Joey Stanley (2026). *VoxHumana* [Computer software]. Zenodo. <https://doi.org/10.5281/zenodo.25792524>

Please also give the version you used when you mention VoxHumana in your text, like in the examples below. You can find it in the `processing_log.txt` file that comes with your results.

### Whisper

OpenAI's automatic speech recognition model, used for transcription.

> Radford, Alec, Jong Wook Kim, Tao Xu, Greg Brockman, Christine McLeavey, & Ilya Sutskever (2022). Robust speech recognition via large-scale weak supervision. *Proceedings of the 40th International Conference on Machine Learning (ICML).* <https://arxiv.org/abs/2212.04356>

The output of Whisper is converted into a Praat TextGrid using the [TextGridTools](https://textgridtools.readthedocs.io/en/stable/index.html) package in Python.

> Buschmeier, Hendrik and Marcin Włodarczak (2013). TextGridTools: A TextGrid Processing and Analysis Toolkit for Python. In Petra Wagner (ed.) *Tagungsband der 24. Konferenz zur Elektronischen Sprachsignalverarbeitung (ESSV 2013)*. Dresden: TUDpress, pp. 152-157. <https://pub.uni-bielefeld.de/download/2561620/2563287>

### Montreal Forced Aligner (MFA)

Used for forced alignment to produce word- and phone-level timing.

> McAuliffe, Michael, Michaela Socolof, Sarah Mihuc, Michael Wagner, and Morgan Sonderegger (2017). Montreal Forced Aligner: trainable text-speech alignment using Kaldi. In *Proceedings of the 18th Conference of the International Speech Communication Association*. DOI: [10.21437/Interspeech.2017-1386](https://www.isca-archive.org/interspeech_2017/mcauliffe17_interspeech.html)

### new-fave

Used for vowel formant extraction.

> Josef Fruehwald (2025). Forced-Alignment-and-Vowel-Extraction/new-fave: v1.3.0 [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.15730758

new-fave uses [Fast Track](https://github.com/santiagobarreda/FastTrack) to help with formant extraction. 

> Barreda, Santiago. (2021). Fast Track: fast (nearly) automatic formant-tracking using Praat. *Linguistics Vanguard*, 7(1). <https://doi.org/10.1515/lingvan-2020-0051>

Both new-fave and Fast Track use [Praat](https://www.praat.org) for acoustic measurements. If your work depends on Praat directly, you may also wish to cite:

> Paul Boersma, David Weenink, & Anastasia Shchupak (2026). Praat: doing phonetics by computer [Computer program]. Version 6.4.67, retrieved 21 May 2026 from https://praat.org.

### FAVE-extract

If you chose FAVE-extract instead of new-fave for vowel formant extraction, cite this instead of new-fave and Fast Track.

> Rosenfelder, Ingrid, Josef Fruehwald, Christian Brickhouse, Keelan Evanini, Scott Seyfarth, Kyle Gorman, Hilary Prichard, & Jiahong Yuan (2022). FAVE (Forced Alignment and Vowel Extraction) Program Suite [Computer software]. <https://github.com/JoFrhwld/FAVE>

## Example prose

Here is an example of how to incorporate all these citations in a natural way:

> Audio for this study was automatically processed using VoxHumana v1.0.0 (Stanley 2026). First, audio was transcribed using Whisper (Radford et al. 2022) and converted into Praat TextGrids using TextGridTools (Buschmeier & Włodarczak 2013). These transcriptions were then force-aligned using the Montreal Forced Aligner (McAuliffe et al. 2017). Vowel formant measurements were then extracted using new-fave (Fruehwald 2025), which uses Fast Track (Barreda 2021). 

If you adjusted some of the settings, it's good to be clear about what you did. Here's an example of how some of those adjustments could be worded:

> Audio for this study was transcribed using Turbo model of Whisper (Radford et al. 2022) and converted into Praat TextGrids using TextGridTools (Buschmeier & Włodarczak 2013). Transcriptions were then manually checked for accuracy. They were then forced aligned using the Montreal Forced Aligner (McAuliffe et al. 2017) using a custom dictionary which we created [insert details here]. From there, the audio and phoneme-level transcriptions were then processed with new-fave (Fruehwald 2025) using default settings except we extracted vowel formant measurements at midpoints instead of 1/3 of the way through the vowel, we raised the lowest formant ceiling from 3000Hz to 3500Hz, and we changed the number of ceilings to try from 40 to 50. Other than the checking the transcriptions, all this processing was done using VoxHumana v1.0.0 (Stanley 2026).
