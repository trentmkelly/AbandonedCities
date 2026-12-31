package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Road;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** What people added to a town that they never left: beds in some of its houses, and a wall of scrap around it. */
final class Survivors {

    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private static final String[] NAMES = {"north", "east", "south", "west"};
    /** Houses with somebody in them. More live around the middle of the town, where everything else is. */
    private static final int HOUSEHOLDS = 4;
    /** The same for towns without a commons, in which others live. */
    private static final int MORE_HOUSEHOLDS = 7;
    /** How far outside the houses the wall runs. */
    private static final double YARD = 4;
    private static final double THICK = 1.42;
    private static final double WAY = 4.5;
    /** Every so many blocks, a gap leads out to the fields. */
    private static final int GAPS = 26;
    private static final String[] SCRAP = {"white_concrete", "red_concrete", "light_blue_concrete", "gray_concrete", "yellow_concrete", "weathered_copper",
            "oxidized_copper", "cobblestone", "light_gray_concrete", "bricks", "green_concrete", "stone_bricks"};
    /** Each with the block of its trade. */
    private static final String[][] JOBS = {{"farmer", "composter"}, {"fletcher", "fletching_table"}, {"farmer", "composter"}, {"mason", "stonecutter"},
            {"fisherman", "barrel"}, {"cartographer", "cartography_table"}, {"weaponsmith", "grindstone"}, {"butcher", "smoker"}};

    private record Spot(int x, int y, int z) {
    }

    private final Site site;
    private final City town;
    private final LotMap lots;
    private final Road road;
    private final int minX;
    private final int minZ;
    private final int size;
    /** Distance to the closest lot that belongs inside, for every column around the town. */
    private final float[] distance;
    private volatile Map<Spot, String> homes;

    /** @param road  the one that leads here, or null */
    Survivors(Site site, Road road) {
        this.site = site;
        this.town = site.layout.plan().city();
        this.lots = site.layout.lots();
        this.road = road;
        int reach = town.radius() * 3 / 2 + 40;
        this.minX = town.x() - reach;
        this.minZ = town.z() - reach;
        this.size = reach * 2 + 1;
        this.distance = new float[size * size];
        measure();
    }

    private void measure() {
        for (int i = 0; i < distance.length; i++) {
            Lot lot = lots.lotAt(minX + i % size, minZ + i / size);
            distance[i] = lot != null && lot.use() != Lot.Use.FIELD ? 0 : 1000;
        }
        // Once from each corner is close enough to the real distance
        for (int i = 0; i < distance.length; i++) {
            spread(i, -1, 0, 1);
            spread(i, 0, -1, 1);
            spread(i, -1, -1, 1.41f);
            spread(i, 1, -1, 1.41f);
        }
        for (int i = distance.length - 1; i >= 0; i--) {
            spread(i, 1, 0, 1);
            spread(i, 0, 1, 1);
            spread(i, 1, 1, 1.41f);
            spread(i, -1, 1, 1.41f);
        }
    }

    private void spread(int i, int dx, int dz, float step) {
        int x = i % size + dx;
        int z = i / size + dz;
        if (x >= 0 && z >= 0 && x < size && z < size) {
            distance[i] = Math.min(distance[i], distance[x + z * size] + step);
        }
    }

    /** True if the wall stands here. */
    private boolean isWall(int x, int z) {
        int cx = x - minX;
        int cz = z - minZ;
        if (cx < 0 || cz < 0 || cx >= size || cz >= size || lots.roadAt(x, z) != null || lots.isPavement(x, z)) {
            return false;
        }
        double from = distance[cx + cz * size];
        if (from < YARD || from >= YARD + THICK || isNearRoad(x, z)) {
            return false;
        }
        double around = Math.atan2(z - town.z(), x - town.x()) * Math.hypot(x - town.x(), z - town.z());
        return Math.floorMod((int) Math.floor(around), GAPS) > 1;
    }

    private boolean isNearRoad(int x, int z) {
        for (int i = 1; road != null && i < road.points().size(); i++) {
            Road.Point a = road.points().get(i - 1);
            Road.Point b = road.points().get(i);
            if (Math.hypot(a.x() - town.x(), a.z() - town.z()) > size) {
                return false;
            }
            double dx = b.x() - a.x();
            double dz = b.z() - a.z();
            double t = Math.clamp(((x - a.x()) * dx + (z - a.z()) * dz) / Math.max(1, dx * dx + dz * dz), 0.0, 1.0);
            if (Math.hypot(a.x() + dx * t - x, a.z() + dz * t - z) < WAY) {
                return true;
            }
        }
        return false;
    }

