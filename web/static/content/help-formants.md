### What are formants?

Formants are resonant frequencies of the vocal tract. The first two, F1 and F2, are the
primary acoustic cues to vowel quality: F1 correlates with vowel height (low vs. high) and
F2 with backness (front vs. back). 

### Extraction method: new-fave vs. FAVE-extract

VoxHumana offers two formant-extraction engines:

- **new-fave (default)** — a modern, actively developed extractor. Works with English,
  Spanish, French, German, and Portuguese. Recommended for most use.
- **FAVE-extract (legacy, DARLA-style)** — the original FAVE/DARLA vowel-formant algorithm,
  kept for comparison and reproducibility with older FAVE- or DARLA-based work. English
  only. See "FAVE-extract" below for what it needs and how it differs.

### new-fave and FastTrack

new-fave measures formants using [FastTrack](https://github.com/santiagobarreda/FastTrack), 
which works differently from classic FAVE. Rather than applying a single fixed formant 
ceiling, FastTrack tries a range of candidate ceilings and selects the one that produces the 
most internally consistent formant tracks. This makes it more robust across speakers without 
manual by-speaker tuning.

### Vowel labels (Advanced)

new-fave relabels MFA's vowels before measuring them. The label ends up in the `label` column of
the output, and it also matters for the measurements: new-fave compares each vowel with the
speaker's others that have the same label, and FAVE's measurement-point rules go by label too.

- **Labov-style classes (default for English):** labels like `iy`, `ay0`, and `owF`, which split
  some vowels by context. Words like *father*, *spa*, *calm*, *taco*, and *Utah* get `ah`, apart
  from the `o` in *cot*. Previous versions of VoxHumana, through 0.19.0, labeled them `o` too.
- **Philadelphia classes (English only):** new-fave's rules for Philadelphia English. Most labels
  are the same as the Labov-style ones. The main difference is that short-a is split into tense
  `aeh` (*mad*, *ham*), lax `ae` (*sad*, *cat*), and `aeBR` for words and contexts kept apart from
  both (*and*, *math*, *pal*). *Few* and *dew* get `iw`, and the vowel in *cup* is written `uh`
  instead of `ʌ`. This can't be combined with "Treat vowels and following liquids as single units."
- **MFA's own labels:** no relabeling, so English vowels stay `IY1`, `AY1`, and so on. This is
  the default for the other languages. FAVE's measurement-point rules don't recognize these
  labels, so every vowel is then measured 1/3 of the way through.
- **My rules first, then the default:** upload your own rules. They're tried before the default
  ones, and the first rule that matches a vowel is used, so you only need to write the exceptions.
- **Only my rules:** your file replaces the default rules. A vowel that none of your rules match
  keeps MFA's label.

Capitalization doesn't matter for words. new-fave's own word lists are in capitals, which never
match MFA's lowercase words, so VoxHumana uses copies of its rules that ignore case. They're in
`pipeline/resources/` in VoxHumana's GitHub repository, as `en_labov_recode.yml` and
`en_phila_recode.yml`.

A rules file is a `.yml` file in
[fave-recode](https://forced-alignment-and-vowel-extraction.github.io/fave-recode/) format. This
one gives short-a before a nasal its own label:

```yaml
- rule: short-a before nasals
  conditions:
    - attribute: label
      relation: rematches
      set: "AE"
    - attribute: fol.label
      relation: in
      set: [M, N, NG]
  return: aeN
```

To write a rule about particular words, use the attribute `inword.label`. VoxHumana ignores
capitalization there, so `mad` and `MAD` work the same. Phone labels like `AE1` still have to match
exactly.

VoxHumana checks the file when you submit it and tells you which rule has a problem. For safety,
`return` can only be a plain label (or `{label}`, the original one), and very complex regular
expressions are refused. Your rules are saved in the download under `newfave_settings/`, as
VoxHumana ran them: conditions about words are rewritten there as regular expressions starting with
`(?i)`, which is what makes them ignore case.

### Treat vowels and following liquids as single units (Advanced, English only)

For analyzing prelateral or prerhotic vowels (e.g. the vowel in *pull* or *pour*), it's often
more useful to measure formants across the whole vowel+liquid sequence rather than just the
vowel portion alone. When checked, a Praat script runs on a copy of the aligned TextGrid before
new-fave: it adds a new phone-level tier, **phones - combined - liquids**, alongside the existing
tiers. That new tier starts as a copy of the phone tier, but any word-internal vowel immediately
followed by an "L" or "R" has its interval merged with that liquid into a single combined
interval, with the stress marker moved to the end. For example, in the word *pull*,
"P + UH1 + L" becomes "P + UHL1". The original phone tier is left completely untouched. new-fave
measures formants from the new combined tier, not the original.

This only applies to English, since it relies on CMU ARPABET's stress-digit convention
(a vowel is any phone label containing a 0, 1, or 2) to tell vowels from consonants — a safe
assumption for the `english_us_arpa` MFA model, but not for other languages' phone sets.

Vowel and word boundaries come only from the MFA phone/word tiers — there's no syllable
information available, so this can't distinguish a coda liquid from a liquid that's really
the onset of the next syllable. This matters for the sub-option below.

This copy is saved as `newfave_output/*_preliquid.TextGrid`, with both the original `phones`
tier and the new `phones - combined - liquids` tier side by side, so you can always see exactly
what was merged and compare it against the original. It's kept separate from the `mfa_output`
TextGrid, which stays exactly as MFA (or your own upload) produced it.

**Combined labels get their own Labov-style codes**, so the output stays in the same notation
system either way — checking this box doesn't switch the whole file to raw ARPABET. new-fave's
normal English recoding (`cmu2labov`) has no category for a combined label like "IYL1", so this
option uses a variant (`pipeline/resources/en_preliquid_recode.yml`) that extends it. Every
combined vowel+liquid label gets a *new* code, built the same way: the vowel's normal Labov code
with a **capitalized** liquid letter appended — "UHL1" → `uL`, "AOR1" → `owR`, "AHL0" (schwa+L)
→ `@L`, "AHR1" (wedge+R) → `ʌR`. None of these reuse an existing `cmu2labov` code, even where
`cmu2labov` already has a similar-looking one:

- `cmu2labov` has no L-context category at all, so every vowel+L combination is necessarily new.
- `cmu2labov` *does* have lowercase codes like `owr`/`ahr`/`iyr` for a vowel that stayed a
  *separate* interval from a following R, recoded only to flag the context — formants measured
  over the vowel alone. A combined "AOR1" token has formants measured over the vowel **and** the
  liquid together, a different span with a different typical duration and trajectory. Reusing the
  exact same code for both would make two tokens measured by different procedures indistinguishable
  by label alone — a real problem if you ever pool results across a checkbox-off run and a
  checkbox-on run. So every vowel+R combination gets a new code too, never reusing `owr`/`ahr`/`iyr`
  etc. This also means IH/IY and UH/UW are no longer collapsed into one code the way `cmu2labov`
  collapses them before an unmerged R (`iyr` covers both) — that neutralization was specific to
  the unmerged context.

The capitalization (mirroring how `cmu2labov` itself uses a capital "F" for a different special
context — "eyF" for word-final EY) keeps every combined code visibly distinct from anything
`cmu2labov` could ever produce on its own, whether the liquid is L or R.

#### Include intervocalic liquids

Controls what happens when the liquid itself is followed by another vowel in the same word.

- **Checked (default):** merges the liquid regardless of what follows. This covers cases like
  *fuller* or *pooling*, where the "L" is the coda of the base word (*full*, *pool*) even
  though a vowel-initial suffix follows it — but it also merges cases like *yellow*, where the
  "L" is arguably the onset of the next syllable rather than a true coda liquid.
- **Unchecked:** only merges a liquid that's word-final or followed by a consonant (as in
  *pull* or *world*), skipping any liquid followed by a vowel in the same word.

There's no way to automatically tell *fuller* (coda liquid + suffix) apart from *yellow* (true
onset liquid) using phone and word boundaries alone — both look like "vowel, liquid, vowel"
within the same word. Turning this off excludes both alike; leaving it on includes both alike.
Choose based on which kind of error matters less for your analysis, or plan to filter specific
words afterward.

