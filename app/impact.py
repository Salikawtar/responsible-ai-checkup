"""Impact level: a short estimate inspired by the federal Algorithmic Impact Assessment.

Each answer gives points (see rules/impact-level.yaml). Points divided by the
maximum gives a percentage, and the percentage gives a level from 1 to 4.

This is an ESTIMATE. Only the official AIA gives an official level.
"""

from app.rules import load_impact_config


def estimate(system):
    """Work out the estimated impact level for one system.

    Returns a dict:
        level    1 to 4, or None when an answer is missing
        percent  the score as a percentage, or None
        missing  the facts we still need
        label    "1".."4" for federal tools, "low" / "medium" / "high" for others
    """
    config = load_impact_config()
    points, maximum, missing = 0, 0, []

    for factor in config["factors"]:
        value = system.get(factor["fact"])
        maximum += max(factor["points"].values())
        if value is None:
            missing.append(factor["fact"])
        else:
            points += factor["points"][value]

    if missing:
        return {"level": None, "percent": None, "missing": missing, "label": None}

    percent = round(100 * points / maximum)
    level = next(band["level"] for band in config["levels"] if percent <= band["up_to_percent"])

    if system.get("org_type") == "federal_government":
        label = str(level)
    else:
        label = {1: "low", 2: "medium", 3: "high", 4: "high"}[level]
    return {"level": level, "percent": percent, "missing": [], "label": label}


def factor_names():
    """The facts the impact level is built from."""
    return [factor["fact"] for factor in load_impact_config()["factors"]]
