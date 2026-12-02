"""Replay scoped population counts from operator-supplied record identifiers."""

SAMPLE_TOO_SMALL = "SAMPLE_TOO_SMALL"
_DOCUMENT_FIELDS = {"version", "rcm_sha256", "scope_period", "populations"}
_ROW_FIELDS = {"rcm_pointer", "population", "source_ref", "record_ids"}


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def population_counts(document, rcm_sha256, scope_period, control_pointers):
    """Return counts keyed by exact RCM occurrence and population declaration."""
    if not isinstance(document, dict) or set(document) != _DOCUMENT_FIELDS:
        raise ValueError("Invalid population evidence fields.")
    if type(document["version"]) is not int or document["version"] != 1:
        raise ValueError("Unsupported population evidence version.")
    if document["rcm_sha256"] != rcm_sha256 or document["scope_period"] != scope_period:
        raise ValueError("Population evidence differs from the selected RCM or scope period.")
    rows = document["populations"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("Population evidence requires at least one scoped record list.")
    counts = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != _ROW_FIELDS:
            raise ValueError("Invalid scoped population row.")
        pointer, description, source = (row["rcm_pointer"], row["population"], row["source_ref"])
        if not all(map(_text, (pointer, description, source))) or pointer not in control_pointers:
            raise ValueError("Population evidence requires a known RCM occurrence, population and source reference.")
        key = (pointer, description.strip())
        if key in counts:
            raise ValueError("Duplicate scoped population evidence.")
        ids = row["record_ids"]
        if not isinstance(ids, list) or not ids or not all(map(_text, ids)):
            raise ValueError("Population evidence must enumerate nonempty record identifiers.")
        if len(set(identifier.strip() for identifier in ids)) != len(ids):
            raise ValueError("Population evidence has duplicate record identifiers.")
        counts[key] = len(ids)
    return counts


def needs_small_sample_review(steps, rcm_pointer, counts):
    """Preserve the conservative flag when no exact population is evidenced."""
    flag_needed = False
    for step in steps:
        sampling = step.get("sampling_approach", {})
        if not isinstance(sampling, dict):
            raise ValueError("Invalid sampling approach in population review.")
        sample_size = sampling.get("sample_size")
        rationale = sampling.get("rationale")
        if sample_size is None:
            continue
        # JSON Schema integers include integral values written as 24.0.
        if type(sample_size) is not int and not (type(sample_size) is float and sample_size.is_integer()):
            raise ValueError("Invalid sample size in population review.")
        if sample_size < 1:
            raise ValueError("Sample size must be at least one in population review.")
        if sample_size >= 25 or _text(rationale):
            continue
        description = step.get("population")
        count = counts.get((rcm_pointer, description.strip())) if _text(description) else None
        if count is None or count > 100:
            flag_needed = True
    return flag_needed