### Extraction points (Advanced)

`_points.csv` has one measurement per vowel, taken at one moment. This setting chooses that moment.
It doesn't affect the trajectories in `_tracks.csv`.

- **FAVE's rules (default for English):** 1/3 of the way through most vowels. *ay*, *ay0*, *ey*,
  and *eyF* are measured where F1 is highest, and *aw*, *ow*, and *owF* halfway to that point.
  *Tuw* is measured at its start. These names are Labov-style labels, so the exceptions only apply
  with labels that include them. For other languages the default is 1/3 for every vowel.
- **The same point in every vowel:** a percentage of the vowel's duration. 50 is the midpoint.
- **My own rules:** a `.yml` file in new-fave's format, with a default and any exceptions by label:

```yaml
default:
  prop_time: "1/2"
specifics:
  - label: ay
    prop_time: f1.max.prop_time
```

The `point_heuristic` column in the output says which rule was used.

### Comparison settings (Advanced)

FastTrack measures each vowel with many different ceilings, and new-fave has to pick one. It starts
with the smoothest result for each vowel, then compares each vowel with the speaker's others and
revises choices that look out of place. These settings change how it picks.

- **Use what's expected of front and back vowels (on by default).** Front vowels are nudged toward
  higher ceilings and back vowels toward lower ones, as new-fave's own command line does.
  **Previous versions of VoxHumana (0.19.0 and earlier) had this off**, so the same recording can
  give different results now. In our tests most vowels changed by less than 10 Hz, and the largest
  changes corrected mistracked vowels, such as an F2 of 546 Hz in *three* that became 1989 Hz.
  Uncheck it to measure the way earlier versions did, and use one setting for all the recordings
  in a study. (In English, the new `ah` label can still move a few vowels slightly, since vowels
  are compared with others that share their label.) It works from English-style labels (`iy`, `e`,
  `ae`, `uw`, `o`, and so on), so in other languages, or with your own labels, it only affects
  vowels whose labels happen to match.
