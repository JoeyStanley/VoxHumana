### What is forced alignment?

Forced alignment maps a transcript to an audio file. It finds the precise start and end time
of every word and every speech sound within each word. VoxHumana needs phone-level timing to
measure formants at the right point in each vowel. This must be in the form of a Praat TextGrid.

### Montreal Forced Aligner

MFA is the standard forced alignment tool in linguistics research. It uses an acoustic model
(a statistical description of how sounds are produced) paired with a pronunciation dictionary.

### Acoustic model

The default model, **english_us_arpa**, is trained on American English and works well for most
North American data. There are also models for French, German, Portuguese, and Spanish, which
aren't tied to a particular variety. Choosing a **Language** in the Transcribe step picks the
matching model and dictionary for you. See
[What languages are supported?](#faq/languages) for more about each model.

### Dictionary

Maps each word to a sequence of phonemes. The dictionary must match the acoustic model — leave
this on the default unless you have a custom dictionary for your specific data.

### MFA version (Advanced)

Leave this on the default unless you need to match earlier results. The menu lists every version
of MFA installed on the server:

- **3.4.5 (default)** aligns each recording twice, and the second pass adapts to the speaker's
  voice.
- **3.3.9** is what the VoxHumana website used through version 0.19.0. A bug in it
  ([issue 974](https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner/issues/974)) skips
  that second pass, so some boundaries differ. Choose it if you want to add recordings to a set you
  processed earlier and need them all aligned the same way.

The processing log in your download says which version was used. (A few older ones say "unknown";
the website was using 3.3.9 then.) If you mix versions in one study, mention it in your methods, or
rerun the earlier recordings.

### Fine tune (Advanced)

Toggles MFA's `--fine_tune` flag, an extra pass that shifts each boundary by a few milliseconds
after the main alignment. **It's grayed out for versions of MFA where it does nothing**, which
is every version since 3.3.5, because of
[a bug in MFA](https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner/issues/978). If you
checked it on the VoxHumana website before, your results are the same as if you hadn't.

### Note on accuracy

Minor transcription errors rarely affect alignment quality. Words not found in the dictionary
get a guessed pronunciation, which is slightly less reliable. (In Spanish and Portuguese, they're
left unaligned unless you add their pronunciations under Advanced options.) If alignment looks off, inspect
the TextGrid in Praat alongside your audio.
