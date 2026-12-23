import re
import shutil
from pathlib import Path
import warnings
import yaml
import tgt
from new_fave import fave_audio_textgrid, write_data
from new_fave.measurements.reference import ReferenceValues

from pipeline.combine_preliquid_sequences import combine_preliquid_sequences
from pipeline.errors import UserFacingError
from pipeline.newfave_settings import (
    fasttrack_floor_ms, fasttrack_overrides, shortest_vowel_ms,
)
from pipeline.tier_selection import extract_word_phone_tiers

RESOURCES_DIR = Path(__file__).parent / "resources"
PRELIQUID_RECODE_RULES = str(RESOURCES_DIR / "en_preliquid_recode.yml")
# Used in place of new-fave's cmu2labov and cmu2phila, whose word lists are in
# capitals and never match MFA's lowercase words.
LABOV_RECODE_RULES = str(RESOURCES_DIR / "en_labov_recode.yml")
PHILA_RECODE_RULES = str(RESOURCES_DIR / "en_phila_recode.yml")

# Per-language defaults for new-fave's vowel-identification and recoding
# settings. English uses new-fave's CMU/Labov resources, which only recognize
# CMU ARPABET phone labels (e.g. "AY1"). Other MFA acoustic models produce
# different phone sets, so they need their own labelset parser (a regex-based
# rule for identifying which phones are vowels) and a no-op recode scheme.
LANGUAGE_DEFAULTS = {
    "en": {
        "recode_rules": LABOV_RECODE_RULES,
        "labelset_parser": "cmu_parser",
        "point_heuristic": "fave",
    },
    "es": {
        "recode_rules": "norecode",
        "labelset_parser": str(RESOURCES_DIR / "spanish_mfa_parser.yml"),
        "point_heuristic": None,
    },
    "fr": {
        "recode_rules": "norecode",
        "labelset_parser": str(RESOURCES_DIR / "french_mfa_parser.yml"),
        "point_heuristic": None,
    },
    "de": {
        "recode_rules": "norecode",
        "labelset_parser": str(RESOURCES_DIR / "german_mfa_parser.yml"),
        "point_heuristic": None,
    },
    "pt": {
        "recode_rules": "norecode",
        "labelset_parser": str(RESOURCES_DIR / "portuguese_mfa_parser.yml"),
        "point_heuristic": None,
    },
}


def newfave_options(config):
    """
    Work out how new-fave will be called for a job's config: language defaults,
    then the user's choices on top.

    extract_with_newfave() runs this and the processing log reports it. With
    nothing changed on the form, the call is new-fave's own Python defaults
    plus the language preset and vowel_place, which is on.
    """
    language = config.get("language", "en")
    defaults = LANGUAGE_DEFAULTS.get(language, LANGUAGE_DEFAULTS["en"])
    # Only meaningful for English (CMU ARPABET stress-digit labels) -- silently
    # ignored for any other language rather than erroring, mirroring how an
    # unsupported acoustic model silently disables the whole formants step
    # elsewhere in the pipeline (see web/app.py's create_job()).
    combine_preliquid = bool(config.get("combine_preliquid")) and language == "en"
    recode_rules = config.get("recode_rules")
    if recode_rules == "cmu2phila":
        recode_rules = PHILA_RECODE_RULES
    return {
        "language": language,
        "combine_preliquid": combine_preliquid,
        "speakers": config.get("speakers") or "all",
        # With combine_preliquid on, the default becomes a variant of cmu2labov
        # that gives every combined vowel+liquid label its own Labov-style
        # code: vowel code + capitalized liquid letter ("UHL1" -> "uL"). None
        # reuse a cmu2labov code: its lowercase r-colored codes (iyr, eyr, ahr,
        # owr, uwr) mean a vowel measured alone before a separate R, a
        # different span than a merged token, so the two would be
        # indistinguishable by label. An explicit choice takes precedence.
        "recode_rules": recode_rules or (
            PRELIQUID_RECODE_RULES if combine_preliquid else defaults["recode_rules"]
        ),
        "add_rules": config.get("add_rules"),
        "labelset_parser": config.get("labelset_parser") or defaults["labelset_parser"],
        "point_heuristic": config.get("point_heuristic") or defaults["point_heuristic"],
        "vowel_place_config": "default" if config.get("vowel_place", True) else None,
        "f1_cutoff": config.get("f1_cutoff"),
        "f2_cutoff": config.get("f2_cutoff"),
        "no_optimize": bool(config.get("no_optimize")),
        "outputs": config.get("outputs"),  # None: all of them
    }