- **Skip the comparison with the speaker's other vowels.** Keeps FastTrack's first choice for each
  vowel. This is mostly useful for seeing what the comparison does, or for a recording with very
  few vowels. The front and back setting and the F1 and F2 limits are part of the comparison, so
  they're turned off too.
- **Highest F1 and F2 to accept.** Rules out any ceiling that puts the vowel's average F1 or F2
  above the limit. Leave them blank for no limit. new-fave's command line uses 1500 and 3500 Hz. If
  a limit is so low that it rules out every ceiling, new-fave can't choose sensibly and the
  measurement will be wrong, so stay well above the highest value you expect from this speaker.
- **Reference values from other recordings.** Upload new-fave output from other recordings and
  new-fave uses it as a guide to what each vowel should look like in its first rounds of comparison.
  This can help when a recording is short. Use speakers whose formants are similar, since the values
  are compared as they are, without adjusting for vocal tract length.

For reference values, upload one or more `_logparam.csv` files, or `_param.csv` files, but not both.
Labels have to match, so they should come from runs with the same language and vowel labels. A vowel
needs at least 10 tokens across your files to be used; more is better. The processing log lists
which vowels were covered. They only work with 3 formants. `_points.csv` files aren't accepted,
because new-fave 1.3.0 puts their bandwidths on a different scale from the measurements it compares
them with. Reference files are deleted from the server when the job finishes and aren't in your
download.

### FastTrack settings (Advanced)

These control how each vowel is analyzed. Most people can leave them all blank.

| Setting | Default | What it does |
|---|---|---|
| Formant ceiling | 10000 Hz | The highest ceiling to try. More below. |
| Number of formants | 3 | How many formants to keep from each analysis. More below. |
| Lowest formant ceiling | 3000 Hz | The lowest ceiling to try. With "Formant ceiling," this sets the search range. |
| Number of ceilings to try | 40 | How many evenly spaced ceilings to try in that range. More is finer but slower. |
| Smoothing order | 5 | How closely the smoothed track follows the raw one. Higher follows faster movement, and more of the noise. |
| Time step | 2 ms | The time between measurements in a track. |
| Window length | 25 ms | How much audio goes into each measurement. Shorter follows fast changes better, and longer is steadier. |

A longer window, a longer time step, or a higher smoothing order all need longer vowels to work
with, and so does a very short window. If your settings can't handle vowels as short as the minimum
duration, the form says what minimum they need.

### Formant ceiling (Advanced)

Sets the highest candidate ceiling FastTrack will try. new-fave tries 40 evenly spaced ceilings
between 3000 Hz and this value, so the default (10000 Hz) gives a broad search that covers both
lower- and higher-pitched voices. Because FastTrack picks the best-fitting candidate, a high
upper limit usually doesn't hurt. You can lower it if you want to constrain the search. For
example, you can lower it to 5500 Hz for a corpus of lower-pitched voices, where very high
ceilings tend to merge neighboring formants (such as F1 and F2 in back vowels) into one.

Note: this is the *maximum* ceiling FastTrack will try. Lowering it narrows the search range.
The lowest candidate is 3000 Hz unless you change "Lowest formant ceiling," so keep this value well
above that.

### Number of formants (Advanced)

Sets how many formants (F1, F2, F3, ...) FastTrack keeps from each candidate analysis and uses
to judge which ceiling fits best. The default is 3.

This does *not* change the underlying analysis. Every candidate is always analyzed looking for
5.5 formants below its ceiling (the usual Praat setting), whatever this number is. So raising
it doesn't help with higher-pitched voices. Raising it to 4 adds F4 to the output, but F4 also
then counts toward choosing the ceiling. Since F4 is usually tracked less reliably than F1–F3,
that can make the choice of ceiling worse. Leave it at 3 unless you specifically need F4.
Decreasing below 3 is probably not useful.

