#!/usr/bin/env python3
"""Volume and mass estimates for bar, tube, and rectangular plate stock."""

from __future__ import annotations

import argparse
import math
import sys
from typing import Dict

# Typical handbook bulk densities (g/cm^3 = g/mL). NOT certified material certs.
# Sources: common engineering handbook round numbers for estimation only.
TYPICAL_DENSITIES_G_PER_CM3: Dict[str, float] = {
    "steel": 7.85,
    "stainless": 8.00,
    "aluminum": 2.70,
    "copper": 8.96,
    "brass": 8.50,
}

MM3_TO_CM3 = 1e-3
INCH_TO_MM = 25.4


def to_mm(value: float, unit: str) -> float:
    if unit == "mm":
        return value
    if unit == "inch":
        return value * INCH_TO_MM
    raise ValueError(f"unsupported unit: {unit}")


def volume_round_bar_mm3(diameter_mm: float, length_mm: float) -> float:
    if diameter_mm <= 0 or length_mm <= 0:
        raise ValueError("diameter and length must be positive")
    r = diameter_mm / 2.0
    return math.pi * r * r * length_mm


def volume_square_bar_mm3(side_mm: float, length_mm: float) -> float:
    if side_mm <= 0 or length_mm <= 0:
        raise ValueError("side and length must be positive")
    return side_mm * side_mm * length_mm


def volume_tube_mm3(od_mm: float, id_mm: float, length_mm: float) -> float:
    if od_mm <= 0 or length_mm <= 0:
        raise ValueError("OD and length must be positive")
    if id_mm < 0:
        raise ValueError("ID must be non-negative")
    if id_mm >= od_mm:
        raise ValueError("ID must be less than OD")
    return volume_round_bar_mm3(od_mm, length_mm) - volume_round_bar_mm3(id_mm, length_mm)


def volume_plate_mm3(length_mm: float, width_mm: float, thickness_mm: float) -> float:
    if length_mm <= 0 or width_mm <= 0 or thickness_mm <= 0:
        raise ValueError("length, width, and thickness must be positive")
    return length_mm * width_mm * thickness_mm


def mass_kg(volume_mm3: float, density_g_per_cm3: float) -> float:
    if density_g_per_cm3 <= 0:
        raise ValueError("density must be positive")
    volume_cm3 = volume_mm3 * MM3_TO_CM3
    mass_g = volume_cm3 * density_g_per_cm3
    return mass_g / 1000.0


def resolve_density(name: str | None, custom: float | None) -> tuple[float, str]:
    if custom is not None and name is not None:
        raise ValueError("provide either --material or --density-g-cm3, not both")
    if custom is not None:
        if custom <= 0:
            raise ValueError("density must be positive")
        return custom, "custom"
    if name is None:
        raise ValueError("provide --material or --density-g-cm3")
    key = name.lower().strip()
    if key not in TYPICAL_DENSITIES_G_PER_CM3:
        known = ", ".join(sorted(TYPICAL_DENSITIES_G_PER_CM3))
        raise ValueError(f"unknown material {name!r}; known: {known}, or use --density-g-cm3")
    return TYPICAL_DENSITIES_G_PER_CM3[key], key


def _fmt(x: float) -> str:
    return f"{x:.6g}"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="stock-mass-calc",
        description=(
            "Estimate volume and mass of bar/tube/plate stock. "
            "Densities are typical handbook values, not certified specs."
        ),
    )
    p.add_argument(
        "--unit",
        choices=("mm", "inch"),
        default="mm",
        help="Input dimension unit (default: mm)",
    )
    mat = p.add_mutually_exclusive_group()
    mat.add_argument(
        "--material",
        choices=sorted(TYPICAL_DENSITIES_G_PER_CM3.keys()),
        help="Material key using typical handbook density",
    )
    mat.add_argument(
        "--density-g-cm3",
        type=float,
        dest="density",
        help="Custom density in g/cm^3",
    )
    p.add_argument(
        "--list-densities",
        action="store_true",
        help="Print typical handbook densities and exit",
    )

    sub = p.add_subparsers(dest="shape")

    round_bar = sub.add_parser("round-bar", help="Solid round bar")
    round_bar.add_argument("--diameter", type=float, required=True)
    round_bar.add_argument("--length", type=float, required=True)

    square = sub.add_parser("square-bar", help="Solid square bar")
    square.add_argument("--side", type=float, required=True)
    square.add_argument("--length", type=float, required=True)

    tube = sub.add_parser("tube", help="Round tube / pipe (hollow)")
    tube.add_argument("--od", type=float, required=True, help="Outside diameter")
    tube.add_argument("--id", type=float, required=True, dest="id_", help="Inside diameter")
    tube.add_argument("--length", type=float, required=True)

    plate = sub.add_parser("plate", help="Rectangular plate / block")
    plate.add_argument("--length", type=float, required=True)
    plate.add_argument("--width", type=float, required=True)
    plate.add_argument("--thickness", type=float, required=True)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list_densities:
        print("# Typical handbook densities (g/cm^3) — estimates only, not certified")
        for name, d in sorted(TYPICAL_DENSITIES_G_PER_CM3.items()):
            print(f"{name}\t{_fmt(d)}")
        return 0

    if args.shape is None:
        parser.error("provide a shape subcommand, or --list-densities")

    try:
        density, dens_label = resolve_density(args.material, args.density)
        unit = args.unit

        if args.shape == "round-bar":
            vol = volume_round_bar_mm3(
                to_mm(args.diameter, unit), to_mm(args.length, unit)
            )
        elif args.shape == "square-bar":
            vol = volume_square_bar_mm3(
                to_mm(args.side, unit), to_mm(args.length, unit)
            )
        elif args.shape == "tube":
            vol = volume_tube_mm3(
                to_mm(args.od, unit), to_mm(args.id_, unit), to_mm(args.length, unit)
            )
        elif args.shape == "plate":
            vol = volume_plate_mm3(
                to_mm(args.length, unit),
                to_mm(args.width, unit),
                to_mm(args.thickness, unit),
            )
        else:
            parser.error(f"unknown shape {args.shape}")
            return 2

        m = mass_kg(vol, density)
        print(f"volume_mm3 = {_fmt(vol)}")
        print(f"volume_cm3 = {_fmt(vol * MM3_TO_CM3)}")
        print(f"density_g_per_cm3 = {_fmt(density)} ({dens_label}; typical/estimate)")
        print(f"mass_kg = {_fmt(m)} (estimate)")
        print(f"mass_g = {_fmt(m * 1000.0)} (estimate)")
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
