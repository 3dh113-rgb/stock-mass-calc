# stock-mass-calc

Estimate volume and mass of round/square bar, tube, and rectangular plate stock.

估算圆棒、方棒、圆管与矩形板料的体积与质量。

## Important / 重要说明

Built-in material densities are **typical handbook values for estimation only**. They are **not** certified material certificates and will not match every alloy or temper.

内置材料密度为**手册常见估算值**，**不是**材质证明书数据，不能代表所有牌号或状态。

## Features / 功能

- Shapes: `round-bar`, `square-bar`, `tube` (OD/ID), `plate`
- Input units: mm (default) or inch
- Materials: steel, stainless, aluminum, copper, brass (typical densities) or `--density-g-cm3`

形状：圆棒、方棒、圆管、板料  
输入单位：毫米（默认）或英寸  
材料：钢/不锈钢/铝/铜/黄铜（典型密度）或自定义 g/cm³

## Typical densities (g/cm³) / 典型密度

| Key | Typical g/cm³ | Note |
|-----|---------------|------|
| steel | 7.85 | estimate |
| stainless | 8.00 | estimate |
| aluminum | 2.70 | estimate |
| copper | 8.96 | estimate |
| brass | 8.50 | estimate |

```
volume_round = π · (D/2)² · L
volume_square = side² · L
volume_tube = π/4 · (OD² − ID²) · L
volume_plate = L · W · T
mass_kg = volume_mm³ · 1e-3 · density_g_per_cm³ / 1000
```

## Requirements / 依赖

Python 3.9+ (stdlib only).

仅需 Python 3.9+（标准库）。

## Usage / 用法

```bash
python3 stock_mass_calc.py --list-densities

python3 stock_mass_calc.py --material steel round-bar --diameter 20 --length 100
python3 stock_mass_calc.py --material aluminum tube --od 30 --id 20 --length 500
python3 stock_mass_calc.py --density-g-cm3 2.7 plate --length 200 --width 100 --thickness 12
python3 stock_mass_calc.py --unit inch --material brass square-bar --side 1 --length 12
```

## Tests / 测试

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT © 2026 Steven Yu
