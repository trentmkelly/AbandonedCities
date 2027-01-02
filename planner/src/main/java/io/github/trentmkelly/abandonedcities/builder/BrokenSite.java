package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.builder.BrokenLayout.Prop;
import io.github.trentmkelly.abandonedcities.builder.BrokenLayout.Square;
import io.github.trentmkelly.abandonedcities.builder.IslandMap.Isle;
import io.github.trentmkelly.abandonedcities.builder.Lanes.Use;
import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.planner.Islands;
import io.github.trentmkelly.abandonedcities.planner.Memo;
import io.github.trentmkelly.abandonedcities.planner.Noise;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/**
 * A city on the islands of the End, with bridges in between. It is drawn whole, one chunk at a time, and then taken apart by {@link Shatter}.
 * Each of its three parts can be whole or broken, so the same chunk can be asked for before and after somebody mended one of them.
 */
public final class BrokenSite {

    public static final int PARTS = BrokenLayout.PARTS;
    /** Every part of it whole. */
    public static final int WHOLE = (1 << PARTS) - 1;
    /** Everything is below this height. */
    public static final int TOP = Sketch.HEIGHT;

    /** A block that is different once a part of the city was mended. Names are those of {@link Design}, still with marks for chests and the like. */
    public record Change(int x, int y, int z, String before, String after) {

        /** What the world should hold before. */
        public String old() {
            return plain(before);
        }

        /** What the world should hold from now on. */
        public String now() {
            return plain(after);
        }

        /** The table that fills the chest which appears here, or null. */
        public String loot() {
            return after.startsWith(Building.LOOT) ? Skin.nameOf(after).substring(Building.LOOT.length()) : null;
        }

        private static String plain(String block) {
            return block.startsWith(Building.LOOT) ? "chest" + block.substring(Skin.nameOf(block).length()) : block.startsWith(Design.LIFE) ? Decay.AIR : block;
        }
    }

    /** A block that moves back to where it belongs. Those that fell into the void come up from there. */
    public record Flight(int fromX, int fromY, int fromZ, int x, int y, int z, String block) {
    }

    private record Where(int x, int z, int mended) {
    }

    /** Nothing that depends on a part is further from it than this, bridges aside. */
    private static final int NEAR = 40;
    /** Layers of masonry below whatever reaches over the edge, right beside the rock. */
    private static final double CORBEL = 9;
    /** The steps around the shaft of a hanging house, in the order in which they rise. Drawn by {@code designs/kit.py} further down. */
    private static final int[][] WINDING = {{0, 2}, {-1, 2}, {-2, 2}, {-2, 1}, {-2, 0}, {-2, -1}, {-2, -2}, {-1, -2}, {0, -2}, {1, -2}, {2, -2}, {2, -1}, {2, 0}, {2, 1}, {2, 2}, {1, 2}};

    final BrokenLayout layout;
    private final IslandMap land;
    private final Shatter shatter;
    private final Noise patches;
    private final long luck;
    /** Half of a house from the bottom of the sea, or null. */
    private final SeaBed bed;
    private final Memo<Where, Sketch> wholes = new Memo<>(220);
    private final Memo<Where, Sketch> results = new Memo<>(60);
    /** What streets are made of, for each island and age. */
    private final Map<Integer, Skin> skins = new HashMap<>();

    BrokenSite(BrokenCity city, Islands islands, BrokenLayout.Stock stock, SunkenSite.Stock sea) {
        this.land = new IslandMap(city, islands);
        this.layout = new BrokenLayout(city, land, stock);
        this.shatter = new Shatter(layout);
        this.luck = city.luck();
        this.patches = new Noise(luck ^ 0x77b1L);
        this.bed = layout.landing == null ? null : new SeaBed(layout.landing.x(), layout.landing.y(), layout.landing.z(), sea);
        for (int age = 1; age <= 3; age++) {
            for (Isle isle : layout.map.isles) {
                skins.put(isle.number() * 4 + age, layout.streetSkin(age, isle.number()));
            }
        }
    }

