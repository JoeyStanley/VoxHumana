## Automated sociophonetic analysis

VoxHumana (VxH) is a web-based pipeline for processing sociolinguistic speech recordings.
With just a few clicks, VxH will transcribe your audio, force-align it, and extract vowel formant
measurements for you automatically. In a short time, you can go from raw audio to a spreadsheet
of formant measurements without having to download software or code anything yourself.

### The pipeline

Currently, every recording submitted to VxH goes through three steps:

1. **Transcription** — [Whisper](https://openai.com/index/whisper/) converts your audio to text with word-level timestamps.
2. **Forced alignment** — [Montreal Forced Aligner (MFA)](https://montreal-forced-aligner.readthedocs.io) gets the start and end time of every word and phoneme.
3. **Formant extraction** — [new-fave](https://forced-alignment-and-vowel-extraction.github.io/new-fave/) measures F1, F2, F3, and F4 for every vowel token.

The result is multiple CSV files of vowel measurements ready for analysis in R, Python, or other statistical software.

### Comparison to DARLA

VxH is a [spiritual sucessor](https://en.wikipedia.org/wiki/Spiritual_successor)
to the now-defunct [DARLA](http://darla.dartmouth.edu). It is clearly inspired by DARLA and seeks to replicate
much of its functionality. However, the creators of DARLA were not involved in the development of VxH (outside of playing a small consulting role) and it is an independent development by me, Joey Stanley.

Here are some key differences between VxH and DARLA:

- Transcriptions are now done using Whisper instead of an in-house system, YouTube, or [BedWord](https://www.degruyterbrill.com/document/doi/10.1515/lingvan-2023-0073/html).
- Formant extractions are done using new-fave, the modern successor to [FAVE-Extract](https://github.com/JoFrhwld/FAVE).
- VxH is fully open-source; everything is available on [GitHub](https://github.com/JoeyStanley/VoxHumana), which means you can download it and use it offline if you have the necessary software.

### The name

*Vox Humana* (I pronounce it [ˈvɑks uˈmɑnə]) is Latin for "human voice". It is also the name of a classic pipe organ stop. This organ motif appears in several places in VxH. The color palette is inspired by the façade of [Salt Lake Tabernacle organ](https://en.wikipedia.org/wiki/Salt_Lake_Tabernacle_organ). This theme is shared with [Pipeline](https://stanley.byu.edu/pipeline/), another web-based tool that takes the output of VxH and creates interactive vowel plots. 

I chose the organ theme in part because of the play on words with *Vox Humana* but also because I play the organ and I wanted to add a personal flair to this tool. *VoxHumana* was a natural choice for the name of a project because it intersects nerdy organ knowledge with the phonetics; you can learn more about the Vox Humana organ stop [here](http://www.organstops.org/v/VoxHumana.html).

For what it's worth, the official name of the software is *VoxHumana*, one word with CamelCase. I chose to squish it down to one word to help reduce the word count in abstracts and space in posters. 

### AI disclosure

Much of the code for VxH was written using [Claude](https://claude.ai/) by [Anthropic](https://www.anthropic.com). This includes pretty much all of the back-end, the UI, and documentation. Any Praat script that VxH uses under-the-hood was written by me. I've also written most of the documentation. 

I used AI to write VxH because I knew this software needed to be done in Python, but I never learend to code in Python. It's the natural choice because the software that goes into VxH—Whisper, MFA, and new-fave—are all easily accessible in Python. I felt that there was great need for a replacement for DARLA. Ideally, I would learn Python well enough to code everything by hand or hire someone else to do so. But I do not have the time or resources for those options, and the growing pressure for a tool like this means the field couldn't wait. 

Transcription in VoxHumana is done using Whisper, which is an AI tool. However, all processing happens on BYU's servers and your files are [not being sent to OpenAI](#faq/openai). 

I acknowledge that some users may feel uncomfortable with this use of AI; I recognize your concerns. Please make the best choice for you and your data. 

### About the project

VoxHumana is developed and maintained by [Joey Stanley](https://joeystanley.com), associate professor in the [linguistics department](https://ling.byu.edu) at [Brigham Young University](https://www.byu.edu). Please send questions and bug reports to [voxhumana.ling@gmail.com](mailto:voxhumana.ling@gmail.com).
