package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/**
 * Mob spawners for those who want a challenge. They take the place of a few blocks in the walls and floors of a building that is
 * already complete, so that any building can have them and none has to know about it.
 *
 * @param count  how many were asked for
 */
record Spawners(int count, List<Spot> spots) {

    record Spot(int x, int y, int z, String mob) {
    }

    static final List<String> MOBS = List.of("zombie", "skeleton", "creeper");

    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    /** Blocks that somebody would miss, that give light, or that are open ground. */
    private static final Pattern KEPT = Pattern.compile(":|glass|lamp|bulb|glowstone|lantern|froglight|shroomlight|magma|barrel|furnace|smoker|bookshelf|spawner|leaves|grass_block|dirt|podzol|bed");
    private static final int TRIES = 300;
    /** Distance between two of them, where there is enough space. */
    private static final int APART = 6;
    /** How high a hall may be and still count as indoors. */
    private static final int HIGHEST = 24;
    /** Blocks in the bounding box of a building that gets as many as were asked for. */
    private static final double ORDINARY = 6000;
    private static final int MOST = 6;

    /** The same answer every time, for as many as were asked for. Large buildings get more, and those without any rooms none. */
    static Spawners in(Structure building, long seed, int count) {
        int[] plot = building.plot();
        int width = plot[2] - plot[0] + 1;
        int length = plot[3] - plot[1] + 1;
        int height = building.top() - building.bottom();
        int all = count * (int) Math.clamp(Math.round(Math.sqrt((double) width * length * height / ORDINARY)), 1, MOST);
        Rand rand = Rand.at(seed, "spawners", plot[0], plot[1]);
        List<Spot> found = new ArrayList<>();
        for (int i = 0; i < all; i++) {
            // One on every level first, then wherever there is space
            Spot spot = search(building, rand, plot, building.bottom() + height * i / all, Math.ceilDiv(height, all), APART, found);
            spot = spot != null ? spot : search(building, rand, plot, building.bottom(), height, 2, found);
            if (spot != null) {
                found.add(spot);
            }
        }
        return new Spawners(count, List.copyOf(found));
    }

    private static Spot search(Structure building, Rand rand, int[] plot, int from, int height, int apart, List<Spot> others) {
        for (int tries = 0; tries < TRIES; tries++) {
            int x = plot[0] + rand.nextInt(plot[2] - plot[0] + 1);
            int y = from + rand.nextInt(height);
            int z = plot[1] + rand.nextInt(plot[3] - plot[1] + 1);
            if (isFit(building, x, y, z) && others.stream().noneMatch(other -> Math.max(Math.max(Math.abs(other.x - x), Math.abs(other.z - z)), Math.abs(other.y - y)) < apart)) {
                return new Spot(x, y, z, MOBS.get(rand.nextInt(MOBS.size())));
            }
        }
        return null;
    }

    /** True for a block that can be spared, with space for a monster right beside or on top of it, but that nobody sees from outside. */
    private static boolean isFit(Structure building, int x, int y, int z) {
        String block = building.blockAt(x, y, z);
        if (block == null || !Decay.isFloor(block) || KEPT.matcher(block).find()) {
            return false;
        }
        boolean room = isRoom(building, x, y + 1, z);
        if (!room && isFree(building, x, y + 1, z)) {
            return false;
        }
        for (int[] side : SIDES) {
            int nx = x + side[0];
            int nz = z + side[1];
            if (isFree(building, nx, y, nz) && !isCovered(building, nx, y, nz)) {
                return false;
            }
            room |= isRoom(building, nx, y, nz) || isRoom(building, nx, y - 1, nz);
        }
        return room;
    }

    /** Whether a monster could stand here with a roof above it. */
    private static boolean isRoom(Structure building, int x, int y, int z) {
        return isFree(building, x, y, z) && isFree(building, x, y + 1, z) && !isFree(building, x, y - 1, z) && isCovered(building, x, y + 1, z);
    }

    private static boolean isFree(Structure building, int x, int y, int z) {
        String block = building.blockAt(x, y, z);
        return block == null ? y >= building.floor() : block.equals(AIR);
    }

    /** Nothing in a heap of rubble has a roof, so there it does not matter. */
    private static boolean isCovered(Structure building, int x, int y, int z) {
        if (building.isHeap()) {
            return true;
        }
        for (int up = 1; up <= HIGHEST; up++) {
            if (!isFree(building, x, y + up, z)) {
                return true;
            }
        }
        return false;
    }

    /** Puts those in this chunk where they belong, unless something else has dug the wall away since. */
    void build(Canvas canvas) {
        for (Spot spot : spots) {
            if (spot.x >> 4 == canvas.minX() >> 4 && spot.z >> 4 == canvas.minZ() >> 4 && canvas.isSolid(spot.x, spot.y, spot.z)) {
                canvas.spawner(spot.x, spot.y, spot.z, spot.mob);
            }
        }
    }
}