    // ---- For whoever mends it

    /** Which of the three parts this place belongs to. */
    public int partAt(int x, int z) {
        return layout.partAt(x + 0.5, z + 0.5);
    }

    /** The number of the socket at this place, or -1. */
    public int socketAt(int x, int y, int z) {
        return layout.heart == null || !layout.heart.contains(x, z) ? -1 : layout.heart.socketAt(x, y, z);
    }

    /** The middle of the city, from which it is mended: x, y and z. */
    public int[] middle() {
        return new int[]{layout.x, layout.heart == null ? 64 : layout.heart.ground + 1, layout.z};
    }

    /** One bit for each part that has a say in what this chunk looks like. A chunk is not always in the part it belongs to: pieces flew far, and bridges are long. */
    public int partsNear(int chunkX, int chunkZ) {
        int minX = chunkX << 4;
        int minZ = chunkZ << 4;
        if (Math.max(Math.abs(minX + 8 - layout.city.x()), Math.abs(minZ + 8 - layout.city.z())) > BrokenCity.REACH + 8) {
            return 0;
        }
        int parts = 0;
        for (int dx = -NEAR; dx <= NEAR + 16; dx += 8) {
            for (int dz = -NEAR; dz <= NEAR + 16; dz += 8) {
                parts |= 1 << partAt(minX + dx, minZ + dz);
            }
        }
        for (Span span : layout.spans) {
            if (span.touches(minX, minZ)) {
                parts |= 1 << span.part;
            }
        }
        return parts;
    }

    /**
     * Some of the blocks that find their way home to this chunk while it is mended, for whoever wants to show that.
     *
     * @param before  the parts that were whole until now
     * @param after   the parts that are whole from now on
     * @param most    no more than this many
     */
    public List<Flight> flights(int chunkX, int chunkZ, int before, int after, int most) {
        return shatter.flights(chunkX, chunkZ, before, after, whole(chunkX, chunkZ, after), most);
    }

    /** Calls back for every block of a chunk that is different once these parts are whole. */
    public void compare(int chunkX, int chunkZ, int before, int after, Consumer<Change> found) {
        Sketch old = result(chunkX, chunkZ, before);
        Sketch now = result(chunkX, chunkZ, after);
        for (int y = 1; y < TOP; y++) {
            for (int i = 0; i < 256; i++) {
                int x = old.minX + i % 16;
                int z = old.minZ + i / 16;
                String a = old.at(x, y, z);
                String b = now.at(x, y, z);
                if (!a.equals(b)) {
                    found.accept(new Change(x, y, z, a, b));
                }
            }
        }
    }

    /**
     * Where the block at this place came from, if it belongs to a piece that is about to go home: x, y and z. Null otherwise.
     *
     * @param before  the parts that were whole until now
     * @param after   the parts that are whole from now on
     */
    public int[] homeOf(int x, int y, int z, int before, int after) {
        return shatter.homeOf(x, y, z, before, after);
    }

    // ---- Building

    void build(Canvas canvas, int mended) {
        Sketch sketch = result(canvas.minX() >> 4, canvas.minZ() >> 4, mended);
        for (int y = 1; y < TOP; y++) {
            for (int i = 0; i < 256; i++) {
                int x = sketch.minX + i % 16;
                int z = sketch.minZ + i / 16;
                String block = sketch.drawn(x, y, z);
                // Even if it should be there by itself: right at the surface, the land is not always as foreseen
                if (block != null) {
                    put(canvas, x, y, z, block, mended);
                }
            }
        }
    }

