"""Astropy-backed epoch data and Keplerian propagation for the scene."""

from dataclasses import dataclass
from math import atan2, cos, pi, sin, sqrt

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
    """Kelu-1's apparent local position and inertial line-of-sight direction."""

    name: str
    azimuth_deg: float
    altitude_deg: float
    direction: tuple[float, float, float]
    icrs_direction: tuple[float, float, float]


@dataclass(frozen=True)
class KeplerOrbit:
    """Bound heliocentric orbit in AU, oriented by orthonormal ICRS vectors."""

    name: str
    semi_major_axis_au: float
    eccentricity: float
    period_years: float
    initial_mean_anomaly_rad: float
    perihelion_direction: tuple[float, float, float]
    transverse_direction: tuple[float, float, float]

    def __post_init__(self):
        if self.semi_major_axis_au <= 0 or self.period_years <= 0:
            raise ValueError("El semieje mayor y el período deben ser positivos.")
        if not 0 <= self.eccentricity < 1:
            raise ValueError("La excentricidad debe definir una órbita elíptica.")

    def position_at_years(self, elapsed_years: float) -> tuple[float, float, float]:
        """Return the heliocentric position at a time from the 1997 epoch."""
        mean_anomaly = (
            self.initial_mean_anomaly_rad
            + 2.0 * pi * elapsed_years / self.period_years
        )
        mean_anomaly = (mean_anomaly + pi) % (2.0 * pi) - pi
        eccentric_anomaly = mean_anomaly
        for _ in range(12):
            residual = (
                eccentric_anomaly
                - self.eccentricity * sin(eccentric_anomaly)
                - mean_anomaly
            )
            eccentric_anomaly -= residual / (
                1.0 - self.eccentricity * cos(eccentric_anomaly)
            )

        x = self.semi_major_axis_au * (cos(eccentric_anomaly) - self.eccentricity)
        y = (
            self.semi_major_axis_au
            * sqrt(1.0 - self.eccentricity**2)
            * sin(eccentric_anomaly)
        )
        return tuple(
            x * self.perihelion_direction[index]
            + y * self.transverse_direction[index]
            for index in range(3)
        )


def direction_from_altaz(
    azimuth_deg: float, altitude_deg: float
) -> tuple[float, float, float]:
    """Map north-through-east azimuth and altitude to local east/north/up XYZ."""
    from math import cos, radians, sin

    azimuth = radians(azimuth_deg)
    altitude = radians(altitude_deg)
    horizontal = cos(altitude)
    return (
        horizontal * sin(azimuth),
        horizontal * cos(azimuth),
        sin(altitude),
    )


def orbit_from_state_vectors(
    name: str,
    position_au: tuple[float, float, float],
    velocity_au_per_year: tuple[float, float, float],
    gravitational_parameter_au3_per_year2: float,
) -> KeplerOrbit:
    """Derive a two-body osculating ellipse from a state at the epoch."""
    import numpy

    position = numpy.asarray(position_au, dtype=float)
    velocity = numpy.asarray(velocity_au_per_year, dtype=float)
    radius = float(numpy.linalg.norm(position))
    angular_momentum = numpy.cross(position, velocity)
    angular_momentum_norm = float(numpy.linalg.norm(angular_momentum))
    if radius <= 0 or angular_momentum_norm <= 0:
        raise ValueError(f"El estado inicial de {name} no define una órbita.")

    mu = gravitational_parameter_au3_per_year2
    if mu <= 0:
        raise ValueError("El parámetro gravitacional debe ser positivo.")
    energy = float(numpy.dot(velocity, velocity)) / 2.0 - mu / radius
    if energy >= 0:
        raise ValueError(f"La órbita de {name} no es elíptica.")

    semi_major_axis = -mu / (2.0 * energy)
    eccentricity_vector = (
        numpy.cross(velocity, angular_momentum) / mu - position / radius
    )
    eccentricity = float(numpy.linalg.norm(eccentricity_vector))
    if eccentricity >= 1.0:
        raise ValueError(f"La órbita derivada de {name} no está ligada.")

    angular_momentum_direction = angular_momentum / angular_momentum_norm
    perihelion = (
        eccentricity_vector / eccentricity
        if eccentricity > 1e-10
        else position / radius
    )
    transverse = numpy.cross(angular_momentum_direction, perihelion)
    transverse /= numpy.linalg.norm(transverse)

    cosine_true_anomaly = float(numpy.dot(position / radius, perihelion))
    sine_true_anomaly = float(numpy.dot(position / radius, transverse))
    true_anomaly = atan2(sine_true_anomaly, cosine_true_anomaly)
    eccentric_anomaly = 2.0 * atan2(
        sqrt(1.0 - eccentricity) * sin(true_anomaly / 2.0),
        sqrt(1.0 + eccentricity) * cos(true_anomaly / 2.0),
    )
    mean_anomaly = eccentric_anomaly - eccentricity * sin(eccentric_anomaly)
    period = 2.0 * pi * sqrt(
        semi_major_axis**3 / gravitational_parameter_au3_per_year2
    )

    return KeplerOrbit(
        name=name,
        semi_major_axis_au=semi_major_axis,
        eccentricity=eccentricity,
        period_years=period,
        initial_mean_anomaly_rad=mean_anomaly,
        perihelion_direction=tuple(float(value) for value in perihelion),
        transverse_direction=tuple(float(value) for value in transverse),
    )


