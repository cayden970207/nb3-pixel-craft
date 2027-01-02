# One small scene, rich as a picture

A corner of 12 x 11 metres that one likes to look at for a minute: a food van in the snow, a front garden, a workshop. 384 x 368 up to 448 x 456 art pixels, **2 to 4 pictures, US$0.05 to 0.10**, done in one go. Title picture, postcard, card of a place, a trial of a style; or the plan of one corner of a large place.

![left: the plan as it was sent; right: the picture](../samples/trial/van_plan_and_picture.webp)

![the same picture by night, made without another order](../samples/trial/van_night.webp)

Proven on two scenes, a food van (3 pictures) and a house with its yard (2), all right at the first try. Nobody walks in them yet. For a place to walk in take Road 3 and use this page for its corners.

## Why such a scene looks better than a large place

We asked ourselves that, because the owner of the game liked the van more than a cafe that had been given even more pictures for its area. "Small" helps, but it is not the reason:

1. **One star and a second warm point.** The van first, then the fire. In the cafe everything was equally interesting.
2. **About thirty different things, hardly one twice.** Beside a picture that looked richer than ours we counted: sharpness and contrast were the same, the number of *different* things in the same area was 20 against 5.
3. **Every thing has just been used.** A bitten biscuit, a scarf forgotten on the fence, a snowman whose head still lies beside him.
4. **Much quiet ground.** Snow, lawn, paving: about half. The eye rests there and goes to the full corners.
5. **Painted in one window, by one hand**, with its shadows. Things that are put in later one by one never grow together so well.
6. **Cold against warm** at night.

In a large place: make each corner such a scene, with its own star, instead of sprinkling things evenly.

## The steps

1. **The subject is chosen by the person, not by you.** Offer three or four in words. We once began with a subject of our own and threw the picture away.
2. **The plan in flat colours**, in code, every thing a block with its own place, size and outline. All of it, also the small things. Put a figure of the game beside it and look at the sizes (below). Show it, with the number of pictures and the price.
3. **First window** with the star complete in it. What its edge would cut is left out.
4. **Next window:** the finished strip (48 rows or more) above, the flat plan below. `nb3-pixel-topdown-craft` has the tools for it (`strip`, `measure`, `join`); they work for isometric pictures as well.
5. **Small things**, if they came out poor: one more window in which only they are flat again and everything else is finished.
6. **Night** without a picture: `scene_tools.py light`, or `two_view.py night` of the neighbour skill when something glows in its own colour.

## Words that make the difference

For every thing in the list: what it is made of, three or four parts, and **who left it or what happened to it**. "A mug" gives a mug. "A cream enamel mug with a dark rim and one chipped place, whipped cream with cocoa powder, a small wafer in it" gives a portrait. Then these two blocks:

> LIVED IN, this is the heart of the picture: somebody was here a moment ago. Every thing is a little different from the next one, turned, leaning, worn at its edges, used. Small things overlap each other. But every small thing is one clear shape that is recognised at once, its smallest part 2 to 3 squares; fewer clear parts, no crumbs. The big faces stay quiet, so that the eye rests there and goes to the full corners.
> DEPTH: under and behind every thing lies a clear shadow with a clean edge, falling to the lower right; inside open things it is really deep.

For trees and bushes: "the flat shapes are NOT a drawing, only place and height: paint real leaves there".

**Snow:**
> SNOW is the quiet heart of it: thick, soft and clean, warm white in the light, light blue and lavender blue in the shade, with calm large forms, a fine bright upper edge and a clear blue edge where it ends; here and there a few short level strokes, nothing crumbled. On every thing that stood outside lies a cap of snow with a soft rounded rim.

## How large is a small thing?

![above: each fine alone, and wrong beside a person; below: measured against the person](../samples/game/sizes_beside_a_person.webp)

Two rules that pull in opposite directions, and we fell into both holes:

- **Too small is mud.** A mug of 7 squares cannot be fine. For a picture in which **nobody** stands, things on tables may be twice as large again: mug 14, jar 16, plate 20 and more.
- **Too large is wrong as soon as somebody stands beside it.** With those sizes a jug came up to 75 cm and a tool box to 1 m. Each one was lovely by itself; the owner saw it at once.

For a place **with people**:

| | times true size | art pixels |
| --- | --- | --- |
| on a table: mug, glass, jug, vase, pot, food | 2 to 3, **all the same** | mug 10 wide, tall glass 16 to 18 high, vase with flowers 20, tea pot 20 wide |
| on the ground: basket, tool box, crate | at most 1.5 | 20 to 25 high: to the knee, not to the hip |
| furniture, doors, coats, bags on a chair | 1 | never make a table top larger to get more on it |

- **The ruler is the person**, not the metre: figures have large heads and are a little taller than the grid says.
- **One scale for all.** What looked oddest was not that things were large, but that a record was twice and the glass beside it five times as large as in truth.
- **Two things on a small table**, not four. Then each has room.
- **Tall things stand in the middle or at the left** of a table, never where the face of somebody sitting there will be.
- Say it in the order: *"Their size is final. Each thing fills exactly its flat patch, and not one square more, even if more detail would fit in. Such a small thing gets its beauty from few, well chosen squares: a clean outline, a shape known at one look, two tones of light, one of shade, one spark."* Without this the painter makes them a third larger.

## Before you show it

Star first? Anything twice? Each thing used? Half of the ground quiet? A person beside the smallest and the largest thing? Seam at 4x? Night: light where none belongs?
