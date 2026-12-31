package io.github.trentmkelly.abandonedcities.sun;

import io.github.trentmkelly.abandonedcities.builder.HiddenSite;
import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.worldgen.BlockName;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ColorParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.level.block.AmethystClusterBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

import java.util.List;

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
    /** Seen from the other end of the city. */
    private static final ParticleOptions GLOW = ColorParticleOption.create(ParticleTypes.FLASH, 0xFFFFC870);
    private static final List<Block> FLOWERS = List.of(Blocks.TORCHFLOWER, Blocks.ORANGE_TULIP, Blocks.AZURE_BLUET, Blocks.ALLIUM);

    private Surges() {
    }

    static void tick(ServerLevel level, HiddenCity city, HiddenSite site, int left) {
        RandomSource random = level.getRandom();
        List<ServerPlayer> players = level.players().stream().filter(player -> player.getY() < Suns.TOP && Math.hypot(player.getX() - city.x(), player.getZ() - city.z()) < HiddenCity.REACH).toList();
        if (left > SLAM) {
            build(level, city, site, left, players, random);
        } else if (left == SLAM) {
            slam(level, city, site, players, random);
        } else {
            ring(level, city, (SLAM - left) * 3);
        }
        if (left == 1) {
            reject(level, site.socket(HiddenSite.DISTRICTS));
        }
    }

    private static void build(ServerLevel level, HiddenCity city, HiddenSite site, int left, List<ServerPlayer> players, RandomSource random) {
        int passed = LASTS - left;
        if (passed % 20 == 0) {
            for (ServerPlayer player : players) {
                for (Holder<MobEffect> effect : List.of(MobEffects.REGENERATION, MobEffects.STRENGTH, MobEffects.SPEED, MobEffects.HASTE)) {
                    player.addEffect(new MobEffectInstance(effect, LASTS, 1));
                }
            }
            sound(level, city, SoundEvents.BEACON_AMBIENT, 0.6F + 1.4F * passed / LASTS);
        }
        int pace = 8 + 4 * (left / 100);
        if (left % pace == 0) {
            boolean turned = left / pace % 2 == 0;
            show(level, city, site, players, turned);
            sound(level, city, turned ? SoundEvents.COPPER_TRAPDOOR_OPEN : SoundEvents.COPPER_TRAPDOOR_CLOSE, 0.5F);
        }
        ring(level, city, passed % RINGS * RING_SPEED);
        level.sendParticles(ParticleTypes.END_ROD, true, true, city.x(), HiddenSite.SUN, city.z(), 6, 9, 9, 9, 0.3);
        if (random.nextInt(4 + left / 25) == 0) {
            double angle = random.nextDouble() * Math.PI * 2;
            double distance = 20 + random.nextDouble() * random.nextDouble() * 150;
            int x = city.x() + (int) (Math.cos(angle) * distance);
            int z = city.z() + (int) (Math.sin(angle) * distance);
            // Some of it comes for whoever did this
            if (!players.isEmpty() && random.nextInt(3) == 0) {
                ServerPlayer player = players.get(random.nextInt(players.size()));
                x = player.getBlockX() + random.nextInt(25) - 12;
                z = player.getBlockZ() + random.nextInt(25) - 12;
            }
            strike(level, city, floor(level, x, z), random);
            for (int i = 0; i < 4; i++) {
                loosen(level, x + random.nextInt(17) - 8, z + random.nextInt(17) - 8);
            }
        }
    }

    private static void slam(ServerLevel level, HiddenCity city, HiddenSite site, List<ServerPlayer> players, RandomSource random) {
        show(level, city, site, players, false);
        sound(level, city, SoundEvents.IRON_DOOR_CLOSE, 0.5F);
        sound(level, city, SoundEvents.GENERIC_EXPLODE.value(), 0.5F);
        level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, true, true, city.x(), HiddenSite.SUN, city.z(), 12, 10, 10, 10, 0);
        level.sendParticles(ParticleTypes.GUST_EMITTER_LARGE, true, true, city.x(), HiddenSite.SUN, city.z(), 8, 12, 6, 12, 0);
        for (int i = 0; i < SPIKES; i++) {
            double angle = Math.PI * 2 * (i + random.nextDouble() * 0.6) / SPIKES;
            double distance = 36 + random.nextDouble() * 16;
            spike(level, floor(level, city.x() + (int) (Math.cos(angle) * distance), city.z() + (int) (Math.sin(angle) * distance)), random);
        }
        for (LivingEntity entity : level.getEntitiesOfClass(LivingEntity.class, new AABB(city.x() - 80, Suns.BOTTOM, city.z() - 80, city.x() + 80, Suns.TOP, city.z() + 80))) {
            double dx = entity.getX() - city.x();
            double dz = entity.getZ() - city.z();
            double far = Math.max(1, Math.hypot(dx, dz));
            entity.push(dx / far * 1.4, 0.5, dz / far * 1.4);
            entity.syncVelocity = true;
        }
    }

    /**
     * The shutters flap for whoever watches: open ones fall shut, and closed ones fly open. They do not in the world, so nothing can go wrong
     * if the game stops halfway.
     */
    private static void show(ServerLevel level, HiddenCity city, HiddenSite site, List<ServerPlayer> players, boolean turned) {
        if (players.isEmpty()) {
            return;
        }
        BlockPos middle = new BlockPos(city.x(), HiddenSite.SUN, city.z());
        for (BlockPos pos : BlockPos.betweenClosed(middle.offset(-SHUTTERS, -SHUTTERS, -SHUTTERS), middle.offset(SHUTTERS, SHUTTERS, SHUTTERS))) {
            if (site.shutter(pos.getX(), pos.getY(), pos.getZ()) >= 0 && level.isLoaded(pos)) {
                BlockState state = level.getBlockState(pos);
                BlockState other = state.canBeReplaced() ? Blocks.CUT_COPPER.waxed().oxidized().defaultBlockState() : Blocks.AIR.defaultBlockState();
                ClientboundBlockUpdatePacket packet = new ClientboundBlockUpdatePacket(pos.immutable(), turned ? other : state);
                players.forEach(player -> player.connection.send(packet));
            }
        }
    }

    /** One of the rings that run outwards from the sun. */
    private static void ring(ServerLevel level, HiddenCity city, int radius) {
        if (radius < 14) {
            return;
        }
        int points = 16 + radius / 4;
        for (int i = 0; i < points; i++) {
            double angle = Math.PI * 2 * i / points;
            spark(level, GLOW, city.x() + 0.5 + Math.cos(angle) * radius, HiddenSite.SUN, city.z() + 0.5 + Math.sin(angle) * radius);
        }
    }

    /** Hurts whoever stands too close, but sets nothing on fire. People built these houses out of wood and moss. */
    private static void strike(ServerLevel level, HiddenCity city, BlockPos pos, RandomSource random) {
        LightningBolt bolt = level.isLoaded(pos) ? EntityTypes.LIGHTNING_BOLT.create(level, EntitySpawnReason.EVENT) : null;
        if (bolt == null) {
            return;
        }
        bolt.snapTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5);
        bolt.setVisualOnly(true);
        level.addFreshEntity(bolt);
        for (LivingEntity victim : level.getEntitiesOfClass(LivingEntity.class, new AABB(pos).inflate(CLOSE))) {
            victim.hurtServer(level, level.damageSources().lightningBolt(), BOLT);
        }
        int steps = 48;
        for (int i = 6; i <= steps; i++) {
            double t = (double) i / steps;
            spark(level, i % 6 == 0 ? GLOW : ParticleTypes.END_ROD, city.x() + 0.5 + (pos.getX() - city.x()) * t, HiddenSite.SUN + (pos.getY() - HiddenSite.SUN) * t, city.z() + 0.5 + (pos.getZ() - city.z()) * t);
        }
        grow(level, pos, random);
    }

    private static void spark(ServerLevel level, ParticleOptions particle, double x, double y, double z) {
        level.sendParticles(particle, true, true, x, y, z, 1, 0, 0, 0, 0);
    }

    /** Ripe corn and flowers where it struck. */
    private static void grow(ServerLevel level, BlockPos middle, RandomSource random) {
        for (BlockPos pos : BlockPos.betweenClosed(middle.offset(-5, -2, -5), middle.offset(5, 2, 5))) {
            if (!level.isLoaded(pos)) {
                continue;
            }
            BlockState state = level.getBlockState(pos);
            if (state.getBlock() instanceof CropBlock crop) {
                level.setBlock(pos, crop.getStateForAge(crop.getMaxAge()), Block.UPDATE_CLIENTS);
            } else if (state.isAir() && random.nextInt(4) == 0) {
                BlockState below = level.getBlockState(pos.below());
                if (below.is(Blocks.GRASS_BLOCK) || below.is(Blocks.MOSS_BLOCK)) {
                    level.setBlockAndUpdate(pos, FLOWERS.get(random.nextInt(FLOWERS.size())).defaultBlockState());
                }
            }
        }
    }

    /** Shakes the point off a stalactite, if one hangs here. */
    private static void loosen(ServerLevel level, int x, int z) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(x, Suns.TOP, z);
        // Where nothing moves, it would hang in the air
        if (!level.isPositionEntityTicking(pos)) {
            return;
        }
        while (pos.getY() > HiddenSite.SUN) {
            BlockState state = level.getBlockState(pos);
            if (state.is(Blocks.POINTED_DRIPSTONE) && level.getBlockState(pos.below()).canBeReplaced()) {
                FallingBlockEntity falling = FallingBlockEntity.fall(level, pos.immutable(), state);
                falling.setHurtsEntities(0.5F, 12);
                falling.disableDrop();
                return;
            }
            pos.move(0, -1, 0);
        }
    }

    /** Whoever built this had good reasons to close the seventh socket. */
    private static void reject(ServerLevel level, int[] socket) {
        if (socket != null) {
            BlockPos pos = new BlockPos(socket[0], socket[1], socket[2]);
            BlockState state = level.getBlockState(pos);
            if (state == BlockName.of("abandonedcities:crystal_socket[filled=true]").state()) {
                level.setBlockAndUpdate(pos, BlockName.of("abandonedcities:crystal_socket[filled=false]").state());
                Block.popResource(level, pos.above(), Platform.INSTANCE.warmCrystal());
            }
        }
    }

    /** The first free place above the ground of the cavern. */
    private static BlockPos floor(ServerLevel level, int x, int z) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(x, Suns.BOTTOM, z);
        int free = 0;
        while (pos.getY() < Suns.TOP && free < 4) {
            free = level.getBlockState(pos.move(0, 1, 0)).canBeReplaced() ? free + 1 : 0;
        }
        return pos.below(3).immutable();
    }

    private static void spike(ServerLevel level, BlockPos foot, RandomSource random) {
        double leanX = random.nextDouble() - 0.5;
        double leanZ = random.nextDouble() - 0.5;
        int tall = 7 + random.nextInt(9);
        for (int up = -1; up <= tall; up++) {
            double wide = 1.9 * (1 - (double) up / tall) + 0.4;
            for (int dx = -2; dx <= 2; dx++) {
                for (int dz = -2; dz <= 2; dz++) {
                    BlockPos pos = foot.offset((int) Math.round(dx + leanX * up), up, (int) Math.round(dz + leanZ * up));
                    if (Math.hypot(dx, dz) <= wide && level.isLoaded(pos) && level.getBlockState(pos).canBeReplaced()) {
                        level.setBlockAndUpdate(pos, (random.nextInt(4) == 0 ? Blocks.BUDDING_AMETHYST : Blocks.AMETHYST_BLOCK).defaultBlockState());
                    }
                }
            }
        }
        BlockPos tip = foot.offset((int) Math.round(leanX * tall), tall + 1, (int) Math.round(leanZ * tall));
        if (level.isLoaded(tip) && level.getBlockState(tip).canBeReplaced()) {
            level.setBlockAndUpdate(tip, Blocks.AMETHYST_CLUSTER.defaultBlockState().setValue(AmethystClusterBlock.FACING, Direction.UP));
        }
    }

    private static void sound(ServerLevel level, HiddenCity city, SoundEvent sound, float pitch) {
        level.playSound(null, city.x(), HiddenSite.SUN, city.z(), sound, SoundSource.BLOCKS, 12, pitch);
    }
}
