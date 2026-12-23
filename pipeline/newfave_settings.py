"""The new-fave options VoxHumana exposes: their allowed values, and the checks
on files people upload for them.

Shared by the web form's handler, the formant step, and the processing log, so
what's checked, what's run, and what's reported can't drift apart.

Uploaded rule files are never handed to new-fave as they arrived. new-fave (via
fave-recode and fave-measurement-point) was written for files you wrote
yourself: a recoding rule's output is a Python format string, which can be made
to print the server's internals into someone's results, and a measurement
point is run through eval(), where "9**9**9" is enough to hang the step. So
each file is parsed, checked against an allowlist here, and written back out;
new-fave only ever sees that copy.
"""

import ast
import re
import re._parser as _regex_parser
from pathlib import Path
from typing import NamedTuple

import polars as pl
import yaml

from pipeline.errors import UserFacingError


# ── Numbers ──────────────────────────────────────────────────────────────────

class NumberSetting(NamedTuple):
    label: str        # as shown on the form
    unit: str
    low: float
    high: float
    default: float | None  # new-fave's own default (None: no limit)
    whole: bool = True


# index.html has the same ranges in each field's data-min/data-max, so a typo
# is caught before a long upload; these are the ones that count.
NUMBERS = {
    "formant_ceiling":       NumberSetting("Formant ceiling", "Hz", 2500, 15000, 10000),
    "num_formants":          NumberSetting("Number of formants", "", 2, 5, 3),
    "min_vowel_duration_ms": NumberSetting("Minimum vowel duration", "ms", 5, 1000, 50),
    "lowest_ceiling":        NumberSetting("Lowest formant ceiling", "Hz", 2000, 10000, 3000),
    "ceiling_steps":         NumberSetting("Number of ceilings to try", "", 5, 100, 40),
    "smoothing_order":       NumberSetting("Smoothing order", "", 3, 10, 5),
    "time_step_ms":          NumberSetting("Time step", "ms", 1, 10, 2, whole=False),
    "window_length_ms":      NumberSetting("Window length", "ms", 10, 60, 25, whole=False),
    "f1_cutoff":             NumberSetting("Highest F1 to accept", "Hz", 800, 3000, None),
    "f2_cutoff":             NumberSetting("Highest F2 to accept", "Hz", 2000, 6000, None),
    "point_percent":         NumberSetting("Measurement point", "%", 0, 100, None, whole=False),
}


def fasttrack_floor_ms(config):
    """
    The length (ms) a vowel must reach for FastTrack to measure it at all.

    FastTrack analyzes each vowel plus one window of padding (half on each
    side), which has to satisfy two things:
      - Praat's intensity analysis needs 64 ms of sound. A shorter vowel fails
        and is silently dropped, whatever min_duration says.
      - Praat's formant analysis uses twice the window length per frame, so it
        yields (vowel - window) / time_step + 1 frames, and the smoother needs
        at least as many frames as its order. One vowel with too few makes
        new-fave fail on the whole recording.
    """
    window, step, order = (
        config.get(name) or NUMBERS[name].default
        for name in ("window_length_ms", "time_step_ms", "smoothing_order")
    )
    return max(64 - window, window + (order - 1) * step)


def shortest_vowel_ms(config):
    """fasttrack_floor_ms as the lowest whole number of ms that clears it."""
    return int(fasttrack_floor_ms(config)) + 1


