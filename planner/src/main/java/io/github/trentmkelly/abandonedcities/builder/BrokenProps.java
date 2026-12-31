package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.builder.BrokenLayout.Prop;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.HashSet;
import java.util.Set;

/** The small things beside the streets of a city in the End. */
final class BrokenProps {

    private record Cell(int x, int y, int z) {
        Cell next(int[] side) {
            return new Cell(x + side[0], y + side[1], z + side[2]);
        }
    }

    private static final int[][] SIDES = {{0, 0, -1}, {1, 0, 0}, {0, 0, 1}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}};
    private static final String[] NAMES = {"north", "east", "south", "west", "up", "down"};

    private BrokenProps() {
    }

    static void draw(Sketch s, Prop prop, Skin skin, boolean whole, long luck) {
        switch (prop.kind()) {
            case LAMP -> lamp(s, prop, skin, whole, luck);
            case BENCH -> bench(s, prop, skin);
            case CHORUS -> chorus(s, prop, Rand.at(luck, "chorus", prop.x(), prop.z()));
        }
    }

    /** Each age made its lamps taller, and the last one bent them away from the street. */
    private static void lamp(Sketch s, Prop prop, Skin skin, boolean whole, long luck) {
        int x = prop.x();
        int z = prop.z();
        int y = prop.ground();
        String light = BrokenLot.lamp(whole, Rand.roll(luck, x, 40, z));
        s.set(x, y, z, skin.block("trim"));
        s.set(x, y + 1, z, skin.block("accent"));
        int tall = prop.age() + 2;
        for (int up = 2; up <= tall; up++) {
            s.set(x, y + up, z, skin.block("trim_wall"));
        }
        if (prop.age() < 3) {
            s.set(x, y + tall + 1, z, light);
            s.set(x, y + tall + 2, z, prop.age() == 1 ? skin.block("trim_slab[type=bottom]") : "end_rod[facing=up]");
            return;
        }
        int[] away = SIDES[(prop.turns() + 2) % 4];
        s.set(x, y + tall + 1, z, skin.block("trim"));
        s.set(x + away[0], y + tall + 1, z + away[2], skin.block("trim_slab[type=top]"));
        s.set(x + away[0], y + tall, z + away[2], "iron_chain[axis=y]");
        s.set(x + away[0], y + tall - 1, z + away[2], light);
    }

    /** A seat with a view of what is below. */
    private static void bench(Sketch s, Prop prop, Skin skin) {
        int[] ahead = SIDES[(prop.turns() + 2) % 4];
        int high = prop.age() == 3 ? 2 : 1;
        for (int side = -1; side <= 1; side++) {
            int x = prop.x() + ahead[2] * side;
            int z = prop.z() + ahead[0] * side;
            for (int up = 0; up < high; up++) {
                s.set(x, prop.ground() + up, z, skin.block("trim"));
            }
            s.set(x, prop.ground() + high, z, skin.block("trim_stairs[facing=" + NAMES[prop.turns()] + ",half=bottom]"));
        }
    }

    /** The only tree that grows here. */
    private static void chorus(Sketch s, Prop prop, Rand rand) {
        Set<Cell> plant = new HashSet<>();
        Set<Cell> flowers = new HashSet<>();
        Cell root = new Cell(prop.x(), prop.ground() + 1, prop.z());
        grow(root, rand, plant, flowers, root, 0);
        Cell soil = new Cell(root.x, root.y - 1, root.z);
        if (s.contains(soil.x, soil.z)) {
            s.set(soil.x, soil.y, soil.z, Sketch.ROCK);
        }
        for (Cell cell : plant) {
            StringBuilder state = new StringBuilder("chorus_plant[");
            for (int i = 0; i < SIDES.length; i++) {
                Cell next = cell.next(SIDES[i]);
                state.append(i > 0 ? "," : "").append(NAMES[i]).append('=').append(plant.contains(next) || flowers.contains(next) || next.equals(soil));
            }
            s.add(cell.x, cell.y, cell.z, state.append(']').toString());
        }
        for (Cell cell : flowers) {
            s.add(cell.x, cell.y, cell.z, "chorus_flower[age=5]");
        }
    }

    private static void grow(Cell from, Rand rand, Set<Cell> plant, Set<Cell> flowers, Cell root, int depth) {
        int tall = rand.nextInt(4) + 1 + (depth == 0 ? 1 : 0);
        Cell top = from;
        for (int up = 0; up < tall; up++) {
            top = new Cell(from.x, from.y + up, from.z);
            if (up > 0 && isCrowded(top, new Cell(from.x, top.y - 1, from.z), plant)) {
                return;
            }
            plant.add(top);
        }
        boolean branched = false;
        if (depth < 4) {
            for (int tries = rand.nextInt(4) + (depth == 0 ? 1 : 0); tries > 0; tries--) {
                Cell next = top.next(SIDES[rand.nextInt(4)]);
                if (Math.abs(next.x - root.x) < 5 && Math.abs(next.z - root.z) < 5 && !plant.contains(next) && !isCrowded(next, top, plant) && !plant.contains(new Cell(next.x, next.y - 1, next.z))) {
                    grow(next, rand, plant, flowers, root, depth + 1);
                    branched = true;
                }
            }
        }
        if (!branched) {
            flowers.add(new Cell(top.x, top.y + 1, top.z));
        }
    }

    private static boolean isCrowded(Cell cell, Cell from, Set<Cell> plant) {
        for (int i = 0; i < 4; i++) {
            Cell next = cell.next(SIDES[i]);
            if (!next.equals(from) && plant.contains(next)) {
                return true;
            }
        }
        return false;
    }
}
