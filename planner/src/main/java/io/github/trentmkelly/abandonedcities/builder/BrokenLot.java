package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Noise;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.List;
import java.util.Map;

/** One building of a city in the End, or whatever else was drawn by hand there. */
final class BrokenLot {

    private static final String BEST = Building.LOOT + "end/vault";
    /** What a lamp looks like while it is dark. */
    private static final String DARK = "purple_stained_glass";
    private static final double STILL_LIT = 0.3;

    final Design design;
    final int minX;
    final int minZ;
    final int turns;
    /** Height of its layer 0. */
    final int ground;
    /** The island it belongs to. */
    final int isle;
    /** Which third of the city it is in. */
    final int part;
    /** The first free height of the street above it, if it hangs below one. */
    int street;
    final Skin skin;
    private final long luck;
    private final Noise patches;
    private final Map<String, List<String>> worn;
    /** Where the crystal of its part was hidden: x, y and z in the world, or null. */
    private int[] secret;

    BrokenLot(Design design, Skin skin, int minX, int minZ, int turns, int ground, int isle, int part, long luck, Map<String, List<String>> worn) {
        this.design = design;
        this.skin = skin;
        this.minX = minX;
        this.minZ = minZ;
        this.turns = turns;
        this.ground = ground;
        this.isle = isle;
        this.part = part;
        this.luck = luck;
        this.patches = new Noise(luck ^ 0x3d1cL);
        this.worn = worn;
    }

    boolean contains(int x, int z) {
        return isWithin(x, z, 0);
    }

    boolean isWithin(int x, int z, int gap) {
        return x >= minX - gap && z >= minZ - gap && x < minX + design.size + gap && z < minZ + design.size + gap;
    }

    int bottom() {
        return ground + design.bottom;
    }

    int top() {
        return ground + design.top;
    }

    int middleX() {
        return minX + design.size / 2;
    }

    int middleZ() {
        return minZ + design.size / 2;
    }

    /** Hangs below the land, so that the streets pass above it. */
    boolean hangs() {
        return design.type.equals("hanging");
    }

    /** The first column in front of its door. */
    int[] doorstep() {
        return doorstep(design, minX, minZ, turns);
    }

    static int[] doorstep(Design design, int minX, int minZ, int turns) {
        return doorstep(design.entrance, design.size, minX, minZ, turns);
    }

    static int[] doorstep(int along, int size, int minX, int minZ, int turns) {
        int last = size - 1;
        return switch (turns) {
            case 0 -> new int[]{minX + along, minZ + size};
            case 1 -> new int[]{minX - 1, minZ + along};
            case 2 -> new int[]{minX + last - along, minZ - 1};
            default -> new int[]{minX + size, minZ + last - along};
        };
    }

    /** How many rows this column is away from the back of the plot. The front has the highest number. */
    int row(int x, int z) {
        int last = design.size - 1;
        return switch (turns) {
            case 0 -> z - minZ;
            case 1 -> last - (x - minX);
            case 2 -> last - (z - minZ);
            default -> x - minX;
        };
    }

    int socketAt(int x, int y, int z) {
        String drawn = design.at(x - minX, y - ground, z - minZ, turns);
        return drawn != null && drawn.startsWith(Design.SOCKET) ? Integer.parseInt(drawn.substring(Design.SOCKET.length())) : -1;
    }

    /** Hides a crystal in the best chest of the building. False if it has none. */
    boolean hide() {
        for (int y = design.bottom; y < design.top; y++) {
            for (int x = 0; x < design.size; x++) {
                for (int z = 0; z < design.size; z++) {
                    String drawn = design.at(x, y, z, turns);
                    if (drawn != null && drawn.startsWith(Building.LOOT) && (secret == null || drawn.startsWith(BEST))) {
                        secret = new int[]{minX + x, ground + y, minZ + z};
                        if (drawn.startsWith(BEST)) {
                            return true;
                        }
                    }
                }
            }
        }
        return secret != null;
    }

    int[] secret() {
        return secret;
    }

    /**
     * What stands here, or null for whatever is there without it. The kinds are those of {@link Design}.
     *
     * @param whole  true if its part of the city was never broken, or was mended
     */
    String blockAt(int x, int y, int z, boolean whole) {
        String drawn = design.at(x - minX, y - ground, z - minZ, turns);
        if (drawn == null) {
            return null;
        }
        if (drawn.startsWith(Building.LOOT)) {
            boolean here = secret != null && secret[0] == x && secret[1] == y && secret[2] == z;
            return here ? Building.LOOT + "end/crystal" + drawn.substring(Skin.nameOf(drawn).length()) : drawn;
        }
        if (drawn.startsWith(Design.LIFE) || drawn.startsWith(Design.SOCKET)) {
            return drawn;
        }
        double roll = Rand.roll(luck, x, y, z);
        if (drawn.equals("lamp")) {
            return lamp(whole, roll);
        }
        String block = skin.block(drawn);
        if (whole) {
            return block;
        }
        if (block.contains("glass") && roll < 0.14) {
            return Decay.AIR;
        }
        List<String> others = worn.get(block);
        if (others != null && Skin.wears(drawn) && patches.fractal((x + y * 0.6) / 9.0, (z - y * 0.7) / 9.0, 2) + 0.5 + (roll - 0.5) * 0.5 > 0.86) {
            return others.get((int) (roll * 1000) % others.size());
        }
        return block;
    }

    static String lamp(boolean whole, double roll) {
        return whole || roll < STILL_LIT ? Skin.LAMP + "[axis=y]" : DARK;
    }
}
