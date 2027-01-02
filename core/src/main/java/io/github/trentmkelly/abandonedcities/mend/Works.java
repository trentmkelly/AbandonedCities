package io.github.trentmkelly.abandonedcities.mend;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.builder.BrokenSite;
import io.github.trentmkelly.abandonedcities.builder.BrokenSite.Change;
import io.github.trentmkelly.abandonedcities.builder.BrokenSite.Flight;
import io.github.trentmkelly.abandonedcities.game.Being;
import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.CityBiome;
import io.github.trentmkelly.abandonedcities.game.Game;
import io.github.trentmkelly.abandonedcities.game.Reader;
import io.github.trentmkelly.abandonedcities.game.Sound;
import io.github.trentmkelly.abandonedcities.game.Spark;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.mend.MendState.Mended;
import io.github.trentmkelly.abandonedcities.mend.MendState.Wait;
import io.github.trentmkelly.abandonedcities.worldgen.Blocks;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ThreadLocalRandom;

/**
 * Turns one chunk after the other into what it was before the city broke. What has to change is found out on other threads. Then some of the
 * blocks are seen on their way home, and only when they arrive the chunk really changes. Whatever players changed themselves is left alone.
 */
final class Works {

    /** Ticks between two chunks. */
    private static final int PACE = 2;
    /** The same around the middle, where most of the show is. */
    private static final int SLOW = 5;
    private static final int CLOSE = 72;
    /** Chunks that are looked into ahead of time. */
    private static final int AHEAD = 6;
    /** Ticks until somebody looks again for chunks that were loaded since. */
    private static final int REST = 20;
    /** Blocks that fly, for each chunk. */
    private static final int FLYING = 52;
    /** Somebody who lost the ground below their feet falls slowly for this long, in ticks. */
    private static final int SOFTLY = 300;
    /** Below the void that kills. */
    private static final int LOWEST = -128;
    private static final int[][] SIDES = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    private record ChunkPos(int x, int z) {
    }

    /** What happens to a chunk when these parts are mended. */
    private record Plan(List<Change> changes, List<Flight> flights) {

        static Plan of(BrokenSite site, int x, int z, int before, int after) {
            List<Change> changes = new ArrayList<>();
            site.compare(x, z, before, after, changes::add);
            return new Plan(changes, changes.isEmpty() ? List.of() : site.flights(x, z, before, after, FLYING));
        }
    }

    private static final class Job {

        final int before;
        final int after;
        final CompletableFuture<Plan> plan;
        /** The time at which its blocks arrive, or -1 while they are still where they were. */
        long arrival = -1;
        Swarm swarm;

        Job(int before, int after, CompletableFuture<Plan> plan) {
            this.before = before;
            this.after = after;
            this.plan = plan;
        }
    }

    /** In the order in which it is their turn. */
    private final Map<ChunkPos, Job> jobs = new LinkedHashMap<>();
    private long rest;
    /** Nothing sets out before this time. */
    private long next;

    /** True if any chunk was finished. */
    boolean tick(World world, CityWorld cities, Mended city) {
        BrokenSite site = cities.site(cities.brokenAt(city.x, city.z));
        long now = world.time();
        if (now >= rest) {
            look(world, site, city, now);
        }
        boolean finished = false;
        for (Iterator<Map.Entry<ChunkPos, Job>> all = jobs.entrySet().iterator(); all.hasNext(); ) {
            Map.Entry<ChunkPos, Job> entry = all.next();
            Job job = entry.getValue();
            if (job.arrival < 0 && now >= next && job.plan.isDone()) {
                List<Flight> flights = job.plan.join().flights;
                next = now + (!flights.isEmpty() && Math.hypot((entry.getKey().x << 4) + 8 - site.middle()[0], (entry.getKey().z << 4) + 8 - site.middle()[2]) < CLOSE ? SLOW : PACE);
                job.swarm = Swarm.launch(world, flights);
                job.arrival = now + (job.swarm == null ? 0 : Swarm.TIME);
            }
            if (job.arrival >= 0 && now >= job.arrival) {
                all.remove();
                finished |= finish(world, cities, site, city, entry.getKey(), job);
            } else if (job.swarm != null) {
                job.swarm.tick();
            }
        }
        return finished;
    }

    /** Finds chunks that can be worked on. */
    private void look(World world, BrokenSite site, Mended city, long now) {
        int open = 0;
        for (Job job : jobs.values()) {
            open += job.arrival < 0 ? 1 : 0;
        }
        for (Wait wait : city.waiting) {
            if (open >= AHEAD) {
                return;
            }
            ChunkPos pos = new ChunkPos(wait.x(), wait.z());
            if (!jobs.containsKey(pos) && world.isLoaded(wait.x(), wait.z())) {
                int after = city.parts;
                int before = after & ~wait.missing();
                jobs.put(pos, new Job(before, after, CompletableFuture.supplyAsync(() -> Plan.of(site, wait.x(), wait.z(), before, after), Game.INSTANCE.background())));
                open++;
            }
        }
        if (open < AHEAD) {
            rest = now + REST;
        }
    }