### Why these defaults differ from the FastTrack documentation

If you've read the documentation for [fasttrackpy](https://fasttrackiverse.github.io/fasttrackpy/)
(the Python version of FastTrack that new-fave is built on), you may have seen different
defaults: a 7000 Hz ceiling and 4 formants. Those apply when you run fasttrackpy directly.
new-fave ships its own settings that replace them:

| Setting | fasttrackpy | new-fave |
|---|---|---|
| Candidate ceilings | 4000–7000 Hz, 20 steps | 3000–10000 Hz, 40 steps |
| Number of formants | 4 | 3 |

VoxHumana uses new-fave's settings unless you change them in the Advanced options. Any field you
leave blank keeps new-fave's default.

### Minimum vowel duration (Advanced)

By default, new-fave only measures vowels whose aligned interval is longer than 50 ms. Shorter
vowels get no row in `_points.csv` or `_tracks.csv`. This is a FastTrack default that new-fave
keeps, not a filter VoxHumana adds, and classic FAVE-extract uses the same 50 ms minimum. Short
vowels are common in running speech, especially in frequent words like *good*, *too*, or *people*
and in unstressed syllables, so expect some tokens to be missing for this reason, more so in
conversation than in a reading passage.

MFA places boundaries on a 10 ms grid, so many vowels are exactly 50 ms long. The test is
"longer than 50 ms," so in principle those are all skipped. In practice, tiny rounding errors
when the start time is subtracted from the end time put some of them just above 50 ms and some
just below, so roughly half of the exactly-50-ms vowels are measured and half aren't, more or
less at random.

To change the cutoff, enter a number of milliseconds in this field. VoxHumana then measures every
vowel at least that long, including the ones exactly that long, so entering 50 keeps all the
50 ms vowels that the default drops at random, and 40 adds the 40 ms vowels as well. You can also
raise it (to 70 or 100, say) if you only want longer vowels. The value goes into the run's
`ft_config.yml` as FastTrack's `min_duration`, set half a millisecond below your number, since
FastTrack keeps only vowels strictly longer than `min_duration`.

With the default FastTrack settings, 40 ms is the lowest value accepted. FastTrack measures
intensity over each vowel plus 25 ms of surrounding audio (the window length), and that measurement
needs at least 64 ms of sound, so any vowel shorter than about 39 ms fails and is dropped whatever
this setting says. With MFA's 10 ms grid, that means
30 ms vowels can't be measured with new-fave at all. Even at 40 ms, measurements are less
reliable than for longer vowels: there are fewer analysis frames to work with, and MFA's
boundaries are only accurate to about 10 ms, a quarter of a 40 ms vowel.

### Output settings (Advanced)

Uncheck any files you don't need. At least one has to stay checked.

- **Points** (`_points.csv`): one row per vowel, measured at a single point.
- **Tracks** (`_tracks.csv`): the smoothed formants over the whole vowel.
- **DCT coefficients** (`_param.csv` in Hz, `_logparam.csv` in log Hz): a few numbers per formant
  that describe the shape of each track. Keep one of these if you might use this recording as
  reference values later.
- **TextGrid** (`_recoded.TextGrid`): the aligned TextGrid with the new vowel labels.

### FAVE-extract (legacy, DARLA-style)

FAVE-extract is the original vowel-formant algorithm behind both classic FAVE and DARLA
(Digital Archive of Southern Speech and its successors) — kept in VoxHumana as an alternative
to new-fave for comparison or reproducibility with older analyses, not as the recommended
default. It's English only, since it's built entirely around CMU ARPABET and English
dialectology (Philadelphia/North American vowel systems).

**Voice type is required** — "High" or "Low," matching DARLA's more recent wording for what
FAVE-extract itself still tracks as speaker sex under the hood. Its default formant-selection
method (Mahalanobis distance) uses sex-specific formant ceilings and measurement priors, and
can't run without this choice. Speaker name is optional — it's recorded in the output but
doesn't affect the measurements.

**A note on fidelity to DARLA:** DARLA was built on a much older release of FAVE (pre-2015,
before it was rewritten for Python 3 in 2022). VoxHumana runs the current, actively
maintained release, which its own developers describe as interface-compatible with the old
version but not verified to produce numerically identical output. If you need output that
exactly matches a specific historical DARLA run, treat this as a close approximation rather
than a guaranteed match, and compare against a known DARLA result on the same recording if
you have one available.

Output is a single tab-delimited `.txt` file, in FAVE-extract's own column format (distinct
from new-fave's `_points.csv`/`_tracks.csv` layout).
