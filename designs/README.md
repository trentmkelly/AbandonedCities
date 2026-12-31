# Designs

Specialty buildings and monuments, drawn block by block by small Python scripts. Each script in `landmarks/` or
`monuments/` writes one file into the mod's resources. In a city, the mod turns the building to face its street, swaps
in the local materials, and then ruins it.

The format borrows from [MineBench](https://github.com/Ammaar-Alam/minebench) (MIT), which asks language models to
build things in Minecraft by writing code. Ours differ in two ways: they are made of generic materials, and people have to be able to walk
through them.

## How to work

1. Think first. Picture the real thing from the street, from above and from inside. What makes someone recognise a fire
   station at a glance, even in different bricks? Plan the masses, the storeys, the rooms and the grounds, with numbers.
2. Write `designs/landmarks/<id>.py` and run it: `python3 designs/landmarks/<id>.py`. Saving checks the design. Errors
   stop it; read the warnings and the report on which rooms can be reached.
3. Look at it, every time:
   `python3 designs/look.py <id>` shows the outside from four sides,
   `--floors 0 5 10` looks down on the floors at those layers with everything above cut away,
   `--at x,y,z,yaw,pitch` stands anywhere, for checking a room or a detail at eye level.
   Then open the picture it names.
4. Be your own harshest critic, fix what is weak, and look again. Three to six rounds is normal. Finish with
   `--city sandstone`, `--city timber` and `--city concrete`, and one `--ending overgrown` or `--ending siege`.

A script starts like this:

```python
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, stairs, slab, log

d = Design("fire_station", "Fire station")   # knows its plot size from landmarks.json
```

Read the docstrings in `kit.py` before you start. Python itself is your best tool: write functions for a bay, a
window, a desk, a hospital bed with its curtain, and repeat them with variation.

## Space

- The plot is square, `d.size` blocks wide. **x** runs west to east and **z** north to south, both from 0 to
  `size - 1`. **y** is up.
- **The front is the south edge**, the highest z. The pavement and the street lie just beyond it. Visitors arrive at
  `d.entrance` (the middle of the front unless you set it), so keep a way open from there to the main door. The other
  three sides usually have streets too, so they deserve proper façades, not blank walls.
- **Layer 0 is the ground**: people stand on layer 1. Undrawn ground is grass. Paint the whole of layer 0 on purpose:
  floors inside, paving, road, grass and beds outside.
- Use the whole plot. The building and its grounds together are the design: forecourts, ambulance bays, bicycle racks,
  hedges, bins, benches, flagpoles, car parks, yards.
- Dig with `d.dig(...)`, at most to layer -4, for pools, pits and docks. No cellars: the subway runs below.
- Highest layer: 110. Most civic buildings are two to five storeys.

## Materials

Draw with **roles**. Every city replaces them with its own blocks, so the same library is brick in one place and
sandstone or timber in another.

| Role | What it becomes |
| --- | --- |
| `wall` | the main wall block: bricks, sandstone, planks, concrete... |
| `accent` | a second full block that goes with it, for bands, piers and panels |
| `trim`, `trim_stairs`, `trim_slab`, `trim_wall` | carved stone for cornices, sills, columns, steps, balustrades |
| `foundation` | heavy stone for plinths and retaining walls |
| `roof`, `roof_stairs`, `roof_slab` | tiles, slate or copper for pitched roofs |
| `flat_roof` | the top of flat roofs |
| `floor` | floorboards |
| `wood`, and `wood_stairs`, `wood_slab`, `wood_fence`, `wood_fence_gate`, `wood_door`, `wood_trapdoor`, `wood_button`, `wood_pressure_plate`, `wood_sign`, `wood_wall_sign`, `wood_leaves`, `wood_log[axis=y]`, `wood_beam[axis=y]` | the local wood; a beam is a stripped log |
| `paving`, `paving_2`, `paving_slab` | pavements and forecourts |
| `cobbles`, `cobbles_slab` | yards and old lanes |
| `road` | asphalt |
| `grass` | grass, or sand where the city lies in a desert |

- **Outside, at least 70% of the surface should be roles.** That is what makes it belong to its city. Only `trim`,
  `roof`, `wood` and `paving`/`cobbles` (slabs) have shapes; there are no `wall_stairs`.
  In timber cities `trim_wall` is a fence.
- Any other Minecraft 26.4.1 block may be used by name, without `minecraft:`: glass, furniture, coloured concrete for a
  red garage door, and so on. Use these for what looks the same in every city, and for the few touches that say what
  the building is.
- Helpers write block states: `stairs("trim", "north", top=True)`, `slab("wood")`, `log("wood_beam", "x")`. Stairs
  *face* the side they climb towards. Fences, walls, panes and stair corners join up by themselves.
- Not available: entities such as item frames, paintings, armour stands and minecarts; written signs; blocks that hang on
  redstone. Lights are out all over the city: use `redstone_lamp`, which starts dark. Something that glows needs a reason.
- Iron doors cannot be opened by hand. Use wooden ones, leave doorways empty, or set them open.
- Gravel, sand and concrete powder fall if nothing is under them.

## What makes a good one

You are judged by players who walk up to it, circle it, climb it and look down from its roof.

- **Recognisable.** They should know what it is from its shape and parts, before they see any symbol. The reverse also
  matters: a school with a cross on it is not a hospital.
- **Depth.** The commonest failure is a box with windows painted on. Push and pull every façade: set windows back a
  block behind their frame, stand piers and columns forward, project cornices, sills, bays, porches and balconies.
  Walls longer than about 12 blocks need a change of plane, height or rhythm.
- **Silhouette.** Break the roofline with gables, towers, chimneys, dormers, parapets, tanks, vents and skylights. Nothing
  should read as "a box on a box".
- **Proportion.** One block is one metre. A person is two high. Doors are two high, three for grand ones; public
  halls five to ten.
- **Detail where eyes go**: entrances, corners, rooflines, and the ends of long views inside. Let plain stretches
  be plain. The same detail everywhere is noise.
- **Rooms with a purpose.** Each is recognisable from its furniture and is laid out as it would really be used: the reception
  before the wards, the kitchen beside the canteen, toilets somewhere. No empty halls, no rows of identical cells
  without a reason, no furniture strewn at random. Vary repeated rooms.
- **Discoveries.** Two or three things that make someone call a friend over: a pole down to the engine bay, a
  vault, a hidden stair, a model of the city, a rooftop garden. And traces of the last days, told by objects only.
- **Character without a date or a country.** It has to look at home in stone, timber and concrete, so take your style from
  shapes instead of colours.

- **Bright, varied interiors.** Outer walls show the city's `wall` block on the inside too, and `floor` and `wood` make
  everything brown. Line the rooms that deserve it with plaster, tiles or panelling, and give floors, carpets and
  furniture colours that tell rooms apart. Inside, fixed blocks are welcome.
- **No real emblems.** No brands, flags or religious bodies' logos, and no red cross on white, which is protected by law: use
  a white cross on green for anything medical.

## Rules for walking

- Storeys are 5 layers: floor on 0, 5, 10... with four clear layers between them, or 6 to 8 where it is grand. Ceilings
  lower than three clear layers feel wrong.
- Every room must be reached on foot from the entrance: doorways at least 1 wide and 2 high, main ones wider, corridors 2 or 3 wide.
- Stairs beat ladders. `d.flight` cuts its own stairwell. Give stairwells railings, and leave the landing clear. Big
  buildings need two staircases. Draw floors first, then stairs, then furniture.
- At least one way up to any flat roof that is worth standing on.
- The check should reach 90% or more of the covered places to stand. Sealed roof spaces do not matter; sealed rooms do.
- Put a few chests where someone would really keep things: `d.loot(x, y, z, table, facing)`. As a rule 1 for each 150
  to 250 square metres of floor, the best ones hardest to reach. Tables: `home`, `shop`, `office`, `warehouse`,
  `medical`, `armory`, `tools`, `books`, `kitchen`, `treasure`.

## The end of the world

Draw the building as it stood on its last ordinary week. The mod does the rest: it breaks windows, wears down stone, drops parts of floors
and roofs, grows moss and vines, burns, floods, buries, and sometimes takes off a whole corner. Do not draw decay
yourself, but do not rely on a single fragile block for the whole effect either: most glass will be gone.

## Monuments

`Design("obelisk", "Obelisk", type="park", size=11, monument=True)`. Between 7 and 15 wide, odd sizes, meant to be seen
from all sides, with the front to the south. `type` is where it belongs: `park` for the middle of parks, `plaza` for the
grandest ones, 13 or 15 wide, on the main square. The whole of layer 0 is yours; what lies around is paving. People
should be able to walk up to it.

## Small towns

`Design("diner", "Diner", world="town")`, in `designs/town/landmarks/` (add two `..` to the path of `kit`). Towns lie
between the cities, off the highway: one main street, a few houses, then fields. Everything above holds, and:

- **Small and personal.** A town has only one or two of these, so each has to carry the place. Think of what people pull over for,
  photograph, and remember: the one odd thing, the hand-made sign, the owner's back room, the dog's bowl.
- **Low.** One or two storeys, with one thing that stands out against the sky and can be seen from the highway: a tank, a mast,
  a silo, a sign. Nothing above layer 45, and most of it below 15.
- **Loose ground.** Towns have space. Gravel yards, a dirt track, long grass, a vegetable patch, a rusting truck, a washing line. Use `dirt_path`,
  `coarse_dirt`, `gravel` and `grass`; keep `paving` for the front. The neighbours are houses and fields, so the edge of the plot should
  fade out instead of ending in a wall.
- **Plain materials.** Wood, corrugated iron (`iron_bars`, `cut_copper`, `light_gray_concrete`), tarpaulins, painted boards.
  `trim` in small amounts: nobody out here had carved cornices. At least 60% of the outside should be roles.
- **Hints of a story.** Somebody stayed longer than the rest, or passed through later. One corner may show it.
- Keep files small: a plot of 24 to 56 with a clear idea beats one with everything in it. Two or three rounds are enough.

## Outposts

`Design("weaver", "Weaver's loft", type="villager_hut", size=9, world="outpost")`, in `designs/outpost/landmarks/` (add two `..` to the path of
`kit`). Here people still live. They stay out of the cities, but build with what they carry home from them. Everything above holds, except for this:

- **Show, never explain.** Nothing says what happened, when, or who is to blame. No writing, no story that needs one. Only how these people get by.
  Nothing military-modern, nothing from science fiction: it must sit well beside any other mod.
- **Lived in.** Nothing here gets ruined afterwards. Lights are on: `lantern`, `campfire`, candles with `lit=true`. Beds are made, the pot is on, washing
  is out. Patched, improvised and cared for: no two walls match, but the flowers are watered.
- **Salvage.** At least half of the outside is roles, which here are the materials of the closest city. The rest is what was found: car doors and panels
  (coloured concrete, `iron_trapdoor`, `iron_bars`), tarpaulins and sails (wool, carpet), road signs (`blue_concrete`), pipes and gutters
  (`lightning_rod`, copper), corrugated sheets, windows from ten different houses.
- **Who lives there**: `d.life(x, y, z, "villager", "farmer")`, at most two villagers to a hut, each with a bed (`d.bed`) and the block of their
  job. Animals are welcome, at most two. The game moves them about, so nothing they could fall off without a railing.

Three types:

- **`villager_hut`**, size 7, 9 or 11: hangs on the side of a highway bridge, over water, 5 to 13 blocks up. **The front (south) edge joins a boardwalk that
  runs along the road**, level with layer 0, so the way in is on layer 1 at `d.entrance`. There is no ground: draw every floor, and give each edge a wall
  or railing. Below, down to layer -5, belong its brackets, struts, stilts, nets, ropes, buckets on chains, hanging plants. Everything must be held up by
  something believable that leads back to the south edge or down on stilts. Its neighbours stand beside it at any distance and angle, so all four sides are seen, mostly from
  the road and from boats. Highest layer 16; most are one or two rooms and a roof that is used for something.
- **`pillager_hut`**: the same, held by pillagers. From afar it should pass for the friendly kind. Up close it is not: dark oak, crossbow
  slits, spikes of fence, targets, stolen things in heaps, grey and black cloth. `d.life(..., "pillager")`, at most two.
- **`roadblock`**, size 17: stands in the middle of a highway, which is 13 wide and may run at any angle, so draw it in a circle: nothing beyond 8 blocks from the
  middle. Traffic comes from the south and the north. Leave layer 0 undrawn, which is the road, apart from oil stains and the like. A player must be able to squeeze through on foot
  from south to north. Highest layer 9.

## The Nether

`Design("tribunal", "Hall of Judgement", world="nether")`, in `designs/nether/landmarks/` or `designs/nether/monuments/`
(add two `..` to the path of `kit`). Everything above still holds, except for this:

- **A city of demons.** Sinister, monstrous, grand, and lived in: it had an administration, queues, a rush hour and bad
  coffee. The best designs are frightening from afar and darkly funny up close. Show menace with shapes: spikes, horns, ribs, claws,
  teeth, eyes, chains, buttresses, narrow windows, things too large. No gore, no real religion's symbols, nobody's torture in detail.
- **Roles** become nether brick, blackstone, basalt, bone, obsidian or warped wood. `grass` is netherrack, nylium or soul
  soil, `road` is dark paving, `wood` is crimson or warped. Look at `--city nether_brick`, `bone`, `warped` and `obsidian`.
- **Highest layer: 62.** The cavern has a roof. Aim for 25 to 45 for big buildings and let few parts reach 55.
- **Light.** There is no sun. Lights that burn on their own fit here: `soul_lantern`, `lantern`, `shroomlight`, `glowstone`,
  `magma_block`, `crying_obsidian`, `soul_campfire`, soul fire (`soul_fire` on `soul_soil`), fire (`fire` on `netherrack` or
  `magma_block`), candles with `lit=true`. Use them to stage the building: a glowing eye, a lit altar, a furnace mouth. Keep some
  `redstone_lamp` for ordinary rooms, which are dark now.
- **Lava** is the water of this place: moats, fountains, canals, falls, forges. Contain it on every side and below with
  blocks that do not burn, since it flows, and keep it at least 4 blocks from anything that does: overworld wood, wool, carpets,
  books, hay, leaves. Crimson and warped wood never burn. The same goes for fire. No water at all. Do not let lava lie where people must walk.
- Materials that fit: `nether_brick_fence`, `chiseled_nether_bricks`, `gilded_blackstone`, `gold_block`, `bone_block`, `basalt[axis=y]`,
  `polished_basalt`, `crying_obsidian`, `shroomlight`, `nether_wart_block`, `soul_sand`, `iron_chain[axis=y]`, `iron_bars`, `copper_bars`,
  `skeleton_skull[rotation=0]`, `wither_skeleton_skull`, `respawn_anchor[charges=4]`, `lodestone`, `red_stained_glass`, `nether_portal` never.
- No beds: they explode here. Demons sleep on stone, in cages, in coffins, in nests of chain.
- Monuments may also be of type `ceiling`: they hang from the roof of the cavern. Draw them the right way up, with the lowest
  tip on layer 0. The top layer touches the rock, so that is where the chains or the masonry must end.

## The sunken city

`Design("hall_of_records", "Hall of records", type="inner", size=27, world="deep")`, in `designs/deep/landmarks/` or `designs/deep/monuments/` (add two
`..` to the path of `kit`). Once in a great while, far from any land, a city lies on the bed of the deep sea. It is older than all the others, and was far
ahead of them. The model is what believers in Atlantis have described for a century and a half, taken at its word: Plato's rings and metals, Scott-Elliot's
airships, Edgar Cayce's crystals. **Nothing in the game ever says that name.** Show, never explain: no writing, no story that needs one.

**What they built like**

- **Smooth, seamless, impossible.** White curves without joints, ovals, needles, fins, ribs, shells, rings within rings, domes that open like an eye, spiral
  ramps wound around towers, spans no stone could carry. At first sight it should be clear that nobody else in this world could have made it. Not a
  Greek temple with lamps: if there are columns, they are square, huge and too far apart, or they are crystal.
- **Curves in blocks** need care: `d.cylinder`, `d.dome`, your own ellipses, and stairs and slabs to smooth the steps. A circle of radius 9 looks better than one of 4.
- **Three stones**: white, black and red, one for each building. That is what the roles do here (`--city white`, `black`, `red`): draw `wall`, `accent`,
  `trim` (which has stairs, slabs and walls), `roof` (sheets of red-gleaming copper), `floor`, `paving`. At least 40% of the outside should be roles.
- **Metals.** Their red-gold metal is `waxed_copper_block`, `waxed_cut_copper`, `waxed_chiseled_copper`, `waxed_copper_grate`, `copper_bars` (`waxed_copper_bars`). Pinnacles and
  seams of `gold_block`: at most 12 in a landmark, none in a home, because players take them. No blocks of iron, diamond, emerald or netherite.
- **Crystal is everything**: power, light, tools, memory, medicine. `amethyst_block`, `amethyst_cluster[facing=up]`, `blue_ice`, `packed_ice`, glass in white, light blue, cyan, purple and
  magenta, `tinted_glass`, often with `sea_lantern` inside. Big ones are cut with facets, taper to a point, lean, and stand in sockets of metal.
- **It still runs.** Nobody is left, but the lights are on: `sea_lantern`, `pearlescent_froglight`, `end_rod`, `waxed_copper_bulb[lit=true]`, in seams, strips, rings and
  under steps. Not everywhere: dark rooms with one glow at the end are better than bright ones. No `redstone_lamp`, no fire, no torches.
- **Signs of them**: circles within circles, spirals, a trident, winged horses, dolphins, bulls, open hands that hold a crystal ball.

**Water**

- **Whatever you do not draw is water**, inside and outside. There is no need to draw it, except to dig: `d.dig(...)` puts water into the ground, to layer -12.
- They lived on dry land. Give rooms doorways, stairs, floors and furniture for people who walked. Whoever comes now swims, so make ways in 2 wide and 2
  or 3 high, leave them open, and open big spaces to several storeys: swimming up through a tall hall is the best thing about this place. A hole in a dome is a door too.
- **Trapped air.** `d.dry(x1, y1, z1, x2, y2, z2)` fills a box with air. It has to be sealed on every side and above with full blocks or glass (stairs, slabs, panes and
  fences leak), and entered from water below (a hole in its floor with water in it, and a step to climb out: water at the level of the floor, or one below)
  or through a door that opens by hand (`warped`, `waxed_copper`; iron does not). About one landmark in two has such a room and one home in three, never next to the front door. It
  is where a diver catches their breath, so it should be worth finding: a bed, a garden under lamps, a table still laid.
- Under water nothing burns, and torches, carpets, buttons, flowers and pots are washed away. Dry rooms can have all of these. The check finds leaks and says where.
- Sea life moves in by itself later (coral, kelp, sand). Do not draw decay.

**Danger and reward**

- It is meant to be hard. `d.life(x, y, z, "guardian")` in the middle of a big flooded room, with water on every side: at most two in a landmark, near the best things. Homes have none.
- `d.loot(x, y, z, table, facing)` with the tables `home`, `workshop`, `temple`, `records`, `armory` and `vault`. Homes have one or two chests. Landmarks have three to six, one of them a `vault`
  that takes some finding: behind a second room, at the top of the shaft, in the hand of the statue. Never in a place nobody can reach.

- A `conduit` works, and lets everyone around it breathe: 16 blocks of its frame reach 32 blocks far, all 42 reach 96, which is half the city. The healing
  temple has the only one, with one ring of 16.
- `magma_block` under open water pulls swimmers down, `soul_sand` lifts them up, and both let them breathe.

**Types**

- `heart`, size 65: the middle of the city, one single design. Entered from all four sides.
- `inner`, size up to 27: temples, archives, places of learning on the inner ring. `outer`, size up to 35: hangars, docks, works, gardens on the outer one.
- `home`, size 13 or 15: houses and towers, dozens in a city. Highest layer between 8 and 40, and very different ones, because their heights make the skyline.
- Monuments of type `crossing`, size 9 or 11: where avenues meet. The way must stay open: 3 blocks at each edge below layer 5.
- Highest layer 44, for `heart` 42: the surface of the sea is not far above. Buildings are turned any way, so all four sides count, and most visitors come from above: **the roof
  is the first façade they see.**

**Helpers**: `designs/deep/crystal.py` cuts faceted crystals at any angle, `designs/deep/landmarks/homely.py` has what homes share, and
`designs/monuments/sculpt.py` works here too.

## The hidden city

`Design("vril_works", "Engine hall", type="great", size=25, world="hidden")`, in `designs/hidden/landmarks/` or `designs/hidden/monuments/` (add two `..` to
the path of `kit`). Far below one ordinary city in a few lies a cavern with a sun of its own, and a city on five terraces around it. The model is what believers in a
hollow Earth have described since 1864, taken at its word: Agartha and Shambhala, Telos under Mount Shasta, the Vril-ya, Olaf Jansen's smoky sun, and the real
Derinkuyu. **Nothing in the game ever says any of those names.** Show, never explain: no writing, no story that needs one.

**Who they were**

- They came from the sunken city, or their grandparents did. They remember how to do everything, and are **afraid of what it led to**. So what was white, cold, seamless and
  showing off up there is **warm, small, hand-made and hidden** down here. If a design would also fit the sunken city, it is wrong.
- They were hiding. Thick doors that roll in from the side (a disc of stone in a slot, always on the *inside*), second ways out behind a cupboard, peepholes, a false wall. Not everywhere: one such thing
  in every second building.
- They were happy here. Music, gardens on every roof, birds, baths, big kitchens, soft beds, children's things. This is not a bunker.
- Machines did the work, and looked like little people: `d.life(x, y, z, "copper_golem")`, at most three in a building, at work or standing in niches along a wall, waiting. In a city that was left long
  ago they turn into statues by themselves. Keep the block free.

**What they built like**

- **Carved and grown.** Heavy tapering columns with capitals like ferns and aloe leaves, thick battered walls, rounded corners, round windows, round doors, horseshoe and parabola arches, shallow domes of
  gleaming copper, roof terraces with pergolas, outside stairs, hanging gardens over every edge. Low and broad, with one thing that reaches up. Think of a hill town, not of a palace.
- **Three stones**, one for each building, which the roles give you: look at `--city tuff`, `clay` and `rose`. At least 55% of the outside should be roles. `roof` is copper or resin, `wood` is pale oak, mangrove or
  cherry, `grass` is moss.
- **Warm light**: `waxed_copper_bulb[lit=true]` is their ordinary lamp, and **goes out by itself** where the sun failed, so light rooms with it. `ochre_froglight`, `shroomlight`, `candle[candles=3,lit=true]`, `lantern`,
  `campfire`, and a lit `furnace`, `smoker` or `blast_furnace` where somebody was in the middle of something. No `sea_lantern`, no `end_rod`: those are the cold lights of the other city, and stand for it wherever they appear.
- **Warm colours**: orange, yellow and brown glass, `honeycomb_block`, `resin_bricks`, woven mats (carpets in brown, orange, yellow, terracotta), `decorated_pot`, `bamboo_mosaic`, `beehive`. Dark blue belongs to one thing only, see below.
- **Green**: `moss_block`, `moss_carpet`, `azalea`, `flowering_azalea`, `azalea_leaves[persistent=true]`, `cave_vines[berries=true]` and `cave_vines_plant` hanging, `glow_lichen`, `spore_blossom` under ceilings, `torchflower`,
  `short_grass`, `fern`, `hanging_roots`, mushrooms. Flowers and crops wither by themselves where it is dark.
- No blocks of diamond, emerald, iron or netherite. Gold: at most 6 blocks, only in landmarks.

- Vines and lanterns need something to hang from. When a design is saved, whatever hangs from nothing is taken away, and leaves that hold a vine become moss.

**They left minutes ago**

Draw the last minute. The table is laid and half eaten (`cake[bites=3]`), a chair is pushed back, the kettle is on (`campfire` or `smoker[lit=true]` under a `cauldron`), the bath is full, a door stands open, a game is unfinished, a toy lies
on the stairs. Never bones, never blood, no sign of a fight. The mod lets time pass by itself for cities that were left long ago: food goes, candles and fires go out, plants wither, servants stop.

**What a careful visitor may recognise**. Use one of these in about one design in three, without any emphasis, as if it had always been there:

- Rings within rings around a needle: the sign of the old city. In public, somebody has chiselled it off, and only a rough outline is left (`tuff`, `cobbled_deepslate` in a ring). At home, behind a curtain or under a carpet, it is polished.
- An open pair of hands with a ball of light stands in the old city. Here, hands are closed.
- A dark blue robe (`blue_wool`, `blue_carpet`, `blue_banner[rotation=0]`). Ten hung in the old city, and one is missing there. It is here, once.
- One small thing of quartz, prismarine or sea lantern, kept like an heirloom: a tile in a frame, a splinter in a niche.
- Amethyst is what they were afraid of. It is never decoration: it is locked up, wrapped in wool, or stands alone behind thick glass.

**The sun.** It is fed by six crystals in the ring on the temple, one for each district; in every city some have failed, and each dark district hides the crystal that would
mend it. The seventh socket has a lid for a reason: what a visitor sees there for 45 seconds is what drowned the old city. It ends well here, because they built a sun that gives back what
it cannot hold. The code is in the package `sun`. No book in the game says any of this, and none should.

**Types**. Whatever it is, layer 0 is the ground, the front (south) looks at the sun and the street, and everything can be reached on foot.

| Type | Size | Highest layer | Where |
| --- | --- | --- | --- |
| `heart` | 31 | 28 | on the island in the lake, right below the sun |
| `gate` | 25 | 28 | at the end of the railway, half inside the rock |
| `great` | 21, 23 or 25 | 30 | on the highest terrace. The back half is inside the rock, so only the front and the front halves of the sides are seen |
| `hanging` | 15 | 22, lowest -14 | hangs from the roof over the city. A footbridge arrives at `d.entrance` on layer 0. Draw every floor. **Whatever is on the highest layer goes on up into the rock**, so end in one thick mast or a ring of chains there. The lowest tip should be beautiful: it is what people see from below |
| `work` | 17 or 19 | 16 | workshops in the middle of the slope, seen from above, so the roof matters |
| `garden` | 11 to 15 | 20 | in the wild garden at the bottom, among giant mushrooms and ferns; seen from all sides |
| `home` | 13 or 15 | 13 | everywhere. The neighbours above look down on the roof, so use it: a garden, a table, washing, a bath |

**Loot**: `d.loot(x, y, z, table, facing)` with the tables `home`, `workshop`, `pantry`, `temple`, `records` and `vault`. Homes have one to three chests. Everything else has three to six, one of them a `vault` that is well
hidden, behind the second way out for example, but can always be reached without breaking a block.
