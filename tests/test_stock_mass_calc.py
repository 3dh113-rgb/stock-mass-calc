#!/usr/bin/env python3
"""Tests for stock_mass_calc."""

from __future__ import annotations

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stock_mass_calc import (
    TYPICAL_DENSITIES_G_PER_CM3,
    main,
    mass_kg,
    to_mm,
    volume_plate_mm3,
    volume_round_bar_mm3,
    volume_square_bar_mm3,
    volume_tube_mm3,
)


class TestVolume(unittest.TestCase):
    def test_round_bar(self):
        # diameter 20 mm, length 100 mm -> pi*10^2*100
        v = volume_round_bar_mm3(20.0, 100.0)
        self.assertAlmostEqual(v, math.pi * 100.0 * 100.0)

    def test_square_bar(self):
        self.assertAlmostEqual(volume_square_bar_mm3(10.0, 50.0), 5000.0)

    def test_tube(self):
        # OD 20, ID 10, L 100
        outer = volume_round_bar_mm3(20.0, 100.0)
        inner = volume_round_bar_mm3(10.0, 100.0)
        self.assertAlmostEqual(volume_tube_mm3(20.0, 10.0, 100.0), outer - inner)

    def test_plate(self):
        self.assertAlmostEqual(volume_plate_mm3(100.0, 50.0, 10.0), 50000.0)

    def test_bad_tube(self):
        with self.assertRaises(ValueError):
            volume_tube_mm3(10.0, 10.0, 100.0)


class TestMass(unittest.TestCase):
    def test_waterish(self):
        # 1000 cm3 of density 1.0 -> 1 kg; 1e6 mm3 = 1000 cm3
        self.assertAlmostEqual(mass_kg(1_000_000.0, 1.0), 1.0)

    def test_steel_round_example(self):
        # Example only: 20 mm dia x 100 mm steel at typical 7.85 g/cm3
        v = volume_round_bar_mm3(20.0, 100.0)
        m = mass_kg(v, TYPICAL_DENSITIES_G_PER_CM3["steel"])
        expected = (v * 1e-3 * 7.85) / 1000.0
        self.assertAlmostEqual(m, expected)


class TestUnits(unittest.TestCase):
    def test_inch(self):
        self.assertAlmostEqual(to_mm(1.0, "inch"), 25.4)


class TestCLI(unittest.TestCase):
    def test_list(self):
        self.assertEqual(main(["--list-densities"]), 0)

    def test_round_bar(self):
        self.assertEqual(
            main(
                [
                    "--material",
                    "aluminum",
                    "round-bar",
                    "--diameter",
                    "20",
                    "--length",
                    "100",
                ]
            ),
            0,
        )

    def test_custom_density_plate(self):
        self.assertEqual(
            main(
                [
                    "--density-g-cm3",
                    "2.7",
                    "plate",
                    "--length",
                    "100",
                    "--width",
                    "50",
                    "--thickness",
                    "10",
                ]
            ),
            0,
        )


if __name__ == "__main__":
    unittest.main()