def parse_numbers(raw):
    """Turn the form's number fields (strings, blank = new-fave's default) into
    numbers. Raises UserFacingError naming the field when one is out of range."""
    values = {}
    for name, text in raw.items():
        setting = NUMBERS[name]
        text = (text or "").strip()
        if not text:
            values[name] = None
            continue
        pattern = r"\d{1,6}" if setting.whole else r"\d{1,6}(\.\d{1,3})?"
        value = float(text) if re.fullmatch(pattern, text, re.ASCII) else None
        if value is None or not setting.low <= value <= setting.high:
            if name == "point_percent":
                raise UserFacingError("The measurement point must be a percentage from 0 to 100.")
            unit = f" {setting.unit}" if setting.unit else ""
            raise UserFacingError(
                f"{setting.label} must be a {'whole ' if setting.whole else ''}number from "
                f"{setting.low} to {setting.high}{unit}, or left blank."
            )
        values[name] = int(value) if value == int(value) else value

    lowest = values.get("lowest_ceiling") or NUMBERS["lowest_ceiling"].default
    highest = values.get("formant_ceiling") or NUMBERS["formant_ceiling"].default
    if lowest >= highest:
        raise UserFacingError(
            f"The lowest formant ceiling ({lowest} Hz) must be below the formant ceiling "
            f"({highest} Hz), since FastTrack tries ceilings between the two."
        )

    needed = shortest_vowel_ms(values)
    minimum = values.get("min_vowel_duration_ms")
    if (minimum or NUMBERS["min_vowel_duration_ms"].default) < needed:
        analysis = [name for name in ("window_length_ms", "time_step_ms", "smoothing_order")
                    if values.get(name) is not None]
        if analysis:
            changed = " and ".join(NUMBERS[name].label.lower() for name in analysis)
            raise UserFacingError(
                f"With this {changed}, vowels under {needed} ms are too short for FastTrack to "
                f"analyze. Set the minimum vowel duration to {needed} ms or more, or change the "
                f"{changed}."
            )
        raise UserFacingError(
            f"Minimum vowel duration must be at least {needed} ms. Shorter vowels are too short "
            "for FastTrack to analyze."
        )
    return values


def fasttrack_min_duration(min_vowel_duration_ms):
    """
    FastTrack's min_duration (in seconds) that keeps every vowel at least
    min_vowel_duration_ms long.

    FastTrack measures a vowel only if its duration is strictly greater than
    min_duration. MFA boundaries sit on a 10 ms grid, so many vowels are
    exactly a round number of ms long, and floating-point error in end - start
    puts each one a hair above or below that value -- passing the requested
    value straight through would keep or drop those vowels at random. Half a
    millisecond below it keeps all of them, and is still far below the 10 ms
    spacing between possible MFA durations.
    """
    return round((min_vowel_duration_ms - 0.5) / 1000, 4)


def fasttrack_overrides(config):
    """The FastTrack settings that differ from new-fave's, as the contents of
    ft_config.yml. Empty when every one was left at its default."""
    overrides = {}
    for key, name in (
        ("min_max_formant", "lowest_ceiling"),
        ("max_max_formant", "formant_ceiling"),
        ("nstep", "ceiling_steps"),
        ("n_formants", "num_formants"),
    ):
        if config.get(name) is not None:
            overrides[key] = config[name]
    if config.get("min_vowel_duration_ms") is not None:
        overrides["min_duration"] = fasttrack_min_duration(config["min_vowel_duration_ms"])
    for key, name in (("time_step", "time_step_ms"), ("window_length", "window_length_ms")):
        if config.get(name) is not None:
            overrides[key] = round(config[name] / 1000, 6)
    if config.get("smoothing_order") is not None:
        # new-fave replaces the whole smoother entry, so name the method too.
        overrides["smoother"] = {
            "method": "dct_smooth_regression", "order": config["smoothing_order"],
        }
    return overrides


# ── Choices ──────────────────────────────────────────────────────────────────

# new-fave's names for the files it can write -> what they're called on disk.
OUTPUT_FILES = {
    "points":    "*_points.csv",
    "tracks":    "*_tracks.csv",
    "param":     "*_param.csv",
    "log_param": "*_logparam.csv",
    "textgrid":  "*_recoded.TextGrid",
}


def parse_outputs(text):
    """The form's comma-separated output files, in new-fave's order.
    None (all of them) when the field is missing, as in older API calls."""
    if text is None:
        return None
    chosen = {name.strip() for name in text.split(",") if name.strip()}
    if not chosen:
        raise UserFacingError("Choose at least one new-fave output file.")
    if unknown := chosen - set(OUTPUT_FILES):
        raise UserFacingError(f"Unknown new-fave output file: {', '.join(sorted(unknown))}.")
    return None if chosen == set(OUTPUT_FILES) else [n for n in OUTPUT_FILES if n in chosen]


