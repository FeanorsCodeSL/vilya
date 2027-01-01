# Installation manual

This puts the Spark in the finished case, connects the fans and stacks several cases. Build the case first with the [assembly manual](assembly.md). The part numbers match the [parts list](../README.md#what-you-need).

**Before you start:** shut the Spark down, unplug all its cables and let it cool.

## 1. Put the heatsink on the Spark

![The thermal pad and the heatsink going on top of the Spark](../media/heatsink.gif)

1. Wipe the top of the Spark (10) clean and dry.
2. Remove the film from one side of the thermal pad (8). Lay it on the Spark, centred from left to right. It runs the full depth, and 15 mm of metal stays visible on each side.
3. Remove the film from the other side and put the heatsink (9) on top. **Its 150 mm side runs from front to back**, the same way as the tall fins, so air can pass between them.
4. Press down evenly for a few seconds.

Use a pad between 1 and 2 mm thick. The case leaves 3.5 mm for the pad and some air above the fins.

## 2. Slide the Spark in

![The Spark sliding into the back of the chassis](../media/spark.gif)

Slide the Spark in **from the back of the case**. The end with the two handles goes in first, and the end with the ports stays at the back. It rests on the two rails on the floor and should move without force.

Stop when the ports are just inside the rear edge. Nothing holds it there, and if you push further it reaches the space the fans need.

## 3. Close the front

![The front panel closing and four screws going in](../media/close.gif)

1. If the fan cables are too short to reach past the back of the case, add the 30 cm extension from each fan box now.
2. Hold the front panel in front of the case, with the cables at the top. Feed one fan cable along each side of the heatsink, until both come out at the back.
3. Push the panel against the case while you pull the slack of the cables out at the back. Make sure no cable touches a fan blade.
4. Put a screw (7) in each of the four holes that have an insert. Tighten by hand and stop when the panel is snug.

## 4. Connect the fans

![Fan cables, controller and USB cable connected in order](../media/wiring.gif)

The fans take their power from one of the Spark's USB-C ports. The cables come in the boxes of the fans and the controller. Connect them in this order:

| From | To | With |
|---|---|---|
| Both fans | The end of the controller with the small button | The three-way splitter cable from the controller box. One of its three plugs stays free. |
| The end of the controller with the lights | The adapter | The USB power cable from one of the fan boxes |
| The adapter | A USB-C port of the Spark | The adapter's own plug |

Seen from behind, the power button is at the far left of the Spark, followed by four USB-C ports. Use any of them **except the first one, next to the button**. That one is for the Spark's own power supply.

> [!WARNING]
> Do not use the adapter in the controller box that plugs into a PC power supply. These fans need 5 V from USB. The controller does not lower the voltage, so 12 V goes straight to the fans and damages them.

Then connect the Spark's own cables and turn it on.

### Set the speed

Start with the dial at its highest and turn it down until the noise suits you. The orange light gets brighter as the speed goes up.

At the lowest setting the fans stop completely. To prevent that, press the small button: the green light comes on, and the fans always keep turning.

## 5. Check the airflow

![Air entering through the front fans and leaving at the back](../media/airflow.gif)

Hold a strip of paper in front of the panel with the fans at full speed. The fans should pull it **towards** the case. If they push it away, the fans are the wrong way round. Shut the Spark down, unplug the fans, take out the four screws and pull the fans off their rubber mounts. Then put them back as shown in [step 2 of the assembly manual](assembly.md#2-mount-the-filters-and-the-fans).

NVIDIA asks for the front and rear vents of the Spark to stay clear, and for a room between 5 and 30 °C ([DGX Spark hardware guide](https://docs.nvidia.com/dgx/dgx-spark/hardware.html)). Leave free space in front of the case and behind it, and do not put it in a closed cabinet.

## 6. Stack the cases

![Three cases stacking on top of each other](../media/stacking.gif)

Shut a Spark down and let it cool before you lift or move its case.

Each case has four feet below and four sockets on top. Put the first case on a flat, solid surface. Lower the next one straight down until all four feet drop into the sockets. There is nothing to screw or glue.

We run a stack of three. Connect the cables of each case before you put the next one on top, while you can still reach them.

Each case needs its own controller: with the splitter in its box, one NA-FC1 drives up to three fans, and every case has two.

## Cleaning the filters

Vacuum the honeycomb from the outside whenever you see dust on it. For a deeper clean, turn the Spark off, take out the four screws, pull the fans off their rubber mounts and rinse the filters with water. Let them dry fully before you put them back.
