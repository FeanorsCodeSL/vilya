# Vilya

<img src="media/hero.png" alt="A single Vilya case next to a stack of three" width="100%">

**A case you can print for the NVIDIA DGX Spark. It pushes filtered air over the machine, and it stacks.**

[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

The DGX Spark slides into a printed shell with a large heatsink on top of it. Two quiet 80 mm fans at the front pull air through dust filters, send it at the Spark and between the heatsink fins, and let it out through the open rear. A dial sets how fast the fans turn. If you own more than one Spark, each case locks onto the one below.

Named after Vilya, the Ring of Air, which Elrond wore in Rivendell.

![Every part of the case coming together](media/exploded.gif)

## What you need

<img src="media/parts_list.png" alt="The parts of the case, numbered" width="100%">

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

Each stage has its own animation. The same animations are in [media](media) as MP4 videos, in higher resolution.

## Size

One case is 172 mm wide, 201 mm deep and 107 mm high. Each case you stack adds 104 mm, so three of them stand 315 mm high.

## License

Everything in this repository is free to use, change and sell under the [MIT license](LICENSE): the printable files, the manuals, the animations and the code that renders them.

We checked the fit against the [1:1 DGX Spark model by SchwickSchwimmer](https://makerworld.com/en/models/2107931-nvidia-dgx-spark). It has its own license and is not included here. The Spark in our images is a model we made ourselves.

Vilya is made by [Fëanor's Code](https://feanorscode.com/en). NVIDIA and Noctua are trademarks of their owners, who have no part in this project.
