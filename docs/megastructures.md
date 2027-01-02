# Megastructures

Design notes for the great sites of the Overworld. Eleven kinds generate now: a power station, a mine, an observatory, a laboratory, a launch site, an
amusement park, greenhouses, a drill, a mountain resort, wrecks on a shore and a platform at sea. What is still missing is the dam, which needs a real valley.
The rest of this page is how it was imagined before any of it was built.

Imagine following a line of broken pylons out of a city. The road beside them starts to climb. At the top of the pass the river disappears behind a dam, and a church steeple pokes out of the reservoir. From the crest you can trace the power lines all the way back to the skyline.

The city should give you a reason to go looking. The journey should give you enough clues to guess what you'll find. And when you get there, there should be something worth doing on foot.

## Six places to go

### A hydroelectric dam

Look for a narrow gorge with high shoulders on both banks. Put the highway over the crest, with a switchback for workers down to the turbine hall. Give the player two ways in. The dry route starts at the control room and crosses a broken gantry. The wet route follows an intake past the trash racks into a service gallery. Both meet at the generators. A lit emergency circuit could reveal a maintenance stair back to the top.

For a first pass, use an existing body of water upstream. Never flood a valley across chunk boundaries. A failed dam could have a dry spillway, a cracked face, and a line of debris caught in bridges downstream. Reserve the submerged village for a basin that already has enough depth.

### An open-pit mine

Place the mine beyond a mining town or a rail yard. A spiral haul road lets you see your destination from the rim and then spend the descent discovering how big the pit really is. A collapsed section gives you a choice between the long way around and a shortcut through the crusher. At the bottom, a flooded shaft leads into natural caves.

The most interesting find could be a neatly cut stone arch exposed halfway down a quarry wall. One bench of the mine stops just short of it. The next swings wide around it. Leave the reason to the player.

### An offshore platform

Start at a port with a supply pier, a warehouse full of spare pipe and a view of a flare tower on the horizon. The platform has a storm-damaged boat landing, crew quarters, a drill floor, a crane and a maintenance ladder reaching below the waterline. Make vertical movement the challenge. Divers can enter through the lower structure and surface inside a hollow support.

Occasionally pair it with a smaller platform joined by a sagging footbridge. A supply boat and a missing section of railing can tell the last part of the story.

### A radio telescope array

Put the dishes in a quiet basin away from the city. A single service road forks into tracks, each ending at a different dish. Most of the dishes point in the same direction. One has been turned by hand. Climbing its feed tower gives you a sightline to something small and easy to miss on the opposite ridge.

For a rarer variant, several dishes point sharply downward toward a place where the planner already knows there is a hidden city. No journal, quest marker or guaranteed entrance.

### A nuclear power station

Choose flat land by a broad river, with enough room for cooling towers to stand apart from the reactor buildings. Let the towers be visible long before the perimeter fence. A visitor gallery looks into an inaccessible turbine hall. Following the cooling-water pipes around the fence reveals the intake and another way inside.

Vary the state of the site independently from its host city. An orderly shutdown beside a deserted city can be stranger than another explosion. In one variant the lights still work in a single room, and every chair has been carried into it.

### Greenhouses on an industrial scale

Give agricultural towns long glass roofs, a rail siding, a sorting plant and a network of irrigation channels. From above, the rows form an orderly grid. At ground level the player has to navigate collapsed glass, flooded aisles and orchards growing through the roofs. Follow a working irrigation line to find the one bay somebody still tends.

## Making them belong

- Pick a host settlement and an actual need. A mining town can support a quarry, a port can supply a rig, and several cities can share one power station. Let many cities have no large site at all.
- Use the same material choices, signs, company colors and road furniture at both ends of the journey. A crate at a dock and a stack of crates on a distant landing can do the work of a paragraph.
- Leave room for coincidences. A city's ending can affect its supply routes, but a site might have closed years earlier or kept operating after the evacuation.
- Put practical loot where someone would have used it. Diving supplies belong at the intake locker, tools at the machine shop and food in the crew quarters. Reward exploration with shortcuts, views and discoveries too.
- Keep the supernatural connection rare. The same pattern on a temple floor and an excavated arch is enough. Never label it or make recognizing it a condition of finishing the route.

## First prototype

Start with the open-pit mine. It exercises large earthworks, road access, industrial buildings and underground connections without needing to simulate a reservoir. Try one dry quarry, one flooded quarry and one site where the planner deliberately gives up because the access road would be impossible.

Within the shared planner, choose candidates from the world seed, nearby settlements and deterministic terrain samples. Resolve competing claims in a fixed order. Reserve the site's footprint and its access corridor before placing ordinary lots. Keep the route to the highway out of the planning calculation that chooses the highway itself.

Build each chunk from the same plan, including cuts, retaining walls, interior stairs and drainage. Make the planner reject a bad slope before any blocks are written. Test that different chunk orders give the same result, that a player can walk from the road to the working floor, and that a ruined site still has a way back out. Keep all of this in the shared planner and builder so every loader gets it together.