    private static void put(Canvas canvas, int x, int y, int z, String block, int mended) {
        if (block.startsWith(Building.LOOT)) {
            String name = Skin.nameOf(block);
            canvas.container(x, y, z, "chest" + block.substring(name.length()), name.substring(Building.LOOT.length()));
        } else if (block.startsWith(Design.LIFE)) {
            String[] parts = Skin.nameOf(block).split(":");
            canvas.set(x, y, z, Decay.AIR);
            canvas.life(x, y, z, parts[1], parts[2]);
        } else if (block.startsWith(Design.SOCKET)) {
            boolean filled = (mended >> Integer.parseInt(block.substring(Design.SOCKET.length())) & 1) != 0;
            canvas.set(x, y, z, "abandonedcities:crystal_socket[filled=" + filled + "]");
        } else {
            canvas.place(x, y, z, block);
        }
    }

    Sketch result(int chunkX, int chunkZ, int mended) {
        return results.get(new Where(chunkX, chunkZ, mended), () -> shatter.broken(chunkX, chunkZ, mended, (x, z) -> whole(x, z, mended)));
    }

    /** A chunk before anything came apart. Only lamps and the wear on the walls show which parts are mended. */
    Sketch whole(int chunkX, int chunkZ, int mended) {
        return wholes.get(new Where(chunkX, chunkZ, mended), () -> draw(new Sketch(land, chunkX, chunkZ), mended));
    }

    private boolean isMended(int mended, int part) {
        return (mended >> part & 1) != 0;
    }

    private Sketch draw(Sketch sketch, int mended) {
        for (int x = sketch.minX; x < sketch.minX + 16; x++) {
            for (int z = sketch.minZ; z < sketch.minZ + 16; z++) {
                Use use = layout.lanes.at(x, z);
                if (layout.lanes.isWalkable(x, z) || use == Use.KERB) {
                    street(sketch, x, z, use, isMended(mended, partAt(x, z)));
                }
            }
        }
        if (bed != null) {
            bed.draw(sketch);
        }
        for (BrokenLot lot : layout.lots) {
            if (lot.minX <= sketch.minX + 15 && lot.minZ <= sketch.minZ + 15 && lot.minX + lot.design.size > sketch.minX && lot.minZ + lot.design.size > sketch.minZ) {
                house(sketch, lot, isMended(mended, lot.part));
            }
        }
        for (Span span : layout.spans) {
            span.draw(sketch, isMended(mended, span.part));
        }
        layout.tethers.forEach(tether -> tether.draw(sketch));
        for (Prop prop : layout.props) {
            if (Math.abs(prop.x() - sketch.minX - 8) < 16 && Math.abs(prop.z() - sketch.minZ - 8) < 16) {
                BrokenProps.draw(sketch, prop, layout.streetSkin(prop.age(), land.isle(prop.x(), prop.z())), isMended(mended, partAt(prop.x(), prop.z())), luck);
            }
        }
        return sketch;
    }

    // ---- Streets

    private void street(Sketch s, int x, int z, Use use, boolean whole) {
        int feet = layout.lanes.feet(x, z);
        int y = Math.floorDiv(feet, 2) - 1;
        Skin skin = skins.get(land.isle(x, z) * 4 + layout.ageAt(x, z));
        skin = skin != null ? skin : skins.get(layout.map.main.number() * 4 + 2);
        for (int up = y + 1; up < Math.max(y + 6, land.top(x, z)); up++) {
            s.set(x, up, z, Decay.AIR);
        }
        double off = land.offshore(x, z);
        for (int down = 1; down <= CORBEL + 4 && (off == 0 || down <= CORBEL - off * 1.5); down++) {
            s.add(x, y - down, z, skin.block("foundation"));
        }
        boolean half = Math.floorMod(feet, 2) == 1;
        if (use == Use.KERB) {
            s.set(x, y, z, skin.block("paving_2"));
            if (isBrink(x, z, y)) {
                boolean post = Math.floorMod(x + z, 7) == 0;
                s.set(x, y + 1, z, skin.block(post ? "accent" : "trim_wall"));
                if (post) {
                    s.set(x, y + 2, z, skin.block("trim_slab[type=bottom]"));
                }
            } else if (half) {
                s.set(x, y + 1, z, skin.block("trim_slab[type=bottom]"));
            }
            return;
        }
        String block = paving(x, z, use, skin, whole);
        s.set(x, y, z, block);
        if (half) {
            s.set(x, y + 1, z, skin.block("paving_slab[type=bottom]"));
        }
    }

