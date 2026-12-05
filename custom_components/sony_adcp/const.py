"""Constants for the Sony ADCP integration."""

from datetime import timedelta

DOMAIN = "sony_adcp"
MODEL = "VPL-VW295ES"
SCAN_INTERVAL = timedelta(seconds=30)

# Queries sent on every poll. The `timer` reply holds the light source hours.
QUERIES = ("power_status", "input", "picture_mode", "aspect", "timer")

POWER_ON_STATES = ("startup", "on")

INPUTS = ["hdmi1", "hdmi2"]
PICTURE_MODES = [
    "cinema_film1",
    "cinema_film2",
    "ref",
    "tv",
    "photo",
    "game",
    "brt_cinema",
    "brt_tv",
    "user",
]
ASPECTS = ["normal", "v_stretch", "zoom_1_85", "zoom_2_35", "squeeze"]