# ── Uploaded rule files ──────────────────────────────────────────────────────

MAX_RULES_BYTES = 256 * 1024
_MAX_RULES = 500


def _load_yaml(contents, what):
    if len(contents) > MAX_RULES_BYTES:
        raise UserFacingError(f"The {what} file is too large. The maximum is 256 KB.")
    try:
        text = contents.decode("utf-8-sig")
        # Aliases let a tiny file stand for an enormous one; no rule needs them.
        if any(isinstance(event, yaml.AliasEvent) for event in yaml.parse(text, yaml.SafeLoader)):
            raise UserFacingError(f"The {what} file uses YAML aliases (*name), which aren't supported.")
        return yaml.safe_load(text)
    except UnicodeDecodeError:
        raise UserFacingError(f"The {what} file isn't UTF-8 text. Save it as a plain-text .yml file.")
    except (yaml.YAMLError, RecursionError, ValueError) as exc:
        mark = getattr(exc, "problem_mark", None)
        where = f" (line {mark.line + 1})" if mark else ""
        raise UserFacingError(f"The {what} file isn't valid YAML{where}.")


_RELATIONS = {"in", "not in", "contains", "excludes", "==", "!=", "rematches", "reunmatches"}
_PATH_PARTS = {"fol", "prev", "label", "inword", "sub_labels", "first", "last"}
_REPEATS = {_regex_parser.MAX_REPEAT, _regex_parser.MIN_REPEAT, _regex_parser.POSSESSIVE_REPEAT}


def _is_a_word(attribute):
    """True if an attribute path ends on a word's label ("inword.label",
    "inword.fol.label") and not a phone's ("fol.label", "inword.first.label")."""
    *steps, last = attribute.split(".")
    word = False
    for step in steps:
        word = step == "inword" or (word and step not in ("first", "last"))
    return word and last == "label"


def _ignoring_case(relation, against):
    """
    A condition's (relation, set) rewritten to match in any capitalization.

    fave-recode compares exactly, and MFA writes words in lowercase, so a rule
    about FATHER would silently never apply. Only regular expressions can ignore
    case, so every other relation is turned into the equivalent one.
    """
    opposite = relation in ("not in", "!=", "excludes", "reunmatches")
    if relation not in ("rematches", "reunmatches"):
        listed = against if isinstance(against, list) else [against]
        against = "|".join(re.escape(text) for text in dict.fromkeys(listed))
        if relation not in ("contains", "excludes"):
            against = rf"\A(?:{against})\Z"
    if not against.startswith("(?i)"):
        against = f"(?i){against}"
    return "reunmatches" if opposite else "rematches", against


# Most ways a regular expression may have of matching from one starting point,
# as _ways_to_match() counts them. Enough for a list of 5,000 words with a few
# endings, and trying them all takes a millisecond or two on a long word.
_MAX_WAYS = 30_000


def _ways_to_match(pattern):
    """Roughly how many ways a regular expression can be tried from one starting
    point before it gives up. Choices one after another multiply, so ten ".*" in
    a row can take hours on a single long word."""
    word = 30  # characters a repeat might cover

    def ways(items):
        total = 1
        for operation, value in items:
            if operation is _regex_parser.BRANCH:
                total *= sum(ways(option) for option in value[1])
            elif operation in _REPEATS:
                fewest, most, body = value
                inside = ways(body)
                if most > 1 and most != fewest:
                    total *= word * inside
                elif most == fewest:
                    total *= inside ** min(most, word)
                else:
                    total *= 1 + inside
            elif operation is _regex_parser.SUBPATTERN:
                total *= ways(value[-1])
            elif operation in (_regex_parser.ASSERT, _regex_parser.ASSERT_NOT):
                total *= ways(value[1])
            elif operation is _regex_parser.ATOMIC_GROUP:
                total *= ways(value)
            elif operation is _regex_parser.GROUPREF_EXISTS:
                total *= ways(value[1]) + (ways(value[2]) if value[2] else 1)
            if total > _MAX_WAYS:
                break
        return total

    return ways(_regex_parser.parse(pattern))


