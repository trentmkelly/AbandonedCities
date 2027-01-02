package io.github.trentmkelly.abandonedcities.builder;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * A tunnel that runs far below the fields and comes back to where it began: four straight parts and four bends. Something thick lies along
 * its outer wall, and a railway along the inner one. Positions are those of a {@link GreatPlan}, and layers are those of its designs.
 *
 * @param straight  half the length of a straight part
 * @param bend      radius of a bend, to the middle of the way to walk
 */
record Ring(int x, int z, int straight, int bend) {

    static final int FLOOR = -32;
    private static final int ROOF = -26;
    /** Distances from the middle of the way, outwards. */
    private static final int OUTER_WALL = 5;
    private static final int TUBE = 3;
    private static final int TRACK = -2;
    private static final int INNER_WALL = -3;
    private static final int PIECE = 7;

    private record Cell(int x, int z) {
    }

    /** From the middle of the ring to that of the tunnel, along an axis. */
    int half() {
        return straight + bend;
    }

    private int across(int atX, int atZ) {
        double dx = Math.abs(atX - x) - straight;
        double dz = Math.abs(atZ - z) - straight;
        return (int) Math.round(Math.hypot(Math.max(0, dx), Math.max(0, dz)) + Math.min(0, Math.max(dx, dz)) - bend);
    }

    private int along(int atX, int atZ) {
        int dx = atX - x;
        int dz = atZ - z;
        if (Math.abs(dx) > straight && Math.abs(dz) > straight) {
            return (int) Math.floor(Math.atan2(Math.abs(dz) - straight, Math.abs(dx) - straight) * bend);
        }
        return Math.abs(dx) > Math.abs(dz) ? dz : dx;
    }

    /** Null if the ring is somewhere else. */
    String block(int atX, int layer, int atZ) {
        int across = across(atX, atZ);
        if (across < INNER_WALL || across > OUTER_WALL || layer < FLOOR || layer > ROOF) {
            return null;
        }
        int step = Math.floorMod(along(atX, atZ), PIECE);
        boolean rib = step == 0;
        if (across == INNER_WALL || across == OUTER_WALL || layer == ROOF || layer == FLOOR) {
            boolean lamp = layer == ROOF && across == 0 && Math.floorMod(along(atX, atZ), PIECE * 2) == PIECE / 2;
            return lamp ? "redstone_lamp" : layer == FLOOR && across == TRACK ? "polished_andesite" : rib ? "light_gray_concrete" : "smooth_stone";
        }
        int aside = Math.abs(across - TUBE);
        int up = Math.abs(layer - FLOOR - TUBE);
        if (aside > 1) {
            return Decay.AIR;
        }
        if (step < 2) {
            return up <= 1 ? "light_gray_concrete" : layer == FLOOR + 1 ? "polished_andesite" : Decay.AIR;
        }
        return aside + up <= 1 ? "cyan_concrete" : Decay.AIR;
    }

    /** The whole railway, by the shape of its rails at each {@code {x, z}}. */
    Map<List<Integer>, String> rails() {
        List<Cell> line = new ArrayList<>();
        double radius = bend + TRACK;
        int steps = (int) (half() * 8 * 6);
        for (int i = 0; i < steps; i++) {
            double angle = Math.PI * 2 * i / steps;
            // A ray from the middle meets the line once
            double low = 0;
            double high = half() * 1.5;
            for (int n = 0; n < 30; n++) {
                double t = (low + high) / 2;
                double dx = Math.abs(Math.cos(angle) * t) - straight;
                double dz = Math.abs(Math.sin(angle) * t) - straight;
                double off = Math.hypot(Math.max(0, dx), Math.max(0, dz)) + Math.min(0, Math.max(dx, dz)) - radius;
                if (off < 0) {
                    low = t;
                } else {
                    high = t;
                }
            }
            Cell next = new Cell(x + (int) Math.round(Math.cos(angle) * low), z + (int) Math.round(Math.sin(angle) * low));
            Cell last = line.isEmpty() ? null : line.getLast();
            if (next.equals(last)) {
                continue;
            }
            if (last != null && last.x != next.x && last.z != next.z) {
                line.add(new Cell(last.x, next.z));
            }
            line.add(next);
        }
        while (line.getLast().equals(line.getFirst())) {
            line.removeLast();
        }
        Map<List<Integer>, String> rails = new HashMap<>();
        for (int i = 0; i < line.size(); i++) {
            Cell at = line.get(i);
            String a = side(at, line.get((i + line.size() - 1) % line.size()));
            String b = side(at, line.get((i + 1) % line.size()));
            boolean north = a.equals("north") || b.equals("north");
            boolean south = a.equals("south") || b.equals("south");
            boolean east = a.equals("east") || b.equals("east");
            rails.put(List.of(at.x, at.z), north && south ? "north_south" : !north && !south ? "east_west" : (north ? "north_" : "south_") + (east ? "east" : "west"));
        }
        return rails;
    }

    private static String side(Cell from, Cell to) {
        return to.x > from.x ? "east" : to.x < from.x ? "west" : to.z > from.z ? "south" : "north";
    }
}