    /** Stacked cars, doors and planks, on whatever ground the town left here. */
    void wall(Canvas canvas, int x, int z) {
        if (!isWall(x, z)) {
            return;
        }
        int surface = canvas.surface(x, z);
        Lot lot = lots.lotAt(x, z);
        int y = lot != null ? (int) Math.round(site.ground.level(x + 0.5, z + 0.5)) : site.landscaped(x, z, surface);
        if (y < site.seaLevel()) {
            return;
        }
        int height = 3 + (Rand.roll(site.seed, Math.floorDiv(x, 3), 21, Math.floorDiv(z, 3)) < 0.4 ? 1 : 0);
        for (int up = -1; up < height; up++) {
            double roll = Rand.roll(site.seed, Math.floorDiv(x + up, 3), 22 + up / 2, Math.floorDiv(z + up, 3));
            boolean window = up == 1 && Rand.roll(site.seed, x, 23, z) < 0.14;
            canvas.set(x, y + up, z, up < 0 ? "coarse_dirt" : window ? "iron_bars" : SCRAP[(int) (roll * SCRAP.length)]);
        }
    }

    /** What stands in a room of a house, or null if nobody lives in this corner. */
    String at(int x, int y, int z) {
        Map<Spot, String> known = homes;
        if (known == null) {
            known = moveIn();
            homes = known;
        }
        return known.get(new Spot(x, y, z));
    }

    private Map<Spot, String> moveIn() {
        List<Lot> houses = new ArrayList<>(lots.lots().stream().filter(lot -> lot.use() == Lot.Use.HOUSE).toList());
        houses.sort(Comparator.comparingDouble(lot -> Math.hypot((lot.minX() + lot.maxX()) / 2.0 - town.x(), (lot.minZ() + lot.maxZ()) / 2.0 - town.z())));
        Rand rand = Rand.at(site.seed, "households", 0, 0);
        int first = rand.nextInt(JOBS.length);
        Map<Spot, String> all = new HashMap<>();
        int found = 0;
        boolean commons = site.layout.plan().landmarks().stream().anyMatch(landmark -> landmark.type().id().equals("commons"));
        for (Lot lot : houses) {
            Building house = site.building(lot);
            Map<Spot, String> home = house == null ? null : home(house, rand, JOBS[(first + found) % JOBS.length]);
            if (home != null) {
                all.putAll(home);
                if (++found == (commons ? HOUSEHOLDS : MORE_HOUSEHOLDS)) {
                    break;
                }
            }
        }
        return all;
    }

    /** A bed along a wall, the block of a trade at its foot and room to stand beside it. Null if there is no such place. */
    private static Map<Spot, String> home(Building house, Rand rand, String[] job) {
        List<int[]> choices = new ArrayList<>();
        int y = house.floor();
        Set<List<Integer>> hallways = house.hallways();
        for (int x = house.minX(); x < house.minX() + 40; x++) {
            for (int z = house.minZ(); z < house.minZ() + 40; z++) {
                for (int side = 0; side < 4 && house.isRoomFor(x, z); side++) {
                    int dx = SIDES[side][0];
                    int dz = SIDES[side][1];
                    // Pillow, foot, workplace, all with the same wall behind them
                    if (house.isRoomFor(x + dx, z + dz) && house.isRoomFor(x + dx * 2, z + dz * 2)) {
                        for (int hand = -1; hand <= 1; hand += 2) {
                            int sx = -dz * hand;
                            int sz = dx * hand;
                            if (hallways.contains(List.of(x + dx + sx, z + dz + sz)) && hallways.contains(List.of(x + dx * 2 + sx, z + dz * 2 + sz))
                                    && !house.isOpen(x - sx, z - sz) && !house.isOpen(x + dx - sx, z + dz - sz) && !house.isOpen(x + dx * 2 - sx, z + dz * 2 - sz)) {
                                choices.add(new int[]{x, z, side, hand});
                            }
                        }
                    }
                }
            }
        }
        if (choices.isEmpty()) {
            return null;
        }
        Collections.sort(choices, Comparator.comparingInt((int[] a) -> a[0]).thenComparingInt(a -> a[1]).thenComparingInt(a -> a[2]).thenComparingInt(a -> a[3]));
        int[] at = choices.get(rand.nextInt(choices.size()));
        int dx = SIDES[at[2]][0];
        int dz = SIDES[at[2]][1];
        String colour = List.of("red", "blue", "yellow", "green", "orange", "white").get(rand.nextInt(6));
        String facing = NAMES[(at[2] + 2) % 4];
        Map<Spot, String> home = new HashMap<>();
        home.put(new Spot(at[0], y, at[1]), colour + "_bed[facing=" + facing + ",part=head]");
        home.put(new Spot(at[0] + dx, y, at[1] + dz), colour + "_bed[facing=" + facing + ",part=foot]");
        home.put(new Spot(at[0] + dx * 2, y, at[1] + dz * 2), job[1]);
        int sx = -dz * at[3];
        int sz = dx * at[3];
        home.put(new Spot(at[0] + dx * 2 + sx, y, at[1] + dz * 2 + sz), Design.LIFE + "villager:" + job[0]);
        for (Spot spot : List.copyOf(home.keySet())) {
            home.put(new Spot(spot.x, y + 1, spot.z), Decay.AIR);
        }
        home.put(new Spot(at[0] + dx + sx, y, at[1] + dz + sz), Decay.AIR);
        home.put(new Spot(at[0] + dx + sx, y + 1, at[1] + dz + sz), Decay.AIR);
        return home;
    }
}
