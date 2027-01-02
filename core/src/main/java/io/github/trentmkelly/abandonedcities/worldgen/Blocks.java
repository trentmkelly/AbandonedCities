package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.Game;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/** What the game has for the names of blocks, which are written as in commands and without the {@code minecraft:}. */
public final class Blocks {

    /**
     * @param kind   what stands in the world
     * @param wakes  true if it must look at its neighbours before it has its final shape
     */
    record Known(BlockKind kind, boolean wakes) {
    }

    public static final String SOCKET = "abandonedcities:crystal_socket[filled=false]";
    public static final String FILLED_SOCKET = "abandonedcities:crystal_socket[filled=true]";
    private static final String AIR = "air";
    private static final ConcurrentHashMap<String, Known> KNOWN = new ConcurrentHashMap<>();
    private static final ConcurrentHashMap<String, Optional<String>> MOBS = new ConcurrentHashMap<>();

    private Blocks() {
    }

    public static BlockKind of(String name) {
        return known(name).kind;
    }

    static Known known(String name) {
        Known known = KNOWN.get(name);
        return known != null ? known : KNOWN.computeIfAbsent(name, Blocks::find);
    }

    /** From now on this name means this very state, unless it already meant something. */
    static void learn(String name, BlockKind kind) {
        if (!KNOWN.containsKey(name)) {
            KNOWN.put(name, new Known(kind, false));
        }
    }

    /** Whether this version has such a block, or something to put in its place. */
    public static boolean exists(String name) {
        return lookUp(name) != null;
    }

    /** Whether a block with this name has to find its neighbours. */
    public static boolean wakes(String name) {
        return known(name).wakes;
    }

    /** This kind of creature or something like it, or null if this version has neither. */
    public static String mob(String kind) {
        return MOBS.computeIfAbsent(kind, key -> Optional.ofNullable(StandIns.mob(key, Game.INSTANCE::hasMob))).orElse(null);
    }

    /** A block the game does not know is left out: an error here would leave the whole world waiting for this chunk. */
    private static Known find(String name) {
        BlockKind kind = lookUp(name);
        if (kind == null) {
            AbandonedCities.LOG.error("Not a block: {}", name);
            return new Known(Game.INSTANCE.block("minecraft:" + AIR, Map.of(), false), false);
        }
        return new Known(kind, kind.joins() && (!name.contains("[") || name.endsWith("[waterlogged=true]")));
    }

    /** The block itself or something like it, or null if the name means nothing in this version. */
    static BlockKind lookUp(String name) {
        int bracket = name.indexOf('[');
        String id = bracket < 0 ? name : name.substring(0, bracket);
        Map<String, String> properties = new LinkedHashMap<>();
        if (bracket >= 0) {
            if (!name.endsWith("]")) {
                return null;
            }
            for (String pair : name.substring(bracket + 1, name.length() - 1).split(",")) {
                int equals = pair.indexOf('=');
                // The game refuses these too
                if (equals < 0 || properties.put(pair.substring(0, equals).strip(), pair.substring(equals + 1).strip()) != null) {
                    return null;
                }
            }
        }
        if (id.startsWith("minecraft:")) {
            id = id.substring("minecraft:".length());
        }
        BlockKind exact = Game.INSTANCE.block(full(id), properties, false);
        if (exact != null) {
            return exact;
        }
        BlockKind roughly = Game.INSTANCE.block(full(id), properties, true);
        if (roughly != null) {
            AbandonedCities.LOG.warn("This version has no block exactly like {}", name);
            return roughly;
        }
        return StandIns.block(id, properties, one -> Game.INSTANCE.block(full(one.id()), one.properties(), true));
    }

    private static String full(String id) {
        return id.indexOf(':') < 0 ? "minecraft:" + id : id;
    }
}