    private boolean finish(World world, CityWorld cities, BrokenSite site, Mended city, ChunkPos pos, Job job) {
        if (job.swarm != null) {
            job.swarm.land();
        }
        if (!world.isLoaded(pos.x, pos.z)) {
            return false;
        }
        for (int i = 0; i < city.waiting.size(); i++) {
            Wait wait = city.waiting.get(i);
            if (wait.x() == pos.x && wait.z() == pos.z) {
                int left = wait.missing() & ~(job.after & ~job.before);
                if (left == 0) {
                    city.waiting.remove(i);
                } else {
                    city.waiting.set(i, new Wait(wait.x(), wait.z(), left));
                }
                break;
            }
        }
        List<? extends Being> bystanders = world.beings(pos.x << 4, LOWEST, pos.z << 4, (pos.x << 4) + 16, BrokenSite.TOP + 64, (pos.z << 4) + 16, false);
        List<double[]> homes = new ArrayList<>();
        for (Being one : bystanders) {
            int[] below = one.ground();
            int[] home = one.isOnGround() ? site.homeOf(below[0], below[1], below[2], job.before, job.after) : null;
            homes.add(home == null ? null : new double[]{one.x() + home[0] - below[0], one.y() + home[1] - below[1], one.z() + home[2] - below[2]});
        }
        List<Change> changes = job.plan.join().changes;
        try {
            change(world, changes);
        } catch (RuntimeException e) {
            AbandonedCities.LOG.error("Could not mend chunk {}, {}", pos.x, pos.z, e);
        }
        world.paint(pos.x, pos.z, (x, y, z, now) -> now == CityBiome.BROKEN && (job.after >> site.partAt(x, z) & 1) != 0 ? CityBiome.MENDED : null);
        for (int i = 0; i < bystanders.size(); i++) {
            rescue(world, cities, site, city, bystanders.get(i), homes.get(i));
        }
        if (!changes.isEmpty()) {
            show(world, changes);
        }
        return true;
    }

    private static void change(World world, List<Change> changes) {
        List<Change> joints = new ArrayList<>();
        for (Change change : changes) {
            BlockKind there = world.at(change.x(), change.y(), change.z());
            BlockKind old = Blocks.of(change.old());
            if (old.isAir() ? !there.isAir() : !there.is(old)) {
                continue;
            }
            if (there.holdsMore() && world.holdsThings(change.x(), change.y(), change.z())) {
                continue;
            }
            world.set(change.x(), change.y(), change.z(), Blocks.of(change.now()), World.How.QUIETLY);
            if (change.loot() != null) {
                world.fill(change.x(), change.y(), change.z(), change.loot(), ThreadLocalRandom.current().nextLong());
            }
            if (Blocks.wakes(change.now())) {
                joints.add(change);
            }
        }
        for (Change joint : joints) {
            world.join(joint.x(), joint.y(), joint.z());
            for (int[] side : SIDES) {
                int x = joint.x() + side[0];
                int z = joint.z() + side[1];
                // The chunk beside this one may have been finished before there was anything here to connect to
                if ((x >> 4 != joint.x() >> 4 || z >> 4 != joint.z() >> 4) && world.isLoaded(x >> 4, z >> 4)
                        && world.at(x, joint.y(), z).is(world.at(joint.x(), joint.y(), joint.z()))) {
                    world.join(x, joint.y(), z);
                }
            }
        }
    }

    /** Whoever stood on a piece goes home with it. Nobody may end up inside a wall, or fall because of this. */
    private void rescue(World world, CityWorld cities, BrokenSite site, Mended city, Being one, double[] home) {
        one.calm();
        if (!one.isPresent()) {
            return;
        }
        if (home != null) {
            ChunkPos there = new ChunkPos((int) Math.floor(home[0]) >> 4, (int) Math.floor(home[2]) >> 4);
            if (!world.isLoaded(there.x, there.z)) {
                home = null;
            } else {
                hurry(world, site, city, there);
            }
        }
        if (home != null || !one.fits(0, 0, 0)) {
            double x = home == null ? one.x() : home[0];
            double y = home == null ? one.y() : home[1];
            double z = home == null ? one.z() : home[2];
            int up = 0;
            while (up < 60 && !one.fits(x - one.x(), y - one.y() + up, z - one.z())) {
                up++;
            }
            one.moveTo(x, up == 0 ? y : Math.floor(y) + up, z);
            world.sound(Sound.ENDERMAN_TELEPORT, x, y, z, 0.7F, 0.6F);
        }
        if (one instanceof Reader && !one.isFlying() && one.fits(0, -2, 0)) {
            one.give(Being.Effect.SLOW_FALLING, SOFTLY, 0, false);
        }
    }

    /** Finishes a chunk right now, because somebody is about to stand in it. */
    private void hurry(World world, BrokenSite site, Mended city, ChunkPos pos) {
        for (Wait wait : List.copyOf(city.waiting)) {
            if (wait.x() == pos.x && wait.z() == pos.z) {
                int before = city.parts & ~wait.missing();
                List<Change> changes = new ArrayList<>();
                site.compare(pos.x, pos.z, before, city.parts, changes::add);
                // It stays in line, and finds nothing left to do except for its biome and the noise
                change(world, changes);
            }
        }
    }

    private static void show(World world, List<Change> changes) {
        Random random = ThreadLocalRandom.current();
        Change one = changes.get(random.nextInt(changes.size()));
        for (int i = 0; i < 8; i++) {
            Change at = changes.get(random.nextInt(changes.size()));
            world.sparks(Spark.REVERSE_PORTAL, at.x() + 0.5, at.y() + 0.5, at.z() + 0.5, 6, 0.6, 0.6, 0.6, 0.04);
        }
        world.sound(Sound.AMETHYST_RESONATE, one.x(), one.y(), one.z(), 4, 0.5F + random.nextFloat() * 0.7F);
        world.sound(Sound.END_PORTAL_FRAME_FILL, one.x(), one.y(), one.z(), 2.5F, 0.5F + random.nextFloat() * 0.3F);
    }
}
