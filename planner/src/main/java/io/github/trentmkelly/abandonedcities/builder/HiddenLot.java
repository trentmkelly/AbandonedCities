package io.github.trentmkelly.abandonedcities.builder;

import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;

/** One building of a hidden city: where it stands, and what time or the disaster left of it. */
final class HiddenLot {

    private static final Pattern WITHERS = Pattern.compile("^(poppy|dandelion|cornflower|allium|azure_bluet|oxeye_daisy|lily_of_the_valley|wildflowers|pink_petals|short_grass|fern|sweet_berry_bush|torchflower|pitcher_plant)$|_tulip$");
    private static final Pattern PERISHES = Pattern.compile("^(cake|fire|torch|wall_torch|wheat|carrots|potatoes|beetroots|melon|pumpkin|melon_stem|pumpkin_stem|hay_block)$|_candle_cake$|^candle_cake$");
    private static final Pattern GOES_OUT = Pattern.compile("candle$|campfire$|furnace$|smoker$");

    private static final String BEST = Building.LOOT + "hidden/vault";

    final Design design;
    final int minX;
    final int minZ;
    final int ground;
    final int district;
    /** Hangs from the roof instead of standing on the ground. */
    final boolean hangs;
    private final Skin skin;
    private final int turns;
    private final Hollow hollow;
    private final Ruin ruin;
    private final Map<String, List<String>> worn;
    /** Where the crystal of this district was hidden: x, y and z in the world, or null. */
    private int[] secret;
    /** Null until somebody asked. */
    private volatile Boolean dry;

    HiddenLot(Design design, Skin skin, int middleX, int middleZ, int turns, int ground, boolean hangs, Hollow hollow, Ruin ruin, Map<String, List<String>> worn) {
        this.design = design;
        this.skin = skin;
        this.minX = middleX - design.size / 2;
        this.minZ = middleZ - design.size / 2;
        this.turns = turns;
        this.ground = ground;
        this.hangs = hangs;
        this.hollow = hollow;
        this.ruin = ruin;
        this.worn = worn;
        this.district = hollow.district(middleX, middleZ);
    }

