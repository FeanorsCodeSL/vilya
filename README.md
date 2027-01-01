# Vilya

<a href="https://feanorscode.com/en"><img src="docs/images/card.png" alt="Vilya. A cool, stackable case for the DGX Spark." width="100%"></a>

**Print a case that keeps your DGX Spark in filtered, moving air, and stack as many as you own.**

[![Print in PETG](https://img.shields.io/badge/print-PETG-f2c04b)](docs/printing.md)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

The DGX Spark slides into a printed shell with a large heatsink on top of it. Two quiet 80 mm fans at the front pull air through dust filters, send it at the Spark and between the heatsink fins, and let it out through the open rear. A dial sets how fast the fans turn. If you own more than one Spark, each case locks onto the one below.

![Every part of the case coming together](docs/images/exploded.gif)

## What you need

<img src="docs/images/parts_list.png" alt="The parts of the case, numbered" width="100%">

For one case:

| | Part | Quantity | Where |
|---|---|---|---|
| 1 | Chassis | 1 | Print [tengwar-dgx-chassis.stl](models/tengwar-dgx-chassis.stl) |
| 2 | Front panel | 1 | Print [tengwar-dgx-front-panel.stl](models/tengwar-dgx-front-panel.stl) |
| 3 | Noctua NF-A8 5V PWM fan, 80 mm | 2 | [Noctua](https://www.noctua.at/en/products/nf-a8-5v-pwm) |
| 4 | Dust filter, 80 × 80 mm | 2 | [Amazon, pack of 5](https://www.amazon.es/dp/B0FDX2FVTT) |
| 5 | Rubber fan mount | 8 | In the fan boxes, 4 in each |
| 6 | M3 threaded insert for a 4.6 mm hole, up to 6 mm long | 4 | Any hardware shop |
| 7 | M3 × 6 mm screw | 4 | Any hardware shop |
| 8 | Thermal pad, 150 × 120 mm, 1 to 2 mm thick | 1 | Any electronics shop |
| 9 | Aluminium heatsink, 150 × 120 × 20 mm | 1 | [Amazon](https://www.amazon.es/dp/B09NHQPLYC) |
| 10 | NVIDIA DGX Spark | 1 | You have this one |
| | Noctua NA-FC1 fan controller | 1 | [Noctua](https://www.noctua.at/en/products/na-fc1) |
| | Adapter with a USB-C plug and a USB-A socket | 1 | Any electronics shop |

The controller and the adapter are not in the picture: they stay outside, behind the case. You also need a soldering iron for the threaded inserts and a screwdriver that fits your screws.

For a stack, multiply everything by the number of cases. One pack of filters is enough for two cases.

> [!WARNING]
> Buy the **5V** version of the fan. The same fan also exists for 12 V, and a 12 V supply damages the 5 V one.

## Build it

1. **[Print the two parts](docs/printing.md)** in PETG. There is a [ready-made Bambu Studio project](models/tengwar-dgx-case.3mf) with our settings.
2. **[Assembly manual](docs/assembly.md)**: fit the threaded inserts, the filters and the fans.
3. **[Installation manual](docs/installation.md)**: put the Spark in, wire the fans and stack the cases.

Each stage has its own animation.

## Size

One case is 172 mm wide, 201 mm deep and 107 mm high. Each case you stack adds 104 mm, so three of them stand 315 mm high.

## Documentation and support

- [Printing guide](docs/printing.md) · [Assembly manual](docs/assembly.md) · [Installation manual](docs/installation.md)
- [Report a problem or suggest an improvement](https://github.com/FeanorsCodeSL/vilya/issues/new)
- To see what your Sparks are doing once they are in their cases, try [Cendelë](https://github.com/FeanorsCodeSL/Cendele), our DGX Spark dashboard

## License

Everything in this repository is free to use, change and sell under the [MIT license](LICENSE): the printable files, the manuals, the animations and the code that renders them.

Vilya is made by [Fëanor's Code](https://feanorscode.com/en). NVIDIA and Noctua are trademarks of their owners, who have no part in this project.
