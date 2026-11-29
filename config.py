"""Shared scientific, narrative, and render settings for the Kelu-1 film."""

from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class Phase:
    """Inclusive frame boundaries for one beat in the 60-second storyboard."""

    name: str
    start: int
    end: int


FPS = 24
DURATION_SECONDS = 60
TOTAL_FRAMES = FPS * DURATION_SECONDS
RESOLUTION = (1280, 720)
SCENE_UNITS_PER_AU = 1.0

# Astropy uses UTC internally. The instant is also the epoch for the initial
# solar-system state vectors and the start of the accelerated simulation.
OBSERVATION_TIME = datetime(1997, 3, 15, 0, 0, tzinfo=timezone.utc)
OBSERVATORY_LATITUDE_DEG = -29.26
OBSERVATORY_LONGITUDE_DEG = -70.73
OBSERVATORY_ELEVATION_M = 2400

KELU_RA_HMS = (13, 5, 40.196)
KELU_DEC_DMS = (-25, 41, 5.99)
KELU_DISTANCE_LY = 61.0
KELU_DISTANCE_PC = 18.6

ORBIT_SEMIMAJOR_AXIS_AU = 6.4
ORBIT_PERIOD_YEARS = 40.0
ORBIT_INCLINATION_DEG = 84.9
ORBIT_ECCENTRICITY = 0.20

# The opening time-lapse lasts until the camera reaches the outer Solar System.
# At that frame, Neptune has completed exactly two revolutions.
TIME_LAPSE_END_FRAME = 840
TIME_LAPSE_RAMP_SECONDS = 5.0
NEPTUNE_REVOLUTIONS_BEFORE_DEPARTURE = 2
SOLAR_OVERVIEW_DISTANCE_AU = 120.0
SOLAR_EDGE_DISTANCE_AU = 120.0
KELU_APPROACH_DISTANCE_AU = 30.0
KELU_CLOSEUP_DISTANCE_AU = 0.01

PHASES = (
    Phase("1997 · Inicio", 1, 48),
    Phase("Vueltas planetarias", 49, 840),
    Phase("Borde del Sistema Solar", 841, 900),
    Phase("Travesía de 61 años luz", 901, 1080),
    Phase("Sistema binario Kelu-1", 1081, 1440),
)

PLANETS = (
    ("mercury", "Mercurio", (0.72, 0.63, 0.48)),
    ("venus", "Venus", (1.00, 0.77, 0.43)),
    ("earth", "Tierra", (0.22, 0.53, 1.0)),
    ("mars", "Marte", (1.00, 0.28, 0.12)),
    ("jupiter", "Júpiter", (0.94, 0.68, 0.42)),
    ("saturn", "Saturno", (0.95, 0.82, 0.56)),
    ("uranus", "Urano", (0.36, 0.80, 0.86)),
    ("neptune", "Neptuno", (0.24, 0.42, 1.00)),
)

# NASA Planetary Fact Sheet equatorial/polar radii in km. These are input
# measurements; cielo.py converts them to AU with Astropy before scene creation.
PLANET_RADII_KM = {
    "Mercurio": (2439.7, 2439.7),
    "Venus": (6051.8, 6051.8),
    "Tierra": (6378.1, 6356.8),
    "Marte": (3396.2, 3376.2),
    "Júpiter": (71492.0, 66854.0),
    "Saturno": (60268.0, 54364.0),
    "Urano": (25559.0, 24973.0),
    "Neptuno": (24764.0, 24341.0),
}

# Guide curves are annotations, not physical objects. Their widths are kept
# small relative to AU-scale orbits so that they remain visible in wide shots.
SOLAR_ORBIT_LINE_WIDTH_AU = 0.06
KELU_ORBIT_LINE_WIDTH_AU = 0.02

PALETTE = {
    "background": (0.004, 0.008, 0.025, 1.0),
    "star_white": (0.76, 0.86, 1.0, 1.0),
    "star_warm": (1.0, 0.68, 0.39, 1.0),
    "star_blue": (0.48, 0.68, 1.0, 1.0),
    "accent": (0.35, 0.83, 1.0, 1.0),
    "kelu_primary": (0.75, 0.19, 0.075, 1.0),
    "kelu_secondary": (0.96, 0.43, 0.16, 1.0),
}
