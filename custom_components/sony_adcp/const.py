"""Constants for the Sony ADCP integration."""

from datetime import timedelta

DOMAIN = "sony_adcp"
MODEL = "VPL-VW295ES"
SCAN_INTERVAL = timedelta(seconds=30)

# Queries sent on every poll. The `timer` reply holds the light source hours.
# `error ?` and `signal ?` come from the Sony "Protocol Manual (Supported Command
# List)": https://community.jeedom.com/uploads/short-url/90hLTY2VlQjjwLJoVjX5BQ6U3dZ.pdf
# (section 2-1-2, sys_stat). That edition does not list the VPL-VW295ES.
QUERIES = (
    "power_status",
    "input",
    "picture_mode",
    "aspect",
    "timer",
    "error",
    "signal",
)

POWER_ON_STATES = ("startup", "on")
COOLING_STATES = ("cooling1", "cooling2", "saving_cooling1", "saving_cooling2")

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
