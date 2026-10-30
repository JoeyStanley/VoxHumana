"""
Helpers for handling user-supplied MFA-format TextGrids that don't match
new-fave's expected shape.

new-fave (via aligned_textgrid/fasttrackpy) pairs a speaker's tiers
positionally as (Word, Phone) — it never looks at tier names, and it doesn't
tolerate extra tiers. TextGrids that weren't produced by VoxHumana's own
align_with_mfa() step (hand-corrected files, TextGrids from other tools,
previously-downloaded VoxHumana *output* which has a 3rd utterance tier)
commonly have the wrong tier count and/or order. Rather than let new-fave
silently misread the wrong tiers, the web UI asks the user which tier is
which, and these helpers back that up: listing tier names, guessing the
likely roles, and rebuilding a canonical 2-tier (Word, Phone) grid from the
user's selection.
"""

import codecs
from pathlib import Path

import tgt


def normalize_textgrid_encoding(raw):
    """
    Return the bytes of an uploaded TextGrid re-encoded as plain UTF-8.

    Praat saves a TextGrid as UTF-16 (with a byte-order mark) whenever any
    label has a non-ASCII character, e.g. IPA symbols or accented letters.
    Everything downstream (tgt, MFA, new-fave, FAVE-extract) reads UTF-8
    only, so uploads are converted once on the way in. UTF-8 with a BOM has
    the BOM stripped. Anything that doesn't decode cleanly is returned
    unchanged so the caller's usual "couldn't read this as a TextGrid"
    handling applies.
    """
    if raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        encoding = "utf-16"  # consumes the BOM and picks the byte order from it
    elif raw.startswith(codecs.BOM_UTF8):
        encoding = "utf-8-sig"
    elif b"\x00" in raw[:200]:
        # No BOM, but NULs this early mean UTF-16 (ASCII text is every other byte).
        encoding = "utf-16-le" if raw[1:2] == b"\x00" else "utf-16-be"
    else:
        return raw

    try:
        return raw.decode(encoding).encode("utf-8")
    except UnicodeDecodeError:
        return raw


PHONE_KEYWORDS = ("phone", "phoneme", "segment")
WORD_KEYWORDS = ("word",)
UTTERANCE_KEYWORDS = ("utterance", "sentence", "transcript", "line", "text")


def list_tier_names(textgrid_path):
    """Return the tier names in a TextGrid, in file order."""
    tg = tgt.io.read_textgrid(str(textgrid_path), include_empty_intervals=True)
    return [tier.name for tier in tg.tiers]


def guess_tier_roles(tier_names):
    """
    Guess which tier index is the phone tier and which is the word tier.

    Defaults to the first tier as phones and the second as words, then
    overrides either role if some tier name fuzzily matches that role's
    keywords (case-insensitive substring match) — e.g. a tier named
    "sentence - phoneme" or "Segment" is recognized as the phone tier
    regardless of position.

    Args:
        tier_names (list[str]): Tier names in file order.

    Returns:
        (phone_idx, word_idx): 0-based tier indices, or None if there
            aren't enough tiers to fill that role.
    """
    lowered = [name.lower() for name in tier_names]

    phone_idx = 0 if len(tier_names) > 0 else None
    word_idx = 1 if len(tier_names) > 1 else None

    phone_match = next(
        (i for i, n in enumerate(lowered) if any(k in n for k in PHONE_KEYWORDS)),
        None,
    )
    word_match = next(
        (
            i
            for i, n in enumerate(lowered)
            if any(k in n for k in WORD_KEYWORDS) and i != phone_match
        ),
        None,
    )

    if phone_match is not None:
        phone_idx = phone_match
    if word_match is not None:
        word_idx = word_match

    if phone_idx == word_idx:
        # Fuzzy matches collided (e.g. a single tier matched both keyword
        # sets) — fall back to the plain positional default rather than
        # guess wrong.
        phone_idx = 0 if len(tier_names) > 0 else None
        word_idx = 1 if len(tier_names) > 1 else None

    return phone_idx, word_idx


def guess_utterance_tier(tier_names):
    """
    Guess which tier index holds the utterance-level transcription.

    Defaults to the first tier, then overrides that if some tier name
    fuzzily matches an utterance-ish keyword (case-insensitive substring
    match) — e.g. a tier named "Sentence" or "IPU transcript" is recognized
    regardless of position.

    Args:
        tier_names (list[str]): Tier names in file order.

    Returns:
        int | None: 0-based tier index, or None if there are no tiers.
    """
    if not tier_names:
        return None

    lowered = [name.lower() for name in tier_names]
    match = next(
        (i for i, n in enumerate(lowered) if any(k in n for k in UTTERANCE_KEYWORDS)),
        None,
    )
    return match if match is not None else 0


def extract_utterance_tier(textgrid_path, utterance_idx, output_path=None):
    """
    Rebuild a TextGrid as a single-tier grid containing only the selected
    utterance tier, discarding any other tiers.

    MFA reads every tier in a TextGrid as a separate speaker's utterance
    list, so a user-supplied TextGrid with extra tiers (or the wrong tier
    holding the transcription) needs trimming down to just the one tier
    before it's handed to `mfa align`.

    Args:
        textgrid_path (str | Path): Source TextGrid.
        utterance_idx (int):        0-based index of the utterance tier.
        output_path (str | Path, optional):
            Where to write the result. Defaults to overwriting textgrid_path.

    Returns:
        Path to the written TextGrid.
    """
    tg = tgt.io.read_textgrid(str(textgrid_path), include_empty_intervals=True)
    utterance_tier = tg.tiers[utterance_idx]

    out_tg = tgt.TextGrid()
    out_tg.add_tier(utterance_tier)

    dest = Path(output_path) if output_path else Path(textgrid_path)
    # tgt's default "short" TextGrid format mis-serializes interval text that
    # contains an embedded literal newline, corrupting the file for praatio
    # (what MFA actually reads it with) into a tier with zero entries. "long"
    # format handles embedded newlines correctly.
    tgt.write_to_file(out_tg, str(dest), format="long")
    return dest


def extract_word_phone_tiers(textgrid_path, word_idx, phone_idx, output_path=None):
    """
    Rebuild a TextGrid as a canonical 2-tier grid — the selected word tier
    first, then the selected phone tier, discarding any other tiers.

    This is the order new-fave's positional (Word, Phone) tier pairing
    expects, which is the reverse of the (Phone, Word, Utterance) order
    VoxHumana's own combine_textgrids step produces for downloaded output.

    Args:
        textgrid_path (str | Path): Source TextGrid.
        word_idx (int):             0-based index of the tier to use as words.
        phone_idx (int):             0-based index of the tier to use as phones.
        output_path (str | Path, optional):
            Where to write the result. Defaults to overwriting textgrid_path.

    Returns:
        Path to the written TextGrid.
    """
    tg = tgt.io.read_textgrid(str(textgrid_path), include_empty_intervals=True)
    word_tier = tg.tiers[word_idx]
    phone_tier = tg.tiers[phone_idx]

    out_tg = tgt.TextGrid()
    out_tg.add_tier(word_tier)
    out_tg.add_tier(phone_tier)

    dest = Path(output_path) if output_path else Path(textgrid_path)
    # See extract_utterance_tier: "long" format avoids tgt mis-serializing
    # interval text with an embedded literal newline.
    tgt.write_to_file(out_tg, str(dest), format="long")
    return dest
