package io.github.trentmkelly.abandonedcities.sun;

import io.github.trentmkelly.abandonedcities.game.Sound;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.mend.Mending;
import io.github.trentmkelly.abandonedcities.worldgen.Blocks;

/** Holders for warm crystals. What they do depends on where they stand, see {@link Suns} and {@link Mending}. */
public final class Sockets {

    private Sockets() {
    }

    /** Somebody holds a crystal against an empty socket. True if it stays there, so that they have one less. */
    public static boolean insert(World world, int x, int y, int z) {
        if (!Suns.accept(world, x, y, z) && !Mending.accept(world, x, y, z)) {
            // It does not hold: either this is only an old piece of metal, or nothing may be repaired in this world
            world.sound(Sound.COPPER_BULB_OFF, x + 0.5, y + 0.5, z + 0.5, 1, 0.6F);
            return false;
        }
        world.set(x, y, z, Blocks.of(Blocks.FILLED_SOCKET), World.How.NORMALLY);
        return true;
    }
}
