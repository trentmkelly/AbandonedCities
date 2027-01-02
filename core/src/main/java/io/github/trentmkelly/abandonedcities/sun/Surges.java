package io.github.trentmkelly.abandonedcities.sun;

import io.github.trentmkelly.abandonedcities.builder.HiddenSite;
import io.github.trentmkelly.abandonedcities.game.Being;
import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.Sound;
import io.github.trentmkelly.abandonedcities.game.Spark;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.worldgen.Blocks;

import java.util.List;
import java.util.Random;
import java.util.concurrent.ThreadLocalRandom;

/**
 * What a sun does when it gets more than it can hold: it flickers, strikes, shakes the ceiling and makes everything grow, faster and faster.
 * Then its shutters slam, and it gives back what it was given. This is what happened to the others, only smaller.
 */
final class Surges {

    /** Ticks from the moment the crystal goes in until it comes back out. */
    static final int LASTS = 20 * 45;
    /** So many ticks before the end, the shutters slam. */
    private static final int SLAM = 60;
    /** Damage of a bolt, for whoever stands closer than {@link #CLOSE}. */
    private static final float BOLT = 7;
    private static final int CLOSE = 3;
    private static final int SPIKES = 14;
    /** The shutters of the sun are not further from its middle than this. */
    private static final int SHUTTERS = 13;
    /** Ticks between two rings of light, and how far each of them moves in a tick. */
    private static final int RINGS = 100;
    private static final int RING_SPEED = 2;
    /** Colour of its light. */
    private static final int GLOW = 0xFFC870;
    private static final List<String> FLOWERS = List.of("torchflower", "orange_tulip", "azure_bluet", "allium");

    private Surges() {
    }

    static void tick(World world, HiddenCity city, HiddenSite site, int left) {
        Random random = ThreadLocalRandom.current();
        List<? extends Being> players = world.players().stream().filter(player -> player.y() < Suns.TOP && Math.hypot(player.x() - city.x(), player.z() - city.z()) < HiddenCity.REACH).toList();
        if (left > SLAM) {
            build(world, city, site, left, players, random);
        } else if (left == SLAM) {
            slam(world, city, site, players, random);
        } else {
            ring(world, city, (SLAM - left) * 3);
        }
        if (left == 1) {
            reject(world, site.socket(HiddenSite.DISTRICTS));
        }
    }

    private static void build(World world, HiddenCity city, HiddenSite site, int left, List<? extends Being> players, Random random) {
        int passed = LASTS - left;
        if (passed % 20 == 0) {
            for (Being player : players) {
                for (Being.Effect effect : List.of(Being.Effect.REGENERATION, Being.Effect.STRENGTH, Being.Effect.SPEED, Being.Effect.HASTE)) {
                    player.give(effect, LASTS, 1, true);
                }
            }
            sound(world, city, Sound.BEACON_AMBIENT, 0.6F + 1.4F * passed / LASTS);
        }
        int pace = 8 + 4 * (left / 100);
        if (left % pace == 0) {
            boolean turned = left / pace % 2 == 0;
            show(world, city, site, players, turned);
            sound(world, city, turned ? Sound.COPPER_TRAPDOOR_OPEN : Sound.COPPER_TRAPDOOR_CLOSE, 0.5F);
        }
        ring(world, city, passed % RINGS * RING_SPEED);
        world.sparks(Spark.END_ROD, city.x(), HiddenSite.SUN, city.z(), 6, 9, 9, 9, 0.3);
        if (random.nextInt(4 + left / 25) == 0) {
            double angle = random.nextDouble() * Math.PI * 2;
            double distance = 20 + random.nextDouble() * random.nextDouble() * 150;
            int x = city.x() + (int) (Math.cos(angle) * distance);
            int z = city.z() + (int) (Math.sin(angle) * distance);
            // Some of it comes for whoever did this
            if (!players.isEmpty() && random.nextInt(3) == 0) {
                Being player = players.get(random.nextInt(players.size()));
                x = (int) Math.floor(player.x()) + random.nextInt(25) - 12;
                z = (int) Math.floor(player.z()) + random.nextInt(25) - 12;
            }
            strike(world, city, x, floor(world, x, z), z, random);
            for (int i = 0; i < 4; i++) {
                loosen(world, x + random.nextInt(17) - 8, z + random.nextInt(17) - 8);
            }
        }
    }