def _can_backtrack_forever(pattern):
    """True if a regular expression repeats something that can itself match in
    several ways ("(a+)+", "(a|ab)*"), which can take exponentially long."""
    def walk(node, inside_repeat):
        if isinstance(node, _regex_parser.SubPattern):
            return any(walk(item, inside_repeat) for item in node)
        if isinstance(node, tuple) and node:
            if node[0] in _REPEATS:
                _, highest, body = node[1]
                return inside_repeat or walk(body, inside_repeat or highest > 1)
            if node[0] is _regex_parser.BRANCH and inside_repeat:
                return True
            return any(walk(item, inside_repeat) for item in node[1:])
        if isinstance(node, list):
            return any(walk(item, inside_repeat) for item in node)
        return False

    return walk(_regex_parser.parse(pattern), False)


def check_recode_rules(contents):
    """Check an uploaded fave-recode ruleset and return its cleaned rules, with
    conditions on words rewritten to ignore case."""
    data = _load_yaml(contents, "recoding rules")
    if not isinstance(data, list) or not data:
        raise UserFacingError(
            "The recoding rules file should be a list of rules, each starting with \"- rule: name\"."
        )
    if len(data) > _MAX_RULES:
        raise UserFacingError(f"The recoding rules file has more than {_MAX_RULES} rules.")

    rules = []
    for number, rule in enumerate(data, 1):
        def bad(problem):
            name = rule.get("rule") if isinstance(rule, dict) else None
            called = f" (\"{name}\")" if isinstance(name, str) else ""
            return UserFacingError(f"Recoding rule {number}{called}: {problem}")

        if not isinstance(rule, dict) or set(rule) - {"rule", "conditions", "return", "updates"}:
            raise bad("a rule can have only \"rule\", \"conditions\", and \"return\".")
        if not isinstance(rule.get("rule"), str):
            raise bad("it needs a name, as in \"- rule: name\".")
        if rule.get("updates", "label") != "label":
            raise bad("\"updates\" can only be \"label\".")
        output = rule.get("return")
        if not isinstance(output, str):
            raise bad("\"return\" must be text. Put it in quotes if it's a number or a word like no or on.")
        # {label} is the original label, {LR} new-fave's own placeholder in
        # cmu2phila. Anything else in braces could reach into Python objects.
        if len(output) > 40 or re.search(r"[{}]", re.sub(r"\{(label|LR)\}", "", output)):
            raise bad("\"return\" must be a label of up to 40 characters. The only placeholder allowed is {label}.")

        conditions = rule.get("conditions")
        if not isinstance(conditions, list) or not 1 <= len(conditions) <= 50:
            raise bad("it needs a list of conditions.")
        cleaned = []
        for condition in conditions:
            if not isinstance(condition, dict) or set(condition) != {"attribute", "relation", "set"}:
                raise bad("each condition needs exactly \"attribute\", \"relation\", and \"set\".")
            attribute, relation, against = (condition[k] for k in ("attribute", "relation", "set"))
            parts = attribute.split(".") if isinstance(attribute, str) else []
            if (not parts or len(parts) > 8 or set(parts) - _PATH_PARTS
                    or parts[-1] not in ("label", "sub_labels")):
                raise bad(f"\"{attribute}\" isn't a supported attribute. Use label, fol.label, prev.label, inword.label, or a longer path like them.")
            if relation not in _RELATIONS:
                raise bad(f"\"{relation}\" isn't a relation. Use one of: {', '.join(sorted(_RELATIONS))}.")
            if relation in ("in", "not in"):
                if not isinstance(against, list) or not against:
                    raise bad(f"\"{relation}\" needs a list of labels in \"set\".")
                if odd := [x for x in against if not isinstance(x, str)]:
                    raise bad(f"put quotes around every item in \"set\". YAML read one of them as {odd[0]!r} instead of text (it does that to words like NO and ON).")
                if len(against) > 5000:
                    raise bad("\"set\" has more than 5000 items.")
            elif not isinstance(against, str):
                raise bad(f"\"{relation}\" needs a single piece of text in \"set\", in quotes if it's a number or a word like NO.")
            if relation in ("rematches", "reunmatches"):
                if parts[-1] != "label":
                    raise bad("regular expressions only work on a label.")
                try:
                    risky = _can_backtrack_forever(against) or _ways_to_match(against) > _MAX_WAYS
                except (re.error, OverflowError, RecursionError):
                    raise bad(f"\"{against[:60]}\" isn't a valid regular expression.")
                if risky:
                    raise bad("its regular expression is too complex. It has too many repeats or alternatives, or a repeated group with more of them inside it.")
            if _is_a_word(attribute):
                relation, against = _ignoring_case(relation, against)
            cleaned.append({"attribute": attribute, "relation": relation, "set": against})
        rules.append({"rule": rule["rule"], "conditions": cleaned, "return": output})
    return rules


