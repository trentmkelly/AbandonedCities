package io.github.trentmkelly.abandonedcities.mend;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.builder.BrokenSite;
import io.github.trentmkelly.abandonedcities.builder.BrokenSite.Change;
import io.github.trentmkelly.abandonedcities.builder.BrokenSite.Flight;
import io.github.trentmkelly.abandonedcities.mend.MendState.Mended;
import io.github.trentmkelly.abandonedcities.mend.MendState.Wait;
import io.github.trentmkelly.abandonedcities.worldgen.BlockName;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.util.Util;
import net.minecraft.world.Container;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enderman;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;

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
    /** Changes blocks without asking their neighbours what they think of it, since there are thousands. */
    private static final int QUIETLY = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS;
    /** Somebody who lost the ground below their feet falls slowly for this long, in ticks. */
    private static final int SOFTLY = 300;
    private static final int[][] SIDES = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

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
    boolean tick(ServerLevel level, CityWorld cities, Mended city) {
        BrokenSite site = cities.site(cities.brokenAt(city.x, city.z));
        long now = level.getGameTime();
        if (now >= rest) {
            look(level, site, city, now);
        }
        boolean finished = false;
        for (Iterator<Map.Entry<ChunkPos, Job>> all = jobs.entrySet().iterator(); all.hasNext(); ) {
            Map.Entry<ChunkPos, Job> entry = all.next();
            Job job = entry.getValue();
            if (job.arrival < 0 && now >= next && job.plan.isDone()) {
                List<Flight> flights = job.plan.join().flights;
                next = now + (!flights.isEmpty() && Math.hypot(entry.getKey().getMiddleBlockX() - site.middle()[0], entry.getKey().getMiddleBlockZ() - site.middle()[2]) < CLOSE ? SLOW : PACE);
                job.swarm = Swarm.launch(level, flights);
                job.arrival = now + (job.swarm == null ? 0 : Swarm.TIME);
            }
            if (job.arrival >= 0 && now >= job.arrival) {
                all.remove();
                finished |= finish(level, cities, site, city, entry.getKey(), job);
            } else if (job.swarm != null) {
                job.swarm.tick();
            }
        }
        return finished;
    }

    /** Finds chunks that can be worked on. */
    private void look(ServerLevel level, BrokenSite site, Mended city, long now) {
        int open = 0;
        for (Job job : jobs.values()) {
            open += job.arrival < 0 ? 1 : 0;
        }
        for (Wait wait : city.waiting) {
            if (open >= AHEAD) {
                return;
            }
            ChunkPos pos = new ChunkPos(wait.x(), wait.z());
            if (!jobs.containsKey(pos) && level.getChunkSource().getChunkNow(wait.x(), wait.z()) != null) {
                int after = city.parts;
                int before = after & ~wait.missing();
                jobs.put(pos, new Job(before, after, CompletableFuture.supplyAsync(() -> Plan.of(site, wait.x(), wait.z(), before, after), Util.backgroundExecutor())));
                open++;
            }
        }
        if (open < AHEAD) {
            rest = now + REST;
        }
    }

    private boolean finish(ServerLevel level, CityWorld cities, BrokenSite site, Mended city, ChunkPos pos, Job job) {
        if (job.swarm != null) {
            job.swarm.land();
        }
        LevelChunk chunk = level.getChunkSource().getChunkNow(pos.x(), pos.z());
        if (chunk == null) {
            return false;
        }
        for (int i = 0; i < city.waiting.size(); i++) {
            Wait wait = city.waiting.get(i);
            if (wait.x() == pos.x() && wait.z() == pos.z()) {
                int left = wait.missing() & ~(job.after & ~job.before);
                if (left == 0) {
                    city.waiting.remove(i);
                } else {
                    city.waiting.set(i, new Wait(wait.x(), wait.z(), left));
                }
                break;
            }
        }
        List<LivingEntity> bystanders = level.getEntitiesOfClass(LivingEntity.class, new AABB(pos.getMinBlockX(), level.getMinY(), pos.getMinBlockZ(), pos.getMaxBlockX() + 1, level.getMaxY(), pos.getMaxBlockZ() + 1));
        List<Vec3> homes = new ArrayList<>();
        for (LivingEntity one : bystanders) {
            BlockPos below = one.getOnPos();
            int[] home = one.onGround() ? site.homeOf(below.getX(), below.getY(), below.getZ(), job.before, job.after) : null;
            homes.add(home == null ? null : one.position().add(home[0] - below.getX(), home[1] - below.getY(), home[2] - below.getZ()));
        }
        try {
            change(level, chunk, job.plan.join().changes);
        } catch (RuntimeException e) {
            AbandonedCities.LOG.error("Could not mend chunk {}", pos, e);
        }
        chunk.fillBiomes((x, y, z) -> {
            Holder<Biome> biome = chunk.getBiome(x, y, z);
            return (job.after >> site.partAt(x, z) & 1) != 0 ? cities.mended(biome) : biome;
        });
        chunk.markUnsaved();
        level.getChunkSource().chunkMap.resendBiomesForChunks(List.of(chunk));
        for (int i = 0; i < bystanders.size(); i++) {
            rescue(level, cities, site, city, bystanders.get(i), homes.get(i));
        }
        if (!job.plan.join().changes.isEmpty()) {
            show(level, job.plan.join().changes, level.getRandom());
        }
        return true;
    }

    private static void change(ServerLevel level, LevelChunk chunk, List<Change> changes) {
        List<BlockPos> joints = new ArrayList<>();
        for (Change change : changes) {
            BlockPos pos = new BlockPos(change.x(), change.y(), change.z());
            BlockState there = chunk.getBlockState(pos);
            BlockState old = BlockName.of(change.old()).state();
            if (old.isAir() ? !there.isAir() : !there.is(old.getBlock())) {
                continue;
            }
            if (there.hasBlockEntity() && level.getBlockEntity(pos) instanceof Container container && !container.isEmpty()) {
                continue;
            }
            BlockName now = BlockName.of(change.now());
            level.setBlock(pos, now.state(), QUIETLY);
            if (change.loot() != null && level.getBlockEntity(pos) instanceof RandomizableContainerBlockEntity chest) {
                chest.setLootTable(ResourceKey.create(Registries.LOOT_TABLE, Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, change.loot())), level.getRandom().nextLong());
            }
            if (now.connects()) {
                joints.add(pos);
            }
        }
        for (BlockPos pos : joints) {
            join(level, pos);
            for (int[] side : SIDES) {
                BlockPos beside = pos.offset(side[0], 0, side[1]);
                // The chunk beside this one may have been finished before there was anything here to connect to
                if ((beside.getX() >> 4 != pos.getX() >> 4 || beside.getZ() >> 4 != pos.getZ() >> 4) && level.getChunkSource().getChunkNow(beside.getX() >> 4, beside.getZ() >> 4) != null
                        && level.getBlockState(beside).is(level.getBlockState(pos).getBlock())) {
                    join(level, beside);
                }
            }
        }
    }

    private static void join(ServerLevel level, BlockPos pos) {
        BlockState state = level.getBlockState(pos);
        BlockState joined = Block.updateFromNeighbourShapes(state, level, pos);
        if (joined != state && joined.is(state.getBlock())) {
            level.setBlock(pos, joined, QUIETLY);
        }
    }

    /** Whoever stood on a piece goes home with it. Nobody may end up inside a wall, or fall because of this. */
    private void rescue(ServerLevel level, CityWorld cities, BrokenSite site, Mended city, LivingEntity one, Vec3 home) {
        if (one instanceof Enderman enderman) {
            enderman.setTarget(null);
        }
        if (one.isRemoved() || one.isSpectator()) {
            return;
        }
        if (home != null) {
            ChunkPos there = ChunkPos.containing(BlockPos.containing(home));
            if (level.getChunkSource().getChunkNow(there.x(), there.z()) == null) {
                home = null;
            } else {
                hurry(level, cities, site, city, there);
            }
        }
        Vec3 at = home != null ? home : one.position();
        if (home != null || !level.noCollision(one, one.getBoundingBox().deflate(0.01))) {
            AABB box = one.getBoundingBox().move(at.subtract(one.position())).deflate(0.01);
            int up = 0;
            while (up < 60 && !level.noCollision(one, box.move(0, up, 0))) {
                up++;
            }
            one.teleportTo(at.x, Math.floor(at.y) + up + (up == 0 ? at.y - Math.floor(at.y) : 0), at.z);
            level.playSound(null, one.blockPosition(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.BLOCKS, 0.7F, 0.6F);
        }
        if (one instanceof ServerPlayer player && !player.getAbilities().flying && level.noCollision(player, player.getBoundingBox().move(0, -2, 0))) {
            player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, SOFTLY, 0, false, false));
        }
    }

    /** Finishes a chunk right now, because somebody is about to stand in it. */
    private void hurry(ServerLevel level, CityWorld cities, BrokenSite site, Mended city, ChunkPos pos) {
        LevelChunk chunk = level.getChunkSource().getChunkNow(pos.x(), pos.z());
        for (Wait wait : List.copyOf(city.waiting)) {
            if (chunk != null && wait.x() == pos.x() && wait.z() == pos.z()) {
                int before = city.parts & ~wait.missing();
                List<Change> changes = new ArrayList<>();
                site.compare(pos.x(), pos.z(), before, city.parts, changes::add);
                // It stays in line, and finds nothing left to do except for its biome and the noise
                change(level, chunk, changes);
            }
        }
    }

    private static void show(ServerLevel level, List<Change> changes, RandomSource random) {
        Change one = changes.get(random.nextInt(changes.size()));
        for (int i = 0; i < 8; i++) {
            Change at = changes.get(random.nextInt(changes.size()));
            level.sendParticles(ParticleTypes.REVERSE_PORTAL, true, true, at.x() + 0.5, at.y() + 0.5, at.z() + 0.5, 6, 0.6, 0.6, 0.6, 0.04);
        }
        level.playSound(null, one.x(), one.y(), one.z(), SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.BLOCKS, 4, 0.5F + random.nextFloat() * 0.7F);
        level.playSound(null, one.x(), one.y(), one.z(), SoundEvents.END_PORTAL_FRAME_FILL, SoundSource.BLOCKS, 2.5F, 0.5F + random.nextFloat() * 0.3F);
    }
}
