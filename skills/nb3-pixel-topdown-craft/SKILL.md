---
name: nb3-pixel-topdown-craft
description: >-
  Turns an isometric (2:1) pixel-art place into the same place seen 3/4 top-down, the view of the classic
  farming and village games, with the same painted finish; or makes such a top-down place from nothing.
  One plan in metres is drawn from both cameras, so house, garden, path and people keep their place and
  size; Nano Banana 3 paints the isometric picture first, then the view from above, window by window; then
  night with warm lamps and glowing things. Use it whenever somebody wants a farm, village, yard, house
  front or room seen from above, wants to change the camera of a map from isometric to top-down, asks
  whether a scene "also works from above", or wants both views of one place.
  等距转俯视、斜视角转俯视、俯视角场景、3/4 俯视、top down 地图、种田游戏视角、主角的家、农场、换视角、同一个地方两个角度。
  Not for the isometric place alone (nb3-pixel-scene-craft), a single prop, or a character sheet.
license: Code and text MIT. The pictures in samples/trial are for looking only. See the LICENSE of the repository.
compatibility: Python 3 with numpy, scipy and Pillow; an image model that takes two pictures and words (Nano Banana 3). No 3D program.
---

# From isometric to top-down (`nb3-pixel-topdown-craft`, V1.0)

![one house in the snow, from the corner and from above](samples/trial/home_day.webp)

Left: a place painted isometric. Right: **the same place** seen from the front and above. Four pictures, US$0.10, each right at the first try.

`SKILL` in all commands is the folder this file lies in. **Never write into it.** `T` stands for `python3 SKILL/scripts/two_view.py`.

## The idea in four sentences

A finished picture cannot be turned: what the camera did not see is not in it. So the place is **described once in metres** and drawn as flat colours from both cameras; then nothing can change its place when the view changes. The image model never decides where something is or how large it is, it only makes the drawing. The isometric picture comes first, because there one sees soonest whether the place is good; the view from above gets its materials and its hand from it.

## Which road

| You have | Do |
| --- | --- |
| an idea | all steps below |
| a plan in this format, or a greybox with measures | put the measures into a plan, all steps from 2 on |
| **only a finished isometric picture** | measure it back into a plan: the ground point of each thing is `x - y = (u - u0) / 22.627`, `x + y = (v - v0) / 11.314`; height is rows / 27.7. Draw the iso plan and lay it over the picture until it fits, then go on at step 5. We have done this with plans only, not with a strange picture: say so |
| no wish for the isometric view | steps 1, 2, then 5 to 7. Works as well: our first picture from above was made that way |

## Before you start: is top-down right for this game?

Say this to the person who asks, in plain words:

- **It is another set of pictures.** Ground, houses and furniture of an isometric game cannot be used again. Only round things without a direction (tree, bush, letter box) can.
- **Do not mix both views in one game.** One town, one camera.
- **People** need to stand and walk towards us, away from us and sideways. Look whether the figures have that, and a way to *sit* facing us; slanting seats are of no use here.
- **What is better:** doors, beds and paths face the player; level ways; good for planting, opening, picking up. **What is lost:** the end walls, and some depth. Shadows, caps over front edges and overlap must bring it back.

## The seven steps

Each yes is asked before the dear thing. Give the number of pictures and the price, and wait.

**1. What is the place?** One star, what stands left and right, where one walks. The person chooses the subject, not you. **Plan it roomy:** the view from above needs more open ground than you think; about half of the picture free, and ways 1.5 m wide.

**2. The plan.** Copy `starter/snow_home.py` into the project and change it, thing by thing.

```bash
T draw plan.py --view iso --out iso.png
T draw plan.py --view top --out top.png
T beside --picture iso.png --figure person.png --at 172,262 --out look.png      # and the same for top.png
```

![the plan, twice](samples/trial/plan_two_views.webp)

Look at both **beside a person** and change until both are good. Show both. In `place(v)` every thing is put down with its foot, in any order; who stands in front comes out by itself. Things you will need:
- **Keep what matters inside both pictures.** The two cameras see different corners of the land: isometric loses the front left and the back right corner, the view from above shows a plain rectangle. Trees in the corners may belong to one view only.
- **What the house would hide from above** (a wood stack at the end wall) may stand elsewhere in that view: `if v.iso:`. Say so when you show it.
- **Tall things in front of a door** are fine isometric and hide it from above. Gate, lamp and scarecrow stand beside the line of the path.
- **Snow on snow, white on white:** the roof from above needs a line at its back edge, or it is lost. `gable_roof` draws it.

**3. First isometric window.** The pictures are 448 x 252 art pixels, 6 times enlarged; the star must fit into one window **completely**, with its highest tip. Leave out of this window whatever its lower edge would cut:

```bash
T draw plan.py --view iso --skip "scarecrow,fox,block,lamp,gate,garden,sledge,letter box" --out iso_first.png
T card --picture iso_first.png --at 0,0 --out A1.png
#   order: picture 1 = A1.png, picture 2 = the measure for the hand, words from references/prompts.md   -> A1_answer.webp (lossless)
T measure A1_answer.webp                                                          # ALWAYS, before anything else
T take --answer A1_answer.webp --across 448 --out a1.png
```

**4. The next window** holds the finished strip of the one above it and the flat plan below it:

```bash
T strip --done a1.png --flat iso.png --without iso_first.png --at 204 --out A2.png
#   order, measure, take -> a2.png
T join --upper a1.png --lower a2.png --at 204 --flat iso.png --without iso_first.png --out iso_day.png
```

![sent: the finished strip above, the plan below](samples/trial/next_window.webp)

48 rows or more of overlap. `strip` says `CUT` when something new (the tip of a hat) begins above the window: begin higher. Show the finished isometric picture before you go on.

**5. The same two windows from above**, with `--view top`. Other words (the block VIEW), another picture 2 (next section). First window without `scarecrow,stone,lamp,garden,sledge,letter box,gate,pond`.

**6. When `measure` does not say what you ordered.** One of our four answers was painted 440 squares wide instead of 448. Do not press it onto your grid: squares of two sizes and a soft strip are the result. Read it as it is and make the *plan* fit:

```bash
T take  --answer B1_answer.webp --across 440 --out b1.png
T draw plan.py --view top --scale 0.98214 --out top.png                           # and the same with --skip
T strip --done b1.png --flat top.png --without top_first.png --at 187 --out B2.png
```

**7. Night** costs no picture: `T night --picture day.png --lights lights.json --out night.png`. Warm lamps, glass and flames that stay bright, and things that shine in their own colour. `starter/snow_home_lights.json` holds the lights of both views. Look at it for light where none belongs: plaster beside a window, a ring on the ice.

![the same two pictures by night](samples/trial/home_night.webp)

Then put both views side by side and show them, **with what is wrong in them**.

## Picture 2, the measure for the hand

It holds 8 to 10 crops of your own finished pictures on flat magenta (`#FF00FF`), all with squares of the same size as picture 1, the sheet as large as the window. Never pictures of another game.

- **For the view from above: nothing long that stands slanted.** Whatever lies slanted in picture 2 comes back slanted, whatever the words say. We sent an isometric sledge and got it back exactly so (left); with level things only, and the words "seen exactly from its long side, level", it was right (right).

![a sledge copied from a slanted one, and a level one](samples/trial/slanted_and_level.webp)

- **Good for it:** round things from the isometric picture (tower, tree, letter box, standing stone, lamp post), animals, and any front seen straight on.
- **Cut them close.** A bit of the neighbour comes along: the ivy beside our tower was painted twice.
- **For a whole house** do not send its isometric picture. Tell its materials in words; the plan holds its shape.

## Sizes

- 32 art pixels are one metre across. Isometric: 27.7 per metre of height. From above: 24 per metre of depth, 26 per metre of height. A figure is 57 pixels tall in both.
- **The person is the ruler, not the metre.** Figures have big heads, so small things are drawn larger than true, all by the same amount: on a table 2 to 3 times (a mug 10 squares), on the ground at most 1.5 times (a basket reaches the knee), furniture and doors not at all.
- The model likes to make mugs and jars a third larger than the plan. Look at them beside the person.

## Look before you show it

1. `measure` on every answer, 448 or read on its own grid.
2. Is every front straight on? Ladders, sledges, logs, boats, benches one after the other.
3. Lay the two views side by side and count: is every thing there, once, in its place?
4. The seam at 4x. `join` should say less than 10.
5. A person at the door, on the path, beside the smallest and the largest thing.
6. Roof, snow and lawn: can one see where the roof ends and the ground begins?
7. The whole from far: which thing do you see first? It should be the star.
8. All of it again at night.

## What went wrong, and what it taught

| Seen | Cause | Now |
| --- | --- | --- |
| A slanted sledge in a picture from above | it stood slanted in picture 2 | only level or round things there |
| Ivy on the tower and on the wall | the crop of the tower had it at its edge | cut close |
| A log that shows both of its ends | our plan had drawn it so | faults of the plan come back painted: look at it at 4x |
| An answer on 440 squares instead of 448 | it happens, one of five | `measure`, then `--scale`, never press it |
| The tip of a hat would have been cut | the next window began too low | `strip` warns |
| A fence like a bamboo pole at the left edge | a fence seen along its own line shows posts only | let fences run sideways, or leave them out |
| A corner that feels crowded | things that stand in a diagonal isometric stand in a row from above | look at both plans at the same time |

## What is proven, and what is not

Two places: a food van in the snow (one picture from above, made from a new plan after the isometric picture) and the house above (both views from one plan, four pictures). Five pictures, all five used. **Not done yet:** walking in such a place, depth and seats for it, summer, rooms, windows side by side (only one under the other), a picture of somebody else turned into a plan. Say so before you promise it.

## Files

| | |
| --- | --- |
| `scripts/two_view.py` | `draw card measure take strip join beside night`; `View` is the kit for plans: `box cylinder disc front end gable_roof post line ball rect shape` |
| `starter/snow_home.py`, `snow_home_lights.json` | the house in the snow as a plan, and its lights |
| `references/prompts.md` | the words of an order, block by block, for both views |
| `tests/` | `python3 -m unittest discover -s SKILL/tests` |
| `samples/trial/` | the pictures of this page, for looking only |

**Another skill is the right one** for a large isometric place one can walk in (`nb3-pixel-scene-craft`), for how to plan one small rich scene (its page "One small scene, rich as a picture"), for single things (`nb3-pixel-prop-craft`), for figures that walk in 4 directions (`nb3-pixel-character-craft`, `topdown4`). If one is not installed, say so and go on with what is described here.
