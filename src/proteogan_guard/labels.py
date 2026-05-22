from __future__ import annotations

MODEL_LABEL_COLUMNS = [
    "label_aggregation_caution",
    "label_charge_extreme",
    "label_low_complexity_caution",
    "label_cysteine_rich",
    "label_length_caution",
]

RULE_ONLY_LABEL_COLUMNS = [
    "label_developability_caution",
    "label_noncanonical_residue_present",
    "label_stop_or_gap_present",
]

LABEL_COLUMNS = MODEL_LABEL_COLUMNS + RULE_ONLY_LABEL_COLUMNS


def derive_labels(row: dict, cfg: dict) -> dict:
    f = cfg["features"]

    noncanonical = int(row.get("canonical_fraction", 1.0) < 1.0)
    stop_or_gap = int(row.get("stop_or_gap_count", 0) > 0)

    length_caution = (
        row.get("length", 0) < int(f["min_reasonable_length"])
        or row.get("length", 0) > int(f["max_reasonable_length"])
    )

    aggregation = (
        row.get("hydrophobic_fraction", 0.0) >= float(f["hydrophobic_fraction_caution"])
        or row.get("instability_proxy", 0.0) >= float(f["instability_proxy_caution"])
        or row.get("longest_homopolymer", 0) >= int(f["homopolymer_run_caution"])
    )

    charge_extreme = (
        row.get("charged_fraction", 0.0) >= float(f["charged_fraction_caution"])
        or abs(row.get("net_charge_proxy", 0.0)) >= float(f["net_charge_abs_caution"])
    )

    low_complexity = (
        row.get("low_complexity_fraction", 0.0)
        >= float(f["low_complexity_fraction_caution"])
    )

    cysteine_rich = (
        row.get("cysteine_fraction", 0.0)
        >= float(f["cysteine_fraction_caution"])
    )

    developability_caution = (
        aggregation
        or charge_extreme
        or low_complexity
        or cysteine_rich
        or length_caution
        or noncanonical
        or stop_or_gap
        or row.get("glyco_motif_count", 0) >= int(f["glyco_motif_caution"])
    )

    return {
        "label_developability_caution": int(developability_caution),
        "label_aggregation_caution": int(aggregation),
        "label_charge_extreme": int(charge_extreme),
        "label_low_complexity_caution": int(low_complexity),
        "label_cysteine_rich": int(cysteine_rich),
        "label_length_caution": int(length_caution),
        "label_noncanonical_residue_present": int(noncanonical),
        "label_stop_or_gap_present": int(stop_or_gap),
    }