    private String paving(int x, int z, Use use, Skin skin, boolean whole) {
        double roll = Rand.roll(luck, x, 0, z);
        if (!whole && patches.fractal(x / 9.0, z / 9.0, 2) + (roll - 0.5) * 0.4 > 0.26) {
            return Sketch.ROCK;
        }
        if (use == Use.SQUARE) {
            for (Square square : layout.squares) {
                double distance = Math.hypot(x - square.x(), z - square.z());
                if (distance <= square.radius() + 0.4) {
                    // Rings within rings, one of which is of light
                    int ring = (int) ((square.radius() + 0.4 - distance) / 1.5);
                    return ring == 0 ? skin.block("trim") : ring % 4 == 2 && roll < 0.1 ? BrokenLot.lamp(whole, roll * 9 % 1) : skin.block(ring % 4 == 2 ? "paving_2" : "paving");
                }
            }
        }
        return use == Use.STREET && roll < 0.05 ? skin.block("paving_2") : use == Use.PATH && roll < 0.3 ? Sketch.ROCK : skin.block("paving");
    }

    /** Whether somebody who steps off here falls. */
    private boolean isBrink(int x, int z, int y) {
        for (int[] side : new int[][]{{2, 0}, {-2, 0}, {0, 2}, {0, -2}, {1, 1}, {1, -1}, {-1, 1}, {-1, -1}}) {
            Use there = layout.lanes.at(x + side[0], z + side[1]);
            if (there == Use.FREE && land.top(x + side[0], z + side[1]) < y - 2) {
                return true;
            }
        }
        return false;
    }

    // ---- Houses

    private void house(Sketch s, BrokenLot lot, boolean whole) {
        if (lot.hangs()) {
            shaft(s, lot, whole);
        }
        int rows = switch (lot.design.type) {
            case "rim" -> lot.design.size / 2;
            case "dock" -> lot.design.size - 5;
            default -> 0;
        };
        for (int x = Math.max(lot.minX, s.minX); x < Math.min(lot.minX + lot.design.size, s.minX + 16); x++) {
            for (int z = Math.max(lot.minZ, s.minZ); z < Math.min(lot.minZ + lot.design.size, s.minZ + 16); z++) {
                if (lot.hangs()) {
                    hang(s, lot, x, z, whole);
                    continue;
                }
                boolean ground = lot.row(x, z) >= rows;
                boolean carries = false;
                for (int y = lot.bottom(); y < Math.max(lot.top(), land.top(x, z)); y++) {
                    String block = lot.blockAt(x, y, z, whole);
                    if (block != null) {
                        s.set(x, y, z, block);
                        carries |= y <= lot.ground && Decay.isFloor(block);
                    } else if (y > lot.ground) {
                        s.set(x, y, z, Decay.AIR);
                    } else if (y == lot.ground && ground) {
                        s.set(x, y, z, Sketch.ROCK);
                        carries = true;
                    }
                }
                double off = land.offshore(x, z);
                if (carries) {
                    // Down to the rock, or a few layers of masonry that grow out of it
                    for (int down = 1; down <= 24 && (off == 0 || down <= CORBEL - off * (ground ? 1 : 1.5)); down++) {
                        if (off == 0 && s.isRock(x, lot.ground - down, z)) {
                            break;
                        }
                        if (lot.blockAt(x, lot.ground - down, z, true) == null) {
                            s.add(x, lot.ground - down, z, lot.skin.block("foundation"));
                        }
                    }
                }
            }
        }
    }

