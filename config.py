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

# Astropy uses UTC internally. The chosen instant makes the otherwise
# underspecified observation time reproducible; the sky is a full-sphere map.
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

PHASES = (
    Phase("Búsqueda", 1, 216),
    Phase("Foco en Hidra", 217, 240),
    Phase("Acercamiento", 241, 600),
    Phase("Primera señal", 601, 720),
    Phase("Sistema Solar", 721, 912),
    Phase("Aceleración", 913, 1080),
    Phase("Revelación binaria", 1081, 1200),
    Phase("Órbita acelerada", 1201, 1440),
)

PLANETS = (
    ("mercury", "Mercurio", (0.72, 0.63, 0.48)),
    ("venus", "Venus", (1.00, 0.77, 0.43)),
    ("mars", "Marte", (1.00, 0.28, 0.12)),
    ("jupiter", "Júpiter", (0.94, 0.68, 0.42)),
    ("saturn", "Saturno", (0.95, 0.82, 0.56)),
    ("uranus", "Urano", (0.36, 0.80, 0.86)),
    ("neptune", "Neptuno", (0.24, 0.42, 1.00)),
)

# Reference values used by the illustrative Solar System model. Orbital
# distances use a deliberate power-law compression: a scene unit is not an AU.
# Planetary sizes preserve diameter ratios, with a separate normalized scale.
SOLAR_SYSTEM_SEMI_MAJOR_AXIS_AU = {
    "Mercurio": 0.387,
    "Venus": 0.723,
    "Tierra": 1.000,
    "Marte": 1.524,
    "Júpiter": 5.203,
    "Saturno": 9.537,
    "Urano": 19.191,
    "Neptuno": 30.070,
}

SOLAR_SYSTEM_DIAMETER_TO_EARTH = {
    "Mercurio": 0.383,
    "Venus": 0.949,
    "Tierra": 1.000,
    "Marte": 0.532,
    "Júpiter": 11.209,
    "Saturno": 9.449,
    "Urano": 4.007,
    "Neptuno": 3.883,
}

SOLAR_SYSTEM_DISTANCE_ANCHOR_AU = 0.387
SOLAR_SYSTEM_DISTANCE_POWER = 0.45
SOLAR_SYSTEM_DISTANCE_INNER_SCENE_UNITS = 2.2
SOLAR_SYSTEM_DISTANCE_OUTER_SCENE_UNITS = 19.5


def solar_system_scene_radius(semi_major_axis_au: float) -> float:
    """Map a physical semi-major axis to a compressed, monotonic scene radius."""
    from math import pow

    reference = SOLAR_SYSTEM_DISTANCE_ANCHOR_AU
    normalized = semi_major_axis_au / reference
    outer_reference = SOLAR_SYSTEM_SEMI_MAJOR_AXIS_AU["Neptuno"] / reference
    scale = (
        SOLAR_SYSTEM_DISTANCE_OUTER_SCENE_UNITS
        - SOLAR_SYSTEM_DISTANCE_INNER_SCENE_UNITS
    ) / (
        pow(outer_reference, SOLAR_SYSTEM_DISTANCE_POWER) - 1.0
    )
    return (
        SOLAR_SYSTEM_DISTANCE_INNER_SCENE_UNITS
        + scale
        * (
            pow(normalized, SOLAR_SYSTEM_DISTANCE_POWER)
            - 1.0
        )
    )


EARTH_SCENE_RADIUS = 0.21

PALETTE = {
    "background": (0.004, 0.008, 0.025, 1.0),
    "star_white": (0.76, 0.86, 1.0, 1.0),
    "star_warm": (1.0, 0.68, 0.39, 1.0),
    "star_blue": (0.48, 0.68, 1.0, 1.0),
    "accent": (0.35, 0.83, 1.0, 1.0),
    "kelu_primary": (0.75, 0.19, 0.075, 1.0),
    "kelu_secondary": (0.96, 0.43, 0.16, 1.0),
}
