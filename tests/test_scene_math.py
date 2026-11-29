import math
import unittest

import astropy.units as units
from astropy.constants import R_sun

from camara import (
    current_phase,
    frame_at,
    simulation_years_at_frame,
    speed_label,
    time_scale_years_per_second,
)
from cielo import (
    KeplerOrbit,
    calculate_solar_orbits,
    direction_from_altaz,
    orbit_from_state_vectors,
    radii_au_from_kilometers,
)
from config import (
    FPS,
    NEPTUNE_REVOLUTIONS_BEFORE_DEPARTURE,
    PHASES,
    PLANET_RADII_KM,
    TIME_LAPSE_END_FRAME,
    TOTAL_FRAMES,
)


class SceneMathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.solar_orbits = calculate_solar_orbits()

    def test_altaz_maps_cardinal_directions_to_local_axes(self):
        east = direction_from_altaz(90, 0)
        zenith = direction_from_altaz(180, 90)
        self.assertAlmostEqual(east[0], 1.0)
        self.assertAlmostEqual(east[1], 0.0, places=7)
        self.assertAlmostEqual(zenith[2], 1.0)

    def test_storyboard_covers_one_minute(self):
        self.assertEqual(frame_at(60), TOTAL_FRAMES + 1)
        self.assertEqual(TOTAL_FRAMES, 60 * FPS)
        self.assertEqual(current_phase(1), "1997 · Inicio")
        self.assertEqual(current_phase(TOTAL_FRAMES), "Sistema binario Kelu-1")
        self.assertEqual(PHASES[0].start, 1)
        self.assertEqual(PHASES[-1].end, TOTAL_FRAMES)
        self.assertTrue(
            all(
                previous.end + 1 == current.start
                for previous, current in zip(PHASES, PHASES[1:])
            )
        )

    def test_state_vector_produces_a_physical_one_au_circular_orbit(self):
        orbit = orbit_from_state_vectors(
            "Tierra de prueba",
            (1.0, 0.0, 0.0),
            (0.0, math.tau, 0.0),
            math.tau**2,
        )
        self.assertAlmostEqual(orbit.semi_major_axis_au, 1.0, places=10)
        self.assertAlmostEqual(orbit.eccentricity, 0.0, places=10)
        self.assertAlmostEqual(orbit.period_years, 1.0, places=10)
        quarter_orbit = orbit.position_at_years(0.25)
        self.assertAlmostEqual(quarter_orbit[0], 0.0, places=8)
        self.assertAlmostEqual(quarter_orbit[1], 1.0, places=8)

    def test_binary_orbit_repeats_after_its_physical_period(self):
        orbit = KeplerOrbit(
            name="Kelu-1",
            semi_major_axis_au=6.4,
            eccentricity=0.2,
            period_years=40.0,
            initial_mean_anomaly_rad=0.3,
            perihelion_direction=(1.0, 0.0, 0.0),
            transverse_direction=(0.0, 1.0, 0.0),
        )
        at_epoch = orbit.position_at_years(0.0)
        after_one_period = orbit.position_at_years(40.0)
        for epoch_component, period_component in zip(at_epoch, after_one_period):
            self.assertAlmostEqual(epoch_component, period_component, places=10)

    def test_astropy_epoch_states_produce_real_orbital_scales_and_periods(self):
        orbits = {orbit.name: orbit for orbit in self.solar_orbits}
        self.assertAlmostEqual(orbits["Tierra"].semi_major_axis_au, 1.0, delta=0.01)
        self.assertAlmostEqual(orbits["Neptuno"].semi_major_axis_au, 30.06, delta=0.1)
        self.assertAlmostEqual(orbits["Mercurio"].period_years, 0.2408, delta=0.001)
        self.assertAlmostEqual(orbits["Tierra"].period_years, 1.0, delta=0.002)
        self.assertAlmostEqual(orbits["Neptuno"].period_years, 164.8, delta=0.2)

    def test_astropy_initial_state_is_reproduced_by_each_orbit(self):
        from astropy.coordinates import get_body_barycentric, solar_system_ephemeris
        from astropy.time import Time
        from config import OBSERVATION_TIME, PLANETS

        with solar_system_ephemeris.set("builtin"):
            sun = get_body_barycentric("sun", Time(OBSERVATION_TIME))
            for body_name, display_name, _ in PLANETS:
                planet = get_body_barycentric(body_name, Time(OBSERVATION_TIME))
                expected = (planet.xyz - sun.xyz).to_value(units.au)
                actual = self._orbit(display_name).position_at_years(0.0)
                for actual_component, expected_component in zip(actual, expected):
                    self.assertAlmostEqual(
                        actual_component, expected_component, delta=1e-8
                    )

    def test_true_sizes_use_astropy_unit_conversions(self):
        earth_equatorial, earth_polar = radii_au_from_kilometers(
            PLANET_RADII_KM["Tierra"]
        )
        neptune_equatorial, _ = radii_au_from_kilometers(
            PLANET_RADII_KM["Neptuno"]
        )
        sun_radius_au = R_sun.to_value(units.au)
        self.assertAlmostEqual(earth_equatorial, 4.2635e-5, delta=1e-8)
        self.assertLess(earth_polar, earth_equatorial)
        self.assertAlmostEqual(neptune_equatorial, 1.656e-4, delta=1e-7)
        self.assertAlmostEqual(sun_radius_au, 0.00465047, delta=1e-7)

    def test_neptune_completes_two_real_periods_before_camera_departure(self):
        neptune_period = self._orbit("Neptuno").period_years
        elapsed = simulation_years_at_frame(
            TIME_LAPSE_END_FRAME, neptune_period
        )
        self.assertAlmostEqual(
            elapsed,
            NEPTUNE_REVOLUTIONS_BEFORE_DEPARTURE * neptune_period,
            places=8,
        )
        self.assertGreater(
            simulation_years_at_frame(TOTAL_FRAMES, neptune_period), elapsed
        )
        self.assertGreater(time_scale_years_per_second(neptune_period), 9.0)
        self.assertIn("AÑOS/S", speed_label(neptune_period))

    def _orbit(self, name):
        return next(orbit for orbit in self.solar_orbits if orbit.name == name)


if __name__ == "__main__":
    unittest.main()