def calculate_kelu_sky() -> SkyPosition:
    """Transform Kelu-1's J2000 coordinates to La Silla and ICRS."""
    try:
        import astropy.units as units
        from astropy.coordinates import AltAz, EarthLocation, FK5, SkyCoord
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
    ra_hours, ra_minutes, ra_seconds = KELU_RA_HMS
    dec_degrees, dec_minutes, dec_seconds = KELU_DEC_DMS
    dec_sign = -1 if dec_degrees < 0 else 1
    kelu = SkyCoord(
        ra=(ra_hours + ra_minutes / 60 + ra_seconds / 3600) * units.hourangle,
        dec=(
            dec_degrees
            + dec_sign * (dec_minutes / 60 + dec_seconds / 3600)
        )
        * units.deg,
        frame=FK5(equinox=Time("J2000")),
    )
    horizontal = kelu.transform_to(
        AltAz(
            obstime=observation_time,
            location=location,
            pressure=0 * units.hPa,
        )
    )
    inertial_direction = kelu.icrs.cartesian.xyz.value
    norm = sum(component**2 for component in inertial_direction) ** 0.5
    icrs_direction = tuple(float(component / norm) for component in inertial_direction)
    azimuth = float(horizontal.az.deg)
    altitude = float(horizontal.alt.deg)
    return SkyPosition(
        name="Kelu-1",
        azimuth_deg=azimuth,
        altitude_deg=altitude,
        direction=direction_from_altaz(azimuth, altitude),
        icrs_direction=icrs_direction,
    )


def calculate_solar_orbits() -> tuple[KeplerOrbit, ...]:
    """Seed each planet's osculating orbit from Astropy's 1997 builtin ephemeris.

    The built-in ephemeris is used only at the documented epoch. The resulting
    two-body ellipses are propagated analytically so the time-lapse can extend
    beyond the built-in ephemeris' supported date range without network data.
    """
    try:
        import astropy.units as units
        from astropy.constants import G, M_sun
        from astropy.coordinates import (
            get_body_barycentric_posvel,
            solar_system_ephemeris,
        )
        from astropy.time import Time
    except ImportError as error:
        raise RuntimeError(
            "Falta Astropy en el Python de Blender. Instálalo en ese entorno "
            "(consulta README.md) y vuelve a ejecutar el render."
        ) from error

    observation_time = Time(OBSERVATION_TIME)
    gravitational_parameter = (G * M_sun).to_value(units.au**3 / units.yr**2)
    orbits = []
    with solar_system_ephemeris.set("builtin"):
        sun_position, sun_velocity = get_body_barycentric_posvel(
            "sun", observation_time
        )
        for body_name, display_name, _ in PLANETS:
            position, velocity = get_body_barycentric_posvel(
                body_name, observation_time
            )
            relative_position = (position.xyz - sun_position.xyz).to_value(units.au)
            relative_velocity = (velocity.xyz - sun_velocity.xyz).to_value(
                units.au / units.yr
            )
            orbits.append(
                orbit_from_state_vectors(
                    display_name,
                    tuple(float(value) for value in relative_position),
                    tuple(float(value) for value in relative_velocity),
                    gravitational_parameter,
                )
            )
    return tuple(orbits)


def radii_au_from_kilometers(radii_km: tuple[float, float]) -> tuple[float, float]:
    """Convert equatorial/polar radii to AU with Astropy's unit system."""
    try:
        import astropy.units as units
    except ImportError as error:
        raise RuntimeError(
            "Falta Astropy en el Python de Blender; no se pueden convertir "
            "las dimensiones físicas de los cuerpos."
        ) from error
    return tuple(
        float((radius * units.km).to_value(units.au)) for radius in radii_km
    )
