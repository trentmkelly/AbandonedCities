package io.github.trentmkelly.abandonedcities;

import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.Game;

import java.nio.file.Path;
import java.util.Arrays;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.concurrent.Executor;

/** A game with only a few blocks, none of them new. */
public final class OldGame implements Game {

    /** The properties that each block has. */
    private static final Map<String, Set<String>> BLOCKS = Map.of("air", Set.of(), "stone", Set.of(), "birch_log", Set.of("axis"), "chain", Set.of("axis", "waterlogged"),
            "pink_petals", Set.of("facing", "flower_amount"), "lightning_rod", Set.of("facing"), "bookshelf", Set.of(), "oak_fence", Set.of("north", "waterlogged"));

    public record Kind(String name, Map<String, String> properties) implements BlockKind {

        @Override
        public boolean is(BlockKind other) {
            return name.equals(other.name());
        }

        @Override
        public boolean isAir() {
            return name.equals("air");
        }

        @Override
        public boolean isWater() {
            return false;
        }

        @Override
        public boolean joins() {
            return name.endsWith("fence");
        }

        @Override
        public boolean bubbles() {
            return false;
        }

        @Override
        public boolean isSought() {
            return false;
        }

        @Override
        public boolean holdsMore() {
            return false;
        }
    }

    @Override
    public String name() {
        return "Test";
    }

    @Override
    public Path configFolder() {
        throw new UnsupportedOperationException();
    }

    @Override
    public Executor background() {
        return Runnable::run;
    }

    @Override
    public BlockKind block(String id, Map<String, String> properties, boolean lenient) {
        String name = id.replace("minecraft:", "");
        Set<String> known = BLOCKS.get(name);
        if (known == null || !lenient && !known.containsAll(properties.keySet())) {
            return null;
        }
        Map<String, String> kept = new TreeMap<>(properties);
        kept.keySet().retainAll(known);
        return new Kind(name, kept);
    }

    @Override
    public boolean hasMob(String kind) {
        return kind.equals("allay") || kind.equals("villager");
    }

    @Override
    public int[] mapColours() {
        int[] colours = new int[256];
        Arrays.fill(colours, -1);
        colours[4] = 0xFF0000;
        colours[200] = 0x0000FF;
        return colours;
    }
}
