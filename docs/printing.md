# Printing guide

**With Bambu Studio:** open [tengwar-dgx-case.3mf](../models/tengwar-dgx-case.3mf). Both parts are already in position, with the settings below. It is set up for a Bambu Lab H2C; for another printer, choose yours in Bambu Studio and check that both parts still fit on the plate.

**With any other slicer:** use the two STL files and follow the rest of this guide.

Print one of each:

| File | Size when printing | How to lay it down |
|---|---|---|
| [tengwar-dgx-chassis.stl](../models/tengwar-dgx-chassis.stl) | 172 × 107 mm, 197 mm high | Standing up, with the front opening on the bed |
| [tengwar-dgx-front-panel.stl](../models/tengwar-dgx-front-panel.stl) | 171 × 99 mm, 4 mm high | Flat, with the inside face on the bed and the raised rings around the screw holes facing up |

Both STL files open in a different position, so rotate them before slicing. The front opening of the chassis is the larger one, with three screw holes above it and three below.

GitHub shows each STL file in 3D when you open it.

## Settings

These are the settings we printed with, on a Bambu Lab H2C:

| Setting | Value |
|---|---|
| Material | PETG |
| Nozzle | 0.4 mm |
| Layer height | 0.2 mm |
| Walls | 2 |
| Top and bottom layers | 6 and 4 |
| Infill | 15 %, grid |
| Supports | Tree, from the build plate only |
| Brim | Automatic |
| Nozzle temperature | 250 °C |
| Bed | 70 °C, textured PEI plate |

Bambu Studio estimates 335 g of PETG, supports included, and about 15 and a half hours for both parts on that printer.

Both parts fit together on our 330 × 320 mm plate. On a smaller one, print them one at a time. The printer needs at least 197 mm of height for the chassis.

## After printing

- Remove the supports from inside the front opening. The fans sit there and need the space.
- Check that the six screw holes on the front edge are open and clean.
- Slide a finger along the two rails on the floor. The Spark rests on them, so cut off any strings or blobs.

Next: [Assembly manual](assembly.md)
