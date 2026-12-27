# JPL's hardware files, for reference

Unmodified copies of JPL's stock control board (v2.0.3) and the rover CAD JPL publishes. Except for the full assembly, everything is from [nasa-jpl/open-source-rover](https://github.com/nasa-jpl/open-source-rover) at commit `725d5b7`. Copyright 2018 California Institute of Technology, Apache License 2.0 (see `LICENSE.txt`).

Don't edit these files. Changes go in [`../motor_board`](../motor_board).

## Control board

From `electrical/pcb/control_board`.

- **Read the schematic:** `control_board/documentation/schematics.pdf`
- **Open it in KiCad 10:** `control_board/Control_Boards.kicad_pro`
- **Order the brain board:** `control_board/gerbers/gerber_files/brain_board_v2.0.3.zip`
- **See it in 3D:** open the board in KiCad and press Alt+3. The part models are in `control_board/3d_models`. On Linux, the two DC-10 regulators won't show, because the board asks for `DC-10.STEP` and the file is `DC-10.step`.

Left out to keep this repo small: the layout images and JPL's documentation scripts.

## Rover CAD

| Folder | What it is |
|---|---|
| [`mechanical/body/laser_cut_parts`](mechanical/body/laser_cut_parts) | The seven body plates as DXF and SVG, in millimetres, plus engraving PDFs. Cut two side plates and two gap slats. |
| [`expansion/mast`](expansion/mast) | The optional camera mast: two 3D-printable STL files and the build guide |

## Full rover assembly

![JPL's full rover](full_rover/full-rover.jpg)

[`full_rover/full-rover.step.zip`](full_rover/full-rover.step.zip) is JPL's own assembly: 894 placed parts, including the wheels, motors, servos, frame and electronics. Unzip it (91 MB) and open the STEP file in Fusion, FreeCAD, SolidWorks or similar.

It was exported unchanged on 2026-12-27 from the `full-rover` tab of [JPL's Onshape document](https://cad.onshape.com/documents/e4f00b1a3d2edb1a84bbba1c/w/8ab8f394324bcc586236ef5d/e/9191e5ad2a70f387b419bc55). JPL may update that copy later.

Things to know:

- **No rear lid.** JPL's model leaves it out. Its outline is `top_rear.dxf` in the body plates folder.
- **The front wheels are turned slightly**, by about 2 and 7 degrees. That is how JPL saved it.
- **The corner wheels aren't mirrored left to right.** JPL's build guide calls this a defect in the model, so follow the guide when building.

Distances measured in the model, next to the values the rover software uses (`ROS/osr_bringup/config/osr_params.yaml`):

| Distance | Model | Software |
|---|---|---|
| `d1`: centre line to corner steering axis | 179 mm | 177 mm |
| `d2`: middle axle to back axle | 306 mm | 310 mm |
| `d3`: middle axle to front axle | 273 mm | 274 mm |
| `d4`: centre line to middle of a middle wheel | 261 mm | 253 mm |
| Wheel diameter | 144 mm | 150 mm |

JPL's repo history also has SolidWorks files, last present in release v3.1.0. JPL removed them in 2023 as outdated, so they aren't copied here.

The build guides with photos stay in [JPL's repo](https://github.com/nasa-jpl/open-source-rover/tree/master/mechanical).

Many parts in the full assembly, and several 3D models in `control_board/3d_models`, come from part makers and model libraries, whose own terms may apply.