def _vowel_label_pattern(labelset_parser):
    """The regex new-fave uses to decide which phone labels are vowels.

    CMU ARPABET vowels carry a stress digit ("AY1"; combined pre-liquid labels
    like "UHL1" too). The other languages' parser files name their vowels in a
    "rematches" rule that returns "vowel". None if it can't be worked out.
    """
    if labelset_parser == "cmu_parser":
        return re.compile(r"^[A-Z]+[0-2]$")
    data = yaml.safe_load(Path(labelset_parser).read_text())
    for prop in data.get("properties", []):
        for rule in prop.get("rules", []):
            if rule.get("return") != "vowel":
                continue
            for cond in rule.get("conditions", []):
                if cond.get("relation") == "rematches":
                    return re.compile(cond["set"])
    return None


def _no_measurable_vowels_message(textgrid_path, labelset_parser, config):
    """Explain a new-fave failure caused by having no vowel long enough to measure.

    Only called after new-fave has already failed, to tell the user why when
    the reason is one they can understand. Returns None when some vowel was
    long enough, since then the failure was something else.
    """
    min_vowel_duration_ms = config.get("min_vowel_duration_ms")
    pattern = _vowel_label_pattern(labelset_parser)
    if pattern is None:
        return None
    phone_tier = tgt.io.read_textgrid(str(textgrid_path)).tiers[1]  # (word, phone) — checked above
    durations = [(iv.end_time - iv.start_time) * 1000
                 for iv in phone_tier if pattern.match(iv.text.strip())]

    if not durations:
        return ("No vowels were found in the aligned TextGrid, so there was nothing for "
                "new-fave to measure. This happens when a recording has little or no speech, "
                "or when an uploaded TextGrid's phone labels don't match the selected "
                "language's dictionary.")

    # By default new-fave measures vowels longer than 50 ms, and about half of
    # those exactly 50 ms long; a user setting keeps every vowel at least that
    # long. Either way nothing under the FastTrack floor can be measured.
    floor = fasttrack_floor_ms(config)
    if min_vowel_duration_ms is None:
        measurable = [d for d in durations if d > 50.5 and d >= floor]
        rule = "new-fave only measures vowels longer than 50 ms"
    else:
        measurable = [d for d in durations
                      if d >= min_vowel_duration_ms - 0.5 and d >= floor]
        rule = f"your Minimum vowel duration setting is {min_vowel_duration_ms} ms"
    if measurable:
        return None

    longest = round(max(durations))
    if len(durations) == 1:
        found = f"The only vowel in this recording is {longest} ms long"
    else:
        found = (f"This recording has {len(durations)} vowels, but the longest is only "
                 f"{longest} ms")
    message = (f"{found}, and {rule}, so there was nothing for new-fave to measure. "
               "This usually means a very short recording or one with very little speech.")
    lowest = shortest_vowel_ms(config)
    if lowest < 50 and (min_vowel_duration_ms is None or min_vowel_duration_ms > lowest):
        message += (" You can lower the Minimum vowel duration (in the formant step's "
                    f"Advanced options) to as little as {lowest} ms; vowels shorter than that "
                    "can't be measured.")
    return message


