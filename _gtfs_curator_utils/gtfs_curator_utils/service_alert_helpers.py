""" """

from typing import Literal

import pandas as pd

ALERT_CAUSE_CATEGORIES = [
    "CONSTRUCTION",
    "DEMONSTRATION",
    "MAINTENANCE",
    "TECHNICAL_PROBLEM",
    "ACCIDENT",
    "POLICE_ACTIVITY",
    "MEDICAL_EMERGENCYWEATHER",
    "HOLIDAY",
    "OTHER_CAUSE",
    "UNKNOWN_CAUSE",
    # safety can be demonstration, medical emergency, policy activity, accident
]

ALERT_EFFECT_CATEGORIES = [
    "NO_SERVICE",
    "REDUCED_SERVICE",
    "MODIFIED_SERVICE",
    "ADDITIONAL_SERVICESIGNIFICANT_DELAYS",
    "DETOUR",
    "STOP_MOVED",
    "ACCESSIBILITY_ISSUE",
    "NO_EFFECT",
    "OTHER_EFFECT",
    "UNKNOWN_EFFECT",
]

DELAY_WORDS = [
    "delay",
    "suspended",
    "temporarily",
    "temporary",
    "stopped",
    "modify",
    "modified",
]

CANCEL_WORDS = [
    "close",
    "closed",
    "closure",
    "cancel",
    "no service",
    "miss",
    "missed stop",
    "missed trip",
]
SAFETY_WORDS = [
    "safety",
    "mechanical issue",
    "mechanical",
    "police",
    "police activity",
    "equipment",
    "staffing shortage",
]

WEATHER_WORDS = [
    "weather",
    "severe weather",
    "heavy rains",
    "king tide",
    "flood",
    "flooding",
    "flood watch",
    "rain",
    "extreme weather",
    "el nino",
    "storm",
]

SERVICE_RELOCATE_WORDS = [
    "construction",
    "reroute",
    "detour",
    "plan ahead",
    "missed stops",
    "moved",
    "bay change",
    "platform change",
    "relocation",
    "stop relocation",
    "stop moved",
]

ELEVATOR_WORDS = ["accessibility", "elevator", "out of service", "escalator"]

TEST_IGNORE_WORDS = ["test", "test alert", "disregard"]

HOLIDAY_WORDS = [
    "veterans day",
    "veteran's day",
    "thanksgiving",
    "thanksgiving day",
    "day after thanksgiving",
    "black friday",
    "black fri",
    "christmas",
    "christmas eve",
    "xmas",
    "new years",
    "new year's",
    "nye",
    "holiday",
    "holiday service",
    "service change",
    "service impact",
    "limited service",
    "no service",
    "reduced service",
    "modified",
]

HOLIDAY_DATE_WORDS = [
    "nov 11",
    "november 11",  # Veterans Day
    "nov 26",
    "november 26",
    "nov27",
    "november 27",  # thanksgiving and day after
    "dec 24",
    "december 24",
    "dec 25",
    "december 25",  # Christmas Eve and Christmas
    "dec 31",
    "december 31",
    "jan 1",
    "january 1",
]


def tag_based_on_keywords(text_col: str, list_of_words: list):
    """
    For service_alerts, might look at header column or message column.
    Look to see if any of the keywords exist, flag dummy variable as True if
    the word shows up.
    Use this to help sort all the different types of service_alerts there are.
    """
    if any(word in text_col.lower() for word in list_of_words):
        return True
    else:
        return False


def add_service_alert_flags(
    df: pd.DataFrame,
    header_description_col: str = "header_desc",
    flag_categories: Literal = [
        "delay",
        "cancel",
        "safety",
        "weather",
        "service_relocate",
        "elevator",
        "test_alerts",
        "holiday",
    ],
) -> pd.DataFrame:
    """
    Add the most common service alert categories as flag_{category}.
    The service alert header + description can contain multiple categories, so
    use dummy variables to see which flags might be relevant.
    """
    ALERT_CATEGORIES_DICT = {
        "delay": DELAY_WORDS,
        "cancel": CANCEL_WORDS,
        "safety": SAFETY_WORDS,
        "weather": WEATHER_WORDS,
        "service_relocate": SERVICE_RELOCATE_WORDS,
        "elevator": ELEVATOR_WORDS,
        "test_alerts": TEST_IGNORE_WORDS,
        "holiday": HOLIDAY_WORDS + HOLIDAY_DATE_WORDS,
    }

    for one_category in flag_categories:
        df[f"flag_{one_category}"] = df.apply(
            lambda x: tag_based_on_keywords(
                x[header_description_col], ALERT_CATEGORIES_DICT[one_category]
            ),
            axis=1,
        )

    return df


def count_number_of_flags(df: pd.DataFrame) -> pd.DataFrame:
    flag_cols = [c for c in df.columns if "flag_" in c]
    df["n_flags"] = df[flag_cols].sum(axis=1)

    return df