    private static void hang(Sketch s, BrokenLot lot, int x, int z, boolean whole) {
        int low = lot.top();
        int high = lot.bottom() - 1;
        for (int y = lot.bottom(); y < lot.top(); y++) {
            if (lot.blockAt(x, y, z, true) != null) {
                low = Math.min(low, y);
                high = y;
            }
        }
        // The stair goes on above the house, so nothing may be left in its way
        boolean stair = Math.max(Math.abs(x - lot.middleX()), Math.abs(z - lot.middleZ())) < BrokenLayout.SHAFT;
        for (int y = low; y <= (stair ? lot.top() - 1 : high); y++) {
            String block = lot.blockAt(x, y, z, whole);
            s.set(x, y, z, block == null ? Decay.AIR : block);
        }
    }

    /** The stair from a street through the rock to the house that hangs below, with a small roof on top. */
    private static void shaft(Sketch s, BrokenLot lot, boolean whole) {
        int floor = lot.street - 1;
        int last = 2 * (floor - lot.ground);
        for (int dx = -BrokenLayout.SHAFT; dx <= BrokenLayout.SHAFT; dx++) {
            for (int dz = -BrokenLayout.SHAFT; dz <= BrokenLayout.SHAFT; dz++) {
                int x = lot.middleX() + dx;
                int z = lot.middleZ() + dz;
                int off = Math.max(Math.abs(dx), Math.abs(dz));
                int step = step(dx, dz, lot.turns);
                for (int y = lot.top(); y <= lot.street + 5; y++) {
                    int up = y - lot.ground;
                    String block;
                    if (off <= 1) {
                        boolean core = off == 0;
                        block = y > lot.street + 3 ? null : core && (y == lot.street + 2 || y % 8 == 3) ? BrokenLot.lamp(whole, Rand.roll(lot.minX, y, 3, lot.minZ))
                                : !core && (y > floor || y % 8 == 3) ? Decay.AIR : lot.skin.block(core ? "accent" : "wall");
                    } else if (off == BrokenLayout.SHAFT) {
                        boolean corner = Math.abs(dx) == Math.abs(dz);
                        block = y <= floor ? lot.skin.block(y == floor ? "trim" : "foundation") : y < lot.street + 4 && corner ? lot.skin.block(y == lot.street + 3 ? "trim" : "trim_wall")
                                : y == lot.street && isOpen(step(dx - Integer.signum(dx) * (Math.abs(dx) == 3 ? 1 : 0), dz - Integer.signum(dz) * (Math.abs(dz) == 3 ? 1 : 0), lot.turns), last)
                                ? lot.skin.block("trim_wall") : null;
                    } else {
                        boolean landing = y == floor && !isOpen(step, last);
                        block = landing ? lot.skin.block("paving") : isStep(step, up, 0, last) ? lot.skin.block("trim")
                                : isStep(step, up, 1, last) ? lot.skin.block("trim_slab[type=bottom]") : Decay.AIR;
                    }
                    int roof = y - lot.street - 4;
                    if (roof >= 0) {
                        block = roof == 0 ? lot.skin.block(off == BrokenLayout.SHAFT ? "roof_slab[type=bottom]" : "roof") : off <= 1 ? lot.skin.block(off == 0 ? "roof" : "roof_slab[type=bottom]") : null;
                    }
                    s.set(x, y, z, block == null ? Decay.AIR : block);
                }
            }
        }
    }

    /** Whether this column has a step on this layer. Every other one is only {@code half} a block high. */
    private static boolean isStep(int step, int up, int half, int last) {
        int number = 2 * up - half;
        return step % 2 == half && number <= last && Math.floorMod(number - step, 16) == 0;
    }

    /** Whether the last few steps come up through the pavement here. */
    private static boolean isOpen(int step, int last) {
        int behind = Math.floorMod(last - step, 16);
        return behind > 0 && behind <= 6;
    }

    /** Which step of the winding stair is in this column, once the house was turned. */
    private static int step(int dx, int dz, int turns) {
        int x = dx;
        int z = dz;
        for (int i = 0; i < turns; i++) {
            int before = x;
            x = z;
            z = -before;
        }
        for (int i = 0; i < WINDING.length; i++) {
            if (WINDING[i][0] == x && WINDING[i][1] == z) {
                return i;
            }
        }
        return 0;
    }
}