    boolean overlaps(HiddenLot other, int gap) {
        return minX - gap < other.minX + other.design.size && other.minX - gap < minX + design.size
                && minZ - gap < other.minZ + other.design.size && other.minZ - gap < minZ + design.size;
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

    /** The middle of the front, one block outside, for whatever leads up to it. */
    int[] doorstep() {
        int along = design.entrance;
        int last = design.size - 1;
        return switch (turns) {
            case 0 -> new int[]{minX + along, minZ + design.size};
            case 1 -> new int[]{minX - 1, minZ + along};
            case 2 -> new int[]{minX + last - along, minZ - 1};
            default -> new int[]{minX + design.size, minZ + last - along};
        };
    }

    /** The middle of the back, one block outside, and the direction in which it looks. */
    int[] back() {
        int middle = design.size / 2;
        return switch (turns) {
            case 0 -> new int[]{minX + middle, minZ - 1, 0, -1};
            case 1 -> new int[]{minX + design.size, minZ + middle, 1, 0};
            case 2 -> new int[]{minX + middle, minZ + design.size, 0, 1};
            default -> new int[]{minX - 1, minZ + middle, -1, 0};
        };
    }

    /** The number of the socket that was drawn here, or -1. */
    int socketAt(int x, int y, int z) {
        String drawn = design.at(x - minX, y - ground, z - minZ, turns);
        return drawn != null && drawn.startsWith(Design.SOCKET) ? Integer.parseInt(drawn.substring(Design.SOCKET.length())) : -1;
    }

    int[] socket(int number) {
        for (int y = bottom(); y < top(); y++) {
            for (int x = minX; x < minX + design.size; x++) {
                for (int z = minZ; z < minZ + design.size; z++) {
                    if (socketAt(x, y, z) == number) {
                        return new int[]{x, y, z};
                    }
                }
            }
        }
        return null;
    }

    /** Hides the crystal of this district in the best chest of the building. False if it has none that is still there. */
    boolean hide() {
        int[] best = null;
        for (int y = design.bottom; y < design.top; y++) {
            for (int x = 0; x < design.size; x++) {
                for (int z = 0; z < design.size; z++) {
                    String drawn = design.at(x, y, z, turns);
                    if (drawn != null && drawn.startsWith(Building.LOOT) && !ruin.isGone(this, minX + x, ground + y, minZ + z)
                            && (best == null || drawn.startsWith(BEST))) {
                        best = new int[]{minX + x, ground + y, minZ + z};
                        if (drawn.startsWith(BEST)) {
                            secret = best;
                            return true;
                        }
                    }
                }
            }
        }
        secret = best;
        return best != null;
    }

    int[] secret() {
        return secret;
    }

    boolean isSecret(int x, int y, int z) {
        return secret != null && secret[0] == x && secret[1] == y && secret[2] == z;
    }

    /** Whether its water ran out through a hole. Ordinary ruins are too small for that. */
    private boolean isDry() {
        if (ruin.mood.damage() <= Mood.RUINED) {
            return false;
        }
        Boolean known = dry;
        if (known == null) {
            known = leaks();
            dry = known;
        }
        return known;
    }

    private boolean leaks() {
        for (int y = bottom(); y < top(); y++) {
            for (int x = minX; x < minX + design.size; x++) {
                for (int z = minZ; z < minZ + design.size; z++) {
                    String drawn = design.at(x - minX, y - ground, z - minZ, turns);
                    if (drawn != null && (drawn.equals("water") || drawn.contains("waterlogged=true")) && !ruin.isGone(this, x, y, z)
                            && (ruin.isGone(this, x + 1, y, z) || ruin.isGone(this, x - 1, y, z) || ruin.isGone(this, x, y, z + 1) || ruin.isGone(this, x, y, z - 1)
                            || ruin.isGone(this, x, y - 1, z))) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** What stands here now, or null for whatever the cavern has here. The kinds are those of {@link Design}. */
    String blockAt(int x, int y, int z, boolean lit) {
        String drawn = design.at(x - minX, y - ground, z - minZ, turns);
        if (drawn == null) {
            return null;
        }
        if (ruin.isGone(this, x, y, z)) {
            return y <= ground && !hangs ? null : Decay.AIR;
        }
        if (drawn.startsWith(Building.LOOT) || drawn.startsWith(Design.LIFE)) {
            return drawn;
        }
        String block = skin.block(drawn);
        if (isDry()) {
            block = block.equals("water") ? Decay.AIR : block.replace("waterlogged=true", "waterlogged=false");
        }
        String name = Skin.nameOf(block);
        double roll = hollow.roll(x, y, z);
        if (!ruin.mood.recent()) {
            if (PERISHES.matcher(name).find()) {
                return Decay.AIR;
            }
            if (WITHERS.matcher(name).find()) {
                return lit ? block : roll < 0.4 ? "dead_bush" : Decay.AIR;
            }
            if (GOES_OUT.matcher(name).find()) {
                return block.replace("lit=true", "lit=false");
            }
            if (name.endsWith("lantern") && !name.equals("sea_lantern") && roll < 0.8) {
                return "iron_chain[axis=y]";
            }
            if (name.equals("water_cauldron")) {
                return "cauldron";
            }
        }
        if (name.endsWith("copper_bulb")) {
            return lamp(block, lit, roll);
        }
        if (ruin.mood.intact()) {
            return block;
        }
        double damage = ruin.damage(x, z);
        if (block.contains("glass") && roll < (ruin.mood.recent() ? damage * 2 : 0.2 + damage)) {
            return Decay.AIR;
        }
        List<String> others = worn.get(block);
        double age = ruin.mood.recent() ? damage * 0.8 : 0.35 + damage;
        if (others != null && hollow.patch(x + y, z - y) * 0.6 + roll * 0.4 < age * 0.62) {
            return others.get((int) (roll * 1000) % others.size());
        }
        return block;
    }

    /** Lamps go out with the sun of their district, except for a few while there was still somebody to look after them. */
    private String lamp(String block, boolean lit, double roll) {
        boolean burns = lit ? ruin.mood.recent() || roll < 0.75 : ruin.mood.recent() && roll < 0.22;
        return burns ? block : block.replace("lit=true", "lit=false");
    }
}
