import math
import unittest

from camara import current_phase, frame_at, orbital_phase, speed_label
from cielo import direction_from_altaz
from config import FPS, TOTAL_FRAMES


class SceneMathTests(unittest.TestCase):
    def test_altaz_maps_cardinal_directions_to_local_axes(self):
        east = direction_from_altaz(90, 0)
        zenith = direction_from_altaz(180, 90)
        self.assertAlmostEqual(east[0], 1.0)
        self.assertAlmostEqual(east[1], 0.0, places=7)
        self.assertAlmostEqual(zenith[2], 1.0)

    def test_storyboard_covers_one_minute(self):
        self.assertEqual(frame_at(60), TOTAL_FRAMES + 1)
        self.assertEqual(TOTAL_FRAMES, 60 * FPS)
        self.assertEqual(current_phase(1), "Búsqueda")
        self.assertEqual(current_phase(TOTAL_FRAMES), "Órbita acelerada")

    def test_final_orbit_accelerates_and_completes_three_revolutions(self):
        early = orbital_phase(1200)
        middle = orbital_phase(1320)
        final = orbital_phase(1440)
        self.assertGreater(middle - early, early)
        self.assertAlmostEqual(final, 6 * math.pi, places=6)

    def test_speed_meter_increases_during_final_reveal(self):
        self.assertEqual(speed_label(1080), "1×")
        self.assertEqual(speed_label(1081), "10×")
        self.assertEqual(speed_label(1200), "1.000×")
        self.assertEqual(speed_label(1440), "10.000×")


if __name__ == "__main__":
    unittest.main()
