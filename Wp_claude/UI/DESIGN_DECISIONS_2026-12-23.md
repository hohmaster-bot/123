# Design decisions 2026-12-23 (package 83)

Where the program differs from DESIGN_SYSTEM.md or adds to it. These win.

## Radial menu: the outer circle (10.5)
- A thin circle as soon as a sector has ways; cells only behind the lit sector, between its lines; a longer row stands
  centred on the sector and goes over the lines. Band 90 px at 100 %, least cell 96 px with a name, 56 px with a picture.
- A grey cell: dashed line and the word «нельзя» (colour is not the only sign); the plate says why.
- The plate beside the wheel is narrower next to the outer circle (not under 210 px); when the screen has no room beside,
  it lies on the side away from what is lit.
- A long word of a sector is written smaller (not under 12 px) instead of being cut.
- At the largest interface scale on a 1024x768 screen the whole wheel is made smaller to fit; the plate then covers part
  of the far side of the wheel.

## Start of combat
- A strip inside the block «Напоминания», not a window; a pressed button carries a tick mark.

## Attack list
- Special attacks folded under their weapon («Особые: N»); «Обычные приёмы» folded after the player's own.
