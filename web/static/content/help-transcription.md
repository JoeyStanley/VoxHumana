### About Whisper

Whisper is OpenAI's automatic speech recognition system, trained on 680,000 hours of
multilingual audio. It handles accents and background noise better than many other systems, but it
isn't equally accurate for everyone. Accuracy varies by accent, dialect, and demographic group, and
Whisper sometimes writes words that nobody said, so check your transcript, especially if your
speakers use a nonstandard variety. OpenAI's
[model card](https://github.com/openai/whisper/blob/main/model-card.md) has more about its limitations.

### Language

VoxHumana can transcribe, force-align, and extract formants from recordings in English, French, German,
Portuguese, and Spanish, with more languages coming soon. (FAVE-extract, the older of the two formant
extractors, only works for English.) See [What languages are supported?](#faq/languages) for more.

### Transcription hint

This is an optional textbox that primes Whisper before transcription begins. Use it to
improve accuracy on names, places, or unusual vocabulary that Whisper might otherwise mishear:

- Speaker or interviewer names (e.g. *"Interviewer: Sarah. Participant: MecKenzie."*)
- Location or community (e.g. *"Heber, Utah; Buena Vista, Virginia"*)
- Topic keywords or unusual words (e.g. *"oystering, longshoreman, pyroclastic"*)
- Variety-specific spellings you want Whisper to prefer

### Model size

- **Small** (default) — Fastest option: on the VoxHumana server, about 20 minutes to transcribe a 1-hour recording. Accuracy degrades noticeably on nonstandard speech, so check the transcript, or choose Turbo if accuracy matters more than speed.
- **Turbo** — Nearly as accurate as Large, but slower: about an hour to transcribe a 1-hour recording on the server.
- **Medium** — A middle ground between Small and Large.
- **Large** — Most accurate, and by far the slowest. Worth trying only if Turbo produces problematic transcripts.

The VoxHumana server runs Whisper on its CPU (no GPU), which is why Small is the default. If you run VoxHumana on your own machine with a GPU, Whisper is 5–10× faster and Turbo is a good choice.

### Carry context across chunks (Advanced)

Whisper processes audio in 30-second chunks. When this option is checked (the default),
each chunk is fed the text from the previous chunk as context. This means that names stay consistently
spelled, sentences flow naturally across boundaries, and the transcription stays coherent
over a long recording.

Turn it off when context between chunks isn't useful or could cause problems:

- **Wordlists or elicitation tasks**: Since each item is independent, carrying context from the
  previous item adds noise rather than signal.
- **Short audio files**: There is little or no overlap between chunks anyway.
- **Repetition loops**: If a transcript comes back with a passage repeated many times,
  Whisper got stuck in a feedback loop. Unchecking this and resubmitting will reset the
  model every 30 seconds and usually clears it up.
