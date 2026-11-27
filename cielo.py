"""Astronomical positions for the March 1997 observing scene.

Astropy is imported lazily so the pure coordinate helpers remain testable
outside Blender. The render itself requires Astropy; missing dependencies are
reported with an actionable error instead of silently substituting data.
"""

from dataclasses import dataclass
from math import cos, radians, sin

from config import (
    KELU_DEC_DMS,
    KELU_RA_HMS,
    OBSERVATION_TIME,
    OBSERVATORY_ELEVATION_M,
    OBSERVATORY_LATITUDE_DEG,
    OBSERVATORY_LONGITUDE_DEG,
    PLANETS,
)


@dataclass(frozen=True)
class SkyPosition:
    """A topocentric sky position and its corresponding unit direction."""

    name: str
    azimuth_deg: float
    altitude_deg: float
    direction: tuple[float, float, float]
    heliocentric_longitude_deg: float | None = None


def direction_from_altaz(azimuth_deg: float, altitude_deg: float) -> tuple[float, float, float]:
    """Map astronomical azimuth (north through east) and altitude to XYZ.

    The scene uses a right-handed local frame: +X east, +Y north, +Z up.
    """
    azimuth = radians(azimuth_deg)
    altitude = radians(altitude_deg)
    horizontal = cos(altitude)
    return (
        horizontal * sin(azimuth),
        horizontal * cos(azimuth),
        sin(altitude),
    )


def calculate_sky() -> tuple[SkyPosition, list[SkyPosition]]:
    """Return Kelu-1 and apparent planet positions for La Silla at the
    configured UTC instant.

    Astropy's bundled ephemeris avoids a network download, and disabling IERS
    downloads keeps headless builds deterministic and offline-capable.
    """
    try:
        import numpy
        import astropy.units as units
        from astropy.coordinates import (
            AltAz,
            EarthLocation,
            FK5,
            SkyCoord,
            get_body,
            get_body_barycentric,
            solar_system_ephemeris,
        )
        from astropy.time import Time
        from astropy.utils import iers
    except ImportError as error:
        raise RuntimeError(
            "Falta Astropy en el Python de Blender. Instálalo en ese entorno "
            "(consulta README.md) y vuelve a ejecutar el render."
        ) from error

    iers.conf.auto_download = False
    observation_time = Time(OBSERVATION_TIME)
    location = EarthLocation(
        lat=OBSERVATORY_LATITUDE_DEG * units.deg,
        lon=OBSERVATORY_LONGITUDE_DEG * units.deg,
        height=OBSERVATORY_ELEVATION_M * units.m,
    )
    observing_frame = AltAz(
        obstime=observation_time,
        location=location,
        pressure=0 * units.hPa,
    )

    ra_hours, ra_minutes, ra_seconds = KELU_RA_HMS
    dec_degrees, dec_minutes, dec_seconds = KELU_DEC_DMS
    dec_sign = -1 if dec_degrees < 0 else 1
    kelu_icrs = SkyCoord(
        ra=(ra_hours + ra_minutes / 60 + ra_seconds / 3600) * units.hourangle,
        dec=(
            dec_degrees
            + dec_sign * (dec_minutes / 60 + dec_seconds / 3600)
        )
        * units.deg,
        frame=FK5(equinox=Time("J2000")),
    )
    kelu_altaz = kelu_icrs.transform_to(observing_frame)
    kelu = SkyPosition(
        name="Kelu-1",
        azimuth_deg=float(kelu_altaz.az.deg),
        altitude_deg=float(kelu_altaz.alt.deg),
        direction=direction_from_altaz(
            float(kelu_altaz.az.deg), float(kelu_altaz.alt.deg)
        ),
    )

    planets: list[SkyPosition] = []
    with solar_system_ephemeris.set("builtin"):
        sun_position = get_body_barycentric("sun", observation_time)
        for body_name, display_name, _ in PLANETS:
            apparent = get_body(body_name, observation_time, location=location)
            horizontal = apparent.transform_to(observing_frame)
            planet_position = get_body_barycentric(body_name, observation_time)
            heliocentric = (planet_position.xyz - sun_position.xyz).to(units.au)
            obliquity = numpy.radians(23.43928)
            ecliptic_y = (
                heliocentric[1].value * numpy.cos(obliquity)
                + heliocentric[2].value * numpy.sin(obliquity)
            )
            longitude = float(
                numpy.degrees(
                    numpy.arctan2(ecliptic_y, heliocentric[0].value)
                ) % 360
            )
            azimuth = float(horizontal.az.deg)
            altitude = float(horizontal.alt.deg)
            planets.append(
                SkyPosition(
                    name=display_name,
                    azimuth_deg=azimuth,
                    altitude_deg=altitude,
                    direction=direction_from_altaz(azimuth, altitude),
                    heliocentric_longitude_deg=longitude,
                )
            )

    return kelu, planets