_TIME_KEYS = ("prop_time", "rel_time", "time")
_LANDMARK = re.compile(r"\bf[1-3]\.(?:min|max)\.(?:time|rel_time|prop_time)\b")


def _check_expression(expression, where):
    """Check one measurement-point expression, e.g. "f1.max.prop_time / 2"."""
    problem = UserFacingError(
        f"Measurement-point rules, {where}: \"{str(expression)[:60]}\" isn't a supported point. Use a "
        "number, or a landmark like f1.max.prop_time, with + - * / and parentheses."
    )
    if isinstance(expression, bool) or not isinstance(expression, (str, int, float)):
        raise problem
    text = str(expression).strip()
    if not text or len(text) > 100:
        raise problem
    try:
        tree = ast.parse(_LANDMARK.sub("(0.5)", text), mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        raise problem
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
               ast.Add, ast.Sub, ast.Mult, ast.Div, ast.USub, ast.UAdd)
    for node in ast.walk(tree):
        if not isinstance(node, allowed) or (
            isinstance(node, ast.Constant) and type(node.value) not in (int, float)
        ):
            raise problem
    # new-fave's own check accepts only digits and + - * / . ( ), so 1e3 or
    # 0x10, though harmless, would fail there after the job had queued.
    if re.search(r"[^\d+\-*/.()\s]", _LANDMARK.sub("", text)):
        raise problem
    return text


def check_point_rules(contents):
    """Check an uploaded measurement-point heuristic and return a cleaned copy."""
    data = _load_yaml(contents, "measurement-point rules")
    if not isinstance(data, dict) or not isinstance(data.get("default"), dict):
        raise UserFacingError(
            "The measurement-point rules file needs a \"default\" entry, for example "
            "default: {prop_time: \"1/3\"}."
        )

    def one_time(entry, where):
        keys = [k for k in entry if k != "label"]
        if len(keys) != 1 or keys[0] not in _TIME_KEYS:
            raise UserFacingError(
                f"Measurement-point rules, {where}: give exactly one of {', '.join(_TIME_KEYS)}."
            )
        return {keys[0]: _check_expression(entry[keys[0]], where)}

    specifics = data.get("specifics") or []
    if not isinstance(specifics, list) or len(specifics) > _MAX_RULES:
        raise UserFacingError("Measurement-point rules: \"specifics\" should be a list of vowels.")
    cleaned = []
    for entry in specifics:
        label = entry.get("label") if isinstance(entry, dict) else None
        if not isinstance(label, str):
            raise UserFacingError("Measurement-point rules: every entry under \"specifics\" needs a label, in quotes.")
        cleaned.append({"label": label, **one_time(entry, f"\"{label}\"")})
    if len({entry["label"] for entry in cleaned}) != len(cleaned):
        # new-fave silently ignores both rules when a label appears twice.
        raise UserFacingError("Measurement-point rules: each label can appear only once under \"specifics\".")
    name = data.get("heuristic")
    return {
        "heuristic": name[:40] if isinstance(name, str) else "custom",
        "default": one_time(data["default"], "\"default\""),
        "specifics": cleaned,
    }


def fixed_point_rules(percent):
    """Rules that measure every vowel the same percentage of the way through."""
    return {
        "heuristic": f"{percent}% point",
        "default": {"prop_time": str(round(percent / 100, 5))},
        "specifics": [],
    }