    private static void slam(World world, HiddenCity city, HiddenSite site, List<? extends Being> players, Random random) {
        show(world, city, site, players, false);
        sound(world, city, Sound.IRON_DOOR_CLOSE, 0.5F);
        sound(world, city, Sound.EXPLODE, 0.5F);
        world.sparks(Spark.EXPLOSION, city.x(), HiddenSite.SUN, city.z(), 12, 10, 10, 10, 0);
        world.sparks(Spark.GUST, city.x(), HiddenSite.SUN, city.z(), 8, 12, 6, 12, 0);
        for (int i = 0; i < SPIKES; i++) {
            double angle = Math.PI * 2 * (i + random.nextDouble() * 0.6) / SPIKES;
            double distance = 36 + random.nextDouble() * 16;
            int x = city.x() + (int) (Math.cos(angle) * distance);
            int z = city.z() + (int) (Math.sin(angle) * distance);
            spike(world, x, floor(world, x, z), z, random);
        }
        for (Being being : world.beings(city.x() - 80, Suns.BOTTOM, city.z() - 80, city.x() + 80, Suns.TOP, city.z() + 80, false)) {
            double dx = being.x() - city.x();
            double dz = being.z() - city.z();
            double far = Math.max(1, Math.hypot(dx, dz));
            being.push(dx / far * 1.4, 0.5, dz / far * 1.4);
        }
    }

    /**
     * The shutters flap for whoever watches: open ones fall shut, and closed ones fly open. They do not in the world, so nothing can go wrong
     * if the game stops halfway.
     */
    private static void show(World world, HiddenCity city, HiddenSite site, List<? extends Being> players, boolean turned) {
        if (players.isEmpty()) {
            return;
        }
        BlockKind shut = Blocks.of("waxed_oxidized_cut_copper");
        BlockKind open = Blocks.of("air");
        for (int x = city.x() - SHUTTERS; x <= city.x() + SHUTTERS; x++) {
            for (int z = city.z() - SHUTTERS; z <= city.z() + SHUTTERS; z++) {
                if (!isLoaded(world, x, z)) {
                    continue;
                }
                for (int y = HiddenSite.SUN - SHUTTERS; y <= HiddenSite.SUN + SHUTTERS; y++) {
                    if (site.shutter(x, y, z) >= 0) {
                        world.pretend(players, x, y, z, !turned ? null : world.isReplaceable(x, y, z) ? shut : open);
                    }
                }
            }
        }
    }

    /** One of the rings that run outwards from the sun. */
    private static void ring(World world, HiddenCity city, int radius) {
        if (radius < 14) {
            return;
        }
        int points = 16 + radius / 4;
        for (int i = 0; i < points; i++) {
            double angle = Math.PI * 2 * i / points;
            world.glow(city.x() + 0.5 + Math.cos(angle) * radius, HiddenSite.SUN, city.z() + 0.5 + Math.sin(angle) * radius, GLOW);
        }
    }

    /** Hurts whoever stands too close, but sets nothing on fire. People built these houses out of wood and moss. */
    private static void strike(World world, HiddenCity city, int x, int y, int z, Random random) {
        if (!isLoaded(world, x, z)) {
            return;
        }
        world.lightning(x + 0.5, y, z + 0.5);
        for (Being victim : world.beings(x - CLOSE, y - CLOSE, z - CLOSE, x + 1 + CLOSE, y + 1 + CLOSE, z + 1 + CLOSE, false)) {
            victim.hurtByLightning(BOLT);
        }
        int steps = 48;
        for (int i = 6; i <= steps; i++) {
            double t = (double) i / steps;
            double atX = city.x() + 0.5 + (x - city.x()) * t;
            double atY = HiddenSite.SUN + (y - HiddenSite.SUN) * t;
            double atZ = city.z() + 0.5 + (z - city.z()) * t;
            if (i % 6 == 0) {
                world.glow(atX, atY, atZ, GLOW);
            } else {
                world.sparks(Spark.END_ROD, atX, atY, atZ, 1, 0, 0, 0, 0);
            }
        }
        grow(world, x, y, z, random);
    }

