package io.github.trentmkelly.abandonedcities.builder;

import java.util.List;
import java.util.Map;

/** One building of a sunken city: where it stands, and what the sea and the disaster left of it. */
final class SunkenLot {

    /** Damage from which a building has broken open, so that the air in it is gone. */
    private static final double OPEN = 0.12;

    final Design design;
    final int minX;
    final int minZ;
    private final Skin skin;
    private final int turns;
    final int ground;
    private final Basin basin;
    private final Map<String, List<String>> worn;
    private final boolean flooded;

    SunkenLot(Design design, Skin skin, int middleX, int middleZ, int turns, int ground, Basin basin, Map<String, List<String>> worn) {
        this.design = design;
        this.skin = skin;
        this.minX = middleX - design.size / 2;
        this.minZ = middleZ - design.size / 2;
        this.turns = turns;
        this.ground = ground;
        this.basin = basin;
        this.worn = worn;
        double most = 0;
        for (int dx = 0; dx <= design.size; dx += 4) {
            for (int dz = 0; dz <= design.size; dz += 4) {
                most = Math.max(most, basin.damage(minX + dx, minZ + dz));
            }
        }
        this.flooded = most > OPEN;
    }

    boolean overlaps(SunkenLot other, int gap) {
        return minX - gap < other.minX + other.design.size && other.minX - gap < minX + design.size
                && minZ - gap < other.minZ + other.design.size && other.minZ - gap < minZ + design.size;
    }

    boolean contains(int x, int z) {
        return isWithin(x, z, 0);
    }

    boolean isWithin(int x, int z, int gap) {
        return x >= minX - gap && z >= minZ - gap && x < minX + design.size + gap && z < minZ + design.size + gap;
    }

    int middleX() {
        return minX + design.size / 2;
    }

    int middleZ() {
        return minZ + design.size / 2;
    }

    int bottom() {
        return ground + design.bottom;
    }

    int top() {
        return ground + design.top;
    }

    /** What stands here now, or null for whatever the sea put there. The kinds are those of {@link Design}. */
    String blockAt(int x, int y, int z) {
        String drawn = design.at(x - minX, y - ground, z - minZ, turns);
        if (drawn == null) {
            return null;
        }
        if (drawn.startsWith(Building.LOOT) || drawn.startsWith(Design.LIFE) || drawn.startsWith(Design.SOCKET)) {
            return isGone(x, y, z, basin.damage(x, z) * 1.3) ? Drowned.WATER : flooded ? Drowned.wet(drawn) : drawn;
        }
        String block = skin.block(drawn);
        if (basin.intact) {
            return block;
        }
        double damage = basin.damage(x, z);
        if (damage > 0 && isGone(x, y, z, damage)) {
            return y <= ground ? null : Drowned.WATER;
        }
        if (flooded) {
            block = block.equals(Decay.AIR) ? Drowned.WATER : Drowned.wet(block);
        }
        double roll = basin.roll(x, y, z);
        if (block.contains("glass") && roll < (flooded ? 0.35 : 0.06) && !holdsAir(x, y, z)) {
            return Drowned.WATER;
        }
        List<String> others = worn.get(block);
        if (others != null && (basin.patch(x + y, z - y) > 0.62 && roll < 0.4 || roll < 0.03)) {
            return others.get((int) (roll * 1000) % others.size());
        }
        return block;
    }

    /** The higher up and the closer to the middle of the blast, the less is left. */
    private boolean isGone(int x, int y, int z, double damage) {
        double up = (y - ground) / (double) Math.max(8, design.top);
        double ragged = basin.patch(x + y * 2, z - y) * 0.5 + basin.roll(x, y / 2, z) * 0.22;
        return y > ground - 2 && damage * (0.75 + up * 1.1) > 0.35 + ragged;
    }

    /** True if water would run into a room if this block were not there. */
    private boolean holdsAir(int x, int y, int z) {
        return !flooded && (isDry(x + 1, y, z) || isDry(x - 1, y, z) || isDry(x, y, z + 1) || isDry(x, y, z - 1) || isDry(x, y - 1, z) || isDry(x, y + 1, z));
    }

    /** Air, or something small that stands in it. */
    private boolean isDry(int x, int y, int z) {
        String drawn = design.at(x - minX, y - ground, z - minZ, turns);
        return drawn != null && !drawn.equals(Drowned.WATER) && !drawn.contains("waterlogged=true") && !Decay.isFloor(skin.block(drawn));
    }
}