def extract_with_newfave(audio_path, mfa_output_dir, job_dir, config=None):
    """
    Run new-fave vowel formant extraction on an MFA-aligned audio file.

    Takes the original audio and the TextGrid produced by MFA, extracts
    vowel formants using new-fave's FastTrack-based measurement pipeline,
    and writes results to <job_dir>/newfave_output/.

    Requires new-fave installed: pip install new-fave

    Config options:
        language (str):         Language preset for recode_rules /
                                 labelset_parser / point_heuristic defaults,
                                 default "en". See LANGUAGE_DEFAULTS.
        speakers (str):         Speaker selection, default "all"
        recode_rules (str):     Label recoding scheme: "norecode", "cmu2phila"
                                 (which uses PHILA_RECODE_RULES), or a file.
                                 Default from LANGUAGE_DEFAULTS
        add_rules (str):        File of recoding rules to try before recode_rules
        labelset_parser (str):  Phonetic label parser, default from LANGUAGE_DEFAULTS
        point_heuristic (str):  Measurement point rules: "fave" or a file. Default
                                 from LANGUAGE_DEFAULTS
        vowel_place (bool):     Steer front vowels toward higher formant ceilings and
                                 back vowels toward lower ones. Default True, as on
                                 new-fave's command line (its Python function has it
                                 off, and so did VoxHumana through 0.19.0).
        f1_cutoff, f2_cutoff (int): Reject candidates whose average F1/F2 is higher
                                 (Hz). Default None: no limit.
        no_optimize (bool):     Skip new-fave's comparison against the speaker's
                                 other vowels. Default False.
        reference (dict):       Reference values from other recordings, as returned
                                 by newfave_settings.save_reference_files().
        outputs (list):         Which files to write (newfave_settings.OUTPUT_FILES).
                                 Default None: all of them.
        lowest_ceiling, formant_ceiling, ceiling_steps, num_formants,
        smoothing_order, time_step_ms, window_length_ms:
                                 FastTrack settings; None keeps new-fave's own. See
                                 newfave_settings.fasttrack_overrides().
        min_vowel_duration_ms (int): Measure only vowels at least this many ms
                                 long. Default None, which leaves new-fave's
                                 own cutoff in place (strictly longer than
                                 50 ms). See newfave_settings, both for how it
                                 becomes FastTrack's min_duration and for why
                                 values under 40 gain nothing at the default
                                 window length.
        combine_preliquid (bool): Merge word-internal vowel+liquid (L/R) phone
                                 intervals into a single combined interval
                                 before extraction (e.g. "UH1"+"L" -> "UHL1"),
                                 so the vowel and liquid are measured as one
                                 unit. Only applies when language == "en" (it's
                                 silently ignored otherwise, since it depends
                                 on CMU ARPABET stress-digit labels); default
                                 False. Changes the default recode_rules to a
                                 variant of cmu2labov that gives every combined
                                 vowel+liquid label its own new Labov-style
                                 code, e.g. "UHL1" -> "uL", "AOR1" -> "owR"
                                 (capitalized L/R). None of these reuse an
                                 existing cmu2labov code, even where one looks
                                 similar (cmu2labov's own lowercase "owr" means
                                 a vowel measured alone but recoded for a
                                 separate, following R -- a different span
                                 than a merged token, so reusing it would make
                                 two differently-measured token types
                                 indistinguishable by label). Output stays in
                                 one consistent notation system whether or not
                                 this option is on, rather than switching to
                                 raw ARPABET. An explicit recode_rules still
                                 takes precedence. See
                                 pipeline.combine_preliquid_sequences and
                                 pipeline/resources/en_preliquid_recode.yml.
        include_intervocalic (bool): When combine_preliquid is on, whether to
                                 also merge a liquid followed by another vowel
                                 in the same word (e.g. "yellow", "fuller").
                                 Default True. See combine_preliquid_sequences
                                 for the caveat this involves.

    Returns:
        Path to the new-fave output directory.
    """
    if config is None:
        config = {}

    options = newfave_options(config)

    audio_path = Path(audio_path)
    mfa_output_dir = Path(mfa_output_dir)
    job_dir = Path(job_dir)

    # MFA names the TextGrid after the source audio file, which may differ from
    # audio_path.stem (e.g. when the web server renames uploads, or when MFA
    # pulls utterance IDs from its global corpus cache). Glob for whatever is there.
    textgrid_files = sorted(mfa_output_dir.glob("*.TextGrid"))
    if not textgrid_files:
        raise FileNotFoundError(
            f"No MFA TextGrid found in {mfa_output_dir}. "
            "Make sure align_with_mfa() completed successfully."
        )
    if len(textgrid_files) > 1:
        names = ", ".join(f.name for f in textgrid_files)
        raise RuntimeError(
            f"Expected one TextGrid in {mfa_output_dir} but found {len(textgrid_files)}: {names}. "
            "VoxHumana processes one speaker per job."
        )
    textgrid_path = textgrid_files[0]

    # new-fave (via aligned_textgrid/fasttrackpy) pairs a speaker's tiers
    # positionally as (Word, Phone) — it does not look at tier names. A
    # TextGrid with any other tier count silently misassigns roles instead of
    # failing: e.g. a 3-tier grid gets read as (tier1=Word, tier2=Phone),
    # dropping tier3, which is exactly the shape of a VoxHumana *output*
    # TextGrid (Step 5 appends an utterance tier) re-uploaded as if it were a
    # fresh MFA TextGrid. Catch that here with an actionable error rather than
    # let new-fave run against the wrong tiers and produce empty/garbage data.
    tg_for_validation = tgt.io.read_textgrid(str(textgrid_path), include_empty_intervals=True)
    n_tiers = len(tg_for_validation.tiers)
    if n_tiers != 2:
        tier_names = ", ".join(repr(t.name) for t in tg_for_validation.tiers)
        raise UserFacingError(
            f"Expected exactly 2 tiers (words, then phones) in {textgrid_path.name}, "
            f"found {n_tiers}: {tier_names}. new-fave pairs a speaker's tiers "
            "positionally, not by name, so an extra tier (e.g. an 'utterance' tier "
            "from a previously downloaded VoxHumana output) causes it to silently "
            "misread the wrong tiers as words/phones instead of failing loudly. "
            "Remove any extra tier and make sure the first tier is words and the "
            "second is phones before re-uploading."
        )

    output_dir = job_dir / "newfave_output"
    output_dir.mkdir(parents=True, exist_ok=True)

    combine_preliquid = options["combine_preliquid"]
    extraction_textgrid_path = textgrid_path
    preliquid_textgrid_path = None
    if combine_preliquid:
        # Work on a copy in newfave_output/, not the mfa_output TextGrid itself
        # -- this tier only exists because of a new-fave option, and mfa_output
        # may not even correspond to an actual MFA run (e.g. the "Extract only"
        # flow uploads a TextGrid directly). Adds a 3rd tier, "phones - combined
        # - liquids", to the copy; the original word/phone tiers are left
        # untouched.
        preliquid_textgrid_path = output_dir / f"{textgrid_path.stem}_preliquid.TextGrid"
        shutil.copy2(textgrid_path, preliquid_textgrid_path)
        combine_preliquid_sequences(
            preliquid_textgrid_path,
            config=config,
            include_intervocalic=config.get("include_intervocalic", True),
        )
        # new-fave requires exactly 2 tiers and pairs them positionally as
        # (Word, Phone), so build a throwaway 2-tier copy pointing at the new
        # tier instead of the original phone tier, and extract from that.
        # Tier order at this point is always (word, phone, phones - combined -
        # liquids) -- see combine_preliquid_sequences, which always appends
        # the new tier last -- so word is tier 0 and the new tier is the last one.
        extraction_textgrid_path = output_dir / f"{textgrid_path.stem}_for_extraction.TextGrid"
        n_tiers_with_combined = len(tgt.io.read_textgrid(str(preliquid_textgrid_path)).tiers)
        extract_word_phone_tiers(
            preliquid_textgrid_path,
            word_idx=0,
            phone_idx=n_tiers_with_combined - 1,
            output_path=extraction_textgrid_path,
        )

    ft_config = "default"
    if overrides := fasttrack_overrides(config):
        ft_config_path = output_dir / "ft_config.yml"
        ft_config_path.write_text(yaml.dump(overrides))
        ft_config = str(ft_config_path)

    # fave_audio_textgrid() catches its own exceptions and returns None on
    # failure (e.g. a corrupt or mislabeled audio file), warning instead of
    # raising. Capture that warning so a None result produces a clear error
    # here instead of a confusing AttributeError inside write_data().
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        extra = {}
        if options["f1_cutoff"] is not None:
            extra["f1_cutoff"] = options["f1_cutoff"]
        if options["f2_cutoff"] is not None:
            extra["f2_cutoff"] = options["f2_cutoff"]
        if reference := config.get("reference"):
            extra["reference_values"] = ReferenceValues(
                **{f"{reference['kind']}_corpus": reference["dir"]}
            )
        speakers = fave_audio_textgrid(
            audio_path,
            extraction_textgrid_path,
            speakers=options["speakers"],
            recode_rules=options["recode_rules"],
            add_rules=options["add_rules"],
            labelset_parser=options["labelset_parser"],
            point_heuristic=options["point_heuristic"],
            vowel_place_config=options["vowel_place_config"],
            no_optimize=options["no_optimize"],
            ft_config=ft_config,
            **extra,
        )

    # If new-fave failed because no vowel was long enough to measure (or
    # there were no vowels at all), say so -- read before the pre-liquid
    # extraction copy is deleted below, since that's the grid new-fave saw.
    no_vowels_message = None
    if speakers is None:
        try:
            no_vowels_message = _no_measurable_vowels_message(
                extraction_textgrid_path, options["labelset_parser"], config)
        except Exception:
            pass  # the explanation is best-effort; fall through to the generic error

    if combine_preliquid:
        # Throwaway file, not meant to be part of the user's download -- the
        # tier it was built from is already in {stem}_preliquid.TextGrid,
        # which is kept.
        extraction_textgrid_path.unlink(missing_ok=True)

    if speakers is None:
        if no_vowels_message:
            raise UserFacingError(no_vowels_message)
        detail = "; ".join(str(w.message) for w in caught) or "no further detail was reported by new-fave"
        raise RuntimeError(f"new-fave failed to process {audio_path.name}: {detail}")

    write_data(speakers, destination=str(output_dir), which=options["outputs"] or "all")

    return output_dir
