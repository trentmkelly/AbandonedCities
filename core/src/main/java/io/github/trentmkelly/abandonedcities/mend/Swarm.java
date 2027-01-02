package io.github.trentmkelly.abandonedcities.mend;

import io.github.trentmkelly.abandonedcities.builder.BrokenSite.Flight;
import io.github.trentmkelly.abandonedcities.game.Being;
import io.github.trentmkelly.abandonedcities.game.Phantoms;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.worldgen.Blocks;

import java.util.List;

/** Blocks on their way home. Only those who are near ever hear of them; the world itself does not know them. */
final class Swarm {

    /** Ticks they take. */
    static final int TIME = 44;
    /** Clients have to know a thing before they can be told that it moves. */
    private static final int DELAY = 2;
    private static final double NEAR = 224;

    private final Phantoms blocks;
    private int age;

    private Swarm(Phantoms blocks) {
        this.blocks = blocks;
    }

    /** Null if there is nothing to see, or nobody who could. */
    static Swarm launch(World world, List<Flight> flights) {
        if (flights.isEmpty()) {
            return null;
        }
        Flight first = flights.get(0);
        List<? extends Being> watching = world.players().stream()
                .filter(player -> Math.hypot(Math.hypot(player.x() - first.x(), player.z() - first.z()), player.y() - first.y()) < NEAR).toList();
        if (watching.isEmpty()) {
            return null;
        }
        return new Swarm(world.phantoms(watching, flights.stream().map(flight -> new Phantoms.Path(flight.fromX(), flight.fromY(), flight.fromZ(),
                flight.x(), flight.y(), flight.z(), Blocks.of(flight.block()))).toList(), TIME - DELAY));
    }

    void tick() {
        if (++age == DELAY) {
            blocks.go();
        }
    }

    void land() {
        blocks.vanish();
    }
}