def write_rules(rules, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(rules, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return path


# ── Reference values ─────────────────────────────────────────────────────────

MAX_REFERENCE_BYTES = 50 * 1024 * 1024
MAX_REFERENCE_FILES = 200
# new-fave compares nine numbers per vowel (three coefficients for each of three
# formants) with a class's mean and covariance, which takes at least ten tokens
# to compute. Classes with fewer have no effect.
MIN_REFERENCE_TOKENS = 10
_REFERENCE_KINDS = ("logparam", "param")
_REFERENCE_COLUMNS = ["file_name", "group", "id", "label", "param", "F1", "F2", "F3"]


def reference_kind(filename):
    """
    Which kind of new-fave output a file is, going by its name, or None.

    new-fave also accepts _points.csv files as references, but (as of 1.3.0) it
    rescales their bandwidths and not the ones it compares them with, so they
    pull the choice of ceiling the wrong way. They're refused here.
    """
    for kind in _REFERENCE_KINDS:
        if filename.lower().endswith(f"_{kind}.csv"):
            return kind
    return None


def save_reference_files(files, folder):
    """
    Check new-fave output files uploaded as reference values, and save what
    new-fave reads from them as one file in `folder`.

    `files` is a list of (filename, bytes). Returns {"kind", "dir", "files",
    "labels"}, where labels are the vowel classes with enough tokens to be used.
    """
    kinds = {name: reference_kind(name) for name, _ in files}
    if odd := [name for name, kind in kinds.items() if kind is None]:
        raise UserFacingError(
            f"{odd[0]} can't be used as reference values. Upload new-fave output files whose names "
            "end in _logparam.csv or _param.csv."
        )
    if len(set(kinds.values())) > 1:
        raise UserFacingError(
            "Reference files must all be the same kind: all _logparam.csv or all _param.csv. "
            "new-fave uses only one kind at a time."
        )
    kind = next(iter(kinds.values()))

    tables = []
    seen = set()
    for number, (name, contents) in enumerate(files, 1):
        if contents in seen:  # the same file twice would count its vowels twice
            continue
        seen.add(contents)
        try:
            table = pl.read_csv(contents, infer_schema_length=None)
        except Exception:
            raise UserFacingError(f"VoxHumana couldn't read {name} as a CSV file.")
        if missing := [c for c in _REFERENCE_COLUMNS if c not in table.columns]:
            raise UserFacingError(
                f"{name} is missing the column{'s' if len(missing) > 1 else ''} {', '.join(missing)}, "
                "so it can't be used as reference values."
            )
        try:
            table = table.select(
                # Numbered, so two files from the same recording don't clash.
                pl.concat_str(pl.lit(f"{number}:"), pl.col("file_name").cast(pl.String)).alias("file_name"),
                pl.col("group", "id", "label").cast(pl.String),
                pl.col("param", "F1", "F2", "F3").cast(pl.Float64),
            )
        except Exception:
            raise UserFacingError(f"{name} has something other than numbers in its formant columns.")
        table = table.drop_nulls().filter(
            pl.all_horizontal(pl.col("F1", "F2", "F3").is_finite()), pl.col("param").is_in([0, 1, 2])
        )
        token = ["file_name", "group", "id", "label"]
        if table.select(token + ["param"]).is_duplicated().any():
            raise UserFacingError(
                f"{name} lists the same vowel more than once, so it can't be used as reference values."
            )
        # new-fave needs all three coefficients of a token
        tables.append(table.filter(pl.len().over(token) == 3))

    reference = pl.concat(tables).filter(
        pl.struct("file_name", "group", "id").n_unique().over("label") >= MIN_REFERENCE_TOKENS
    )
    if reference.is_empty():
        raise UserFacingError(
            f"The reference files have no vowel class with at least {MIN_REFERENCE_TOKENS} tokens, "
            "which new-fave needs before it can use one. Add files from more or longer recordings."
        )
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    reference.write_csv(folder / f"reference_{kind}.csv")
    return {
        "kind": kind,
        "dir": str(folder),
        "files": [name for name, _ in files],
        "labels": sorted(reference["label"].unique()),
    }
