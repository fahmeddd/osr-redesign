# JPL's hardware files, for reference

Unmodified copies of JPL's stock control board (v2.0.3) and the rover CAD files JPL publishes, from [nasa-jpl/open-source-rover](https://github.com/nasa-jpl/open-source-rover) at commit `725d5b7`. Copyright 2018 California Institute of Technology, Apache License 2.0 (see `LICENSE.txt`).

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

**The full rover assembly isn't in this folder.** JPL keeps it only [on Onshape](https://cad.onshape.com/documents/e4f00b1a3d2edb1a84bbba1c/w/8ab8f394324bcc586236ef5d/e/9191e5ad2a70f387b419bc55), and their GitHub repo has no copy. To get an offline copy, sign in to a free Onshape account, right-click the `full-rover` tab at the bottom, choose Export and pick STEP.

JPL's repo history also has SolidWorks files, last present in release v3.1.0. JPL removed them in 2023 as outdated, so they aren't copied here.

The build guides with photos stay in [JPL's repo](https://github.com/nasa-jpl/open-source-rover/tree/master/mechanical).

Several of the 3D models in `control_board/3d_models` come from part makers and model libraries, whose own terms may apply.