    /** Ripe corn and flowers where it struck. */
    private static void grow(World world, int middleX, int middleY, int middleZ, Random random) {
        for (int x = middleX - 5; x <= middleX + 5; x++) {
            for (int z = middleZ - 5; z <= middleZ + 5; z++) {
                if (!isLoaded(world, x, z)) {
                    continue;
                }
                for (int y = middleY - 2; y <= middleY + 2; y++) {
                    if (!world.ripen(x, y, z) && world.at(x, y, z).isAir() && random.nextInt(4) == 0) {
                        String below = world.at(x, y - 1, z).name();
                        if (below.equals("grass_block") || below.equals("moss_block")) {
                            world.set(x, y, z, Blocks.of(FLOWERS.get(random.nextInt(FLOWERS.size()))), World.How.NORMALLY);
                        }
                    }
                }
            }
        }
    }

    /** Shakes the point off a stalactite, if one hangs here. */
    private static void loosen(World world, int x, int z) {
        // Where nothing moves, it would hang in the air
        if (!world.isMoving(x, z)) {
            return;
        }
        for (int y = Suns.TOP; y > HiddenSite.SUN; y--) {
            if (world.at(x, y, z).name().equals("pointed_dripstone") && world.isReplaceable(x, y - 1, z)) {
                world.drop(x, y, z);
                return;
            }
        }
    }

    /** Whoever built this had good reasons to close the seventh socket. */
    private static void reject(World world, int[] socket) {
        if (socket != null && world.at(socket[0], socket[1], socket[2]).equals(Blocks.of(Blocks.FILLED_SOCKET))) {
            world.set(socket[0], socket[1], socket[2], Blocks.of(Blocks.SOCKET), World.How.NORMALLY);
            world.popCrystal(socket[0], socket[1] + 1, socket[2]);
        }
    }

    /** The first free place above the ground of the cavern. */
    private static int floor(World world, int x, int z) {
        int y = Suns.BOTTOM;
        int free = 0;
        while (y < Suns.TOP && free < 4) {
            free = world.isReplaceable(x, ++y, z) ? free + 1 : 0;
        }
        return y - 3;
    }

    private static void spike(World world, int footX, int footY, int footZ, Random random) {
        double leanX = random.nextDouble() - 0.5;
        double leanZ = random.nextDouble() - 0.5;
        int tall = 7 + random.nextInt(9);
        for (int up = -1; up <= tall; up++) {
            double wide = 1.9 * (1 - (double) up / tall) + 0.4;
            for (int dx = -2; dx <= 2; dx++) {
                for (int dz = -2; dz <= 2; dz++) {
                    int x = footX + (int) Math.round(dx + leanX * up);
                    int z = footZ + (int) Math.round(dz + leanZ * up);
                    if (Math.hypot(dx, dz) <= wide && isLoaded(world, x, z) && world.isReplaceable(x, footY + up, z)) {
                        world.set(x, footY + up, z, Blocks.of(random.nextInt(4) == 0 ? "budding_amethyst" : "amethyst_block"), World.How.NORMALLY);
                    }
                }
            }
        }
        int tipX = footX + (int) Math.round(leanX * tall);
        int tipZ = footZ + (int) Math.round(leanZ * tall);
        if (isLoaded(world, tipX, tipZ) && world.isReplaceable(tipX, footY + tall + 1, tipZ)) {
            world.set(tipX, footY + tall + 1, tipZ, Blocks.of("amethyst_cluster[facing=up]"), World.How.NORMALLY);
        }
    }

    private static boolean isLoaded(World world, int x, int z) {
        return world.isLoaded(x >> 4, z >> 4);
    }

    private static void sound(World world, HiddenCity city, Sound sound, float pitch) {
        world.sound(sound, city.x(), HiddenSite.SUN, city.z(), 12, pitch);
    }
}
