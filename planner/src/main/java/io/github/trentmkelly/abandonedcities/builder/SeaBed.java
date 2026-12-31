package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.Comparator;
import java.util.List;

/**
 * A round piece of the bottom of the sea, with part of a house on it, that lies in an island of the End. The rest of that house still stands
 * beside a round hole in every city below the sea.
 */
final class SeaBed {

    static final double RADIUS = BrokenLayout.Landing.RADIUS + 0.3;
    /** Where the middle of the house is, seen from the middle of the piece. */
    static final int ASIDE = 8;
    private static final List<String> BONES = List.of("tube", "brain", "bubble", "fire", "horn");

    private final int x;
    private final int y;
    private final int z;
    private final Design house;
    private final Skin skin;

    SeaBed(int x, int y, int z, SunkenSite.Stock stock) {
        this.x = x;
        this.y = y;
        this.z = z;
        this.house = house(stock);
        this.skin = skin(stock);
    }

    /** The same house here as there, or null if there are no designs. */
    static Design house(SunkenSite.Stock stock) {
        return stock.designs().getOrDefault("home", List.of()).stream().min(Comparator.comparing(design -> design.id)).orElse(null);
    }

    static Skin skin(SunkenSite.Stock stock) {
        Palette palette = stock.palettes().get("white");
        return new Skin(palette, Skin.walls(palette, 0));
    }

    /** Whether something was taken along. All distances are from the middle of the piece. */
    static boolean contains(double dx, double dy, double dz) {
        return dx * dx + dy * dy + dz * dz <= RADIUS * RADIUS;
    }

    void draw(Sketch s) {
        for (int px = Math.max(s.minX, x - 14); px <= Math.min(s.minX + 15, x + 14); px++) {
            for (int pz = Math.max(s.minZ, z - 14); pz <= Math.min(s.minZ + 15, z + 14); pz++) {
                for (int py = y - 14; py <= y + 14; py++) {
                    if (contains(px - x, py - y, pz - z)) {
                        s.set(px, py, pz, block(px, py, pz));
                    } else if (py > y && Math.hypot(px - x, pz - z) <= RADIUS) {
                        s.set(px, py, pz, Decay.AIR);
                    }
                }
            }
        }
    }

    private String block(int px, int py, int pz) {
        if (house != null) {
            String drawn = house.at(px - x - ASIDE + house.size / 2, py - y, pz - z + house.size / 2, 0);
            if (drawn != null) {
                return dry(drawn);
            }
        }
        double roll = Rand.roll(x, px, py, pz);
        double patch = Rand.roll(z, px >> 2, 0, pz >> 2);
        if (py > y + 1) {
            return Decay.AIR;
        }
        if (py == y + 1) {
            boolean covered = house != null && house.at(px - x - ASIDE + house.size / 2, 0, pz - z + house.size / 2, 0) != null;
            String kind = BONES.get((int) (patch * 4.99));
            return covered || roll > 0.2 ? Decay.AIR : roll < 0.05 ? "dead_" + kind + "_coral_block" : roll < 0.12 ? "dead_" + kind + "_coral[waterlogged=false]"
                    : roll < 0.17 ? "dead_" + kind + "_coral_fan[waterlogged=false]" : "dead_bush";
        }
        return py > y - 3 ? patch < 0.2 ? "clay" : patch < 0.36 ? "gravel" : "sand" : roll < 0.3 ? "prismarine" : py < y - 8 ? "deepslate" : "stone";
    }

    /** What once stood in water stands in air. */
    private String dry(String drawn) {
        if (drawn.startsWith(Building.LOOT)) {
            return Building.LOOT + "end/home" + drawn.substring(Skin.nameOf(drawn).length()).replace("waterlogged=true", "waterlogged=false");
        }
        if (drawn.startsWith(Design.LIFE) || drawn.startsWith(Design.SOCKET) || drawn.equals(Drowned.WATER) || drawn.contains("bubble_column") || drawn.contains("grass") || drawn.contains("kelp") || drawn.contains("pickle")) {
            return Decay.AIR;
        }
        String block = skin.block(drawn).replace("waterlogged=true", "waterlogged=false");
        return Drowned.isCoral(block) && !block.startsWith("dead_") ? "dead_" + block : block.contains("bed[") ? Decay.AIR : block;
    }
}
