package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.game.Being;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.EnderMan;
import net.minecraft.world.entity.player.Player;

class Body implements Being {

    /** Something that stands right on the ground does not collide with it. */
    private static final double HAIR = 0.01;

    final LivingEntity entity;

    Body(LivingEntity entity) {
        this.entity = entity;
    }

    static Body of(LivingEntity entity) {
        return entity instanceof ServerPlayer player ? new Carrier(player) : new Body(entity);
    }

    private ServerLevel level() {
        return (ServerLevel) entity.level();
    }

    @Override
    public double x() {
        return entity.getX();
    }

    @Override
    public double y() {
        return entity.getY();
    }

    @Override
    public double z() {
        return entity.getZ();
    }

    @Override
    public boolean isPresent() {
        return !entity.isRemoved() && !entity.isSpectator();
    }

    @Override
    public int[] ground() {
        BlockPos pos = entity.getOnPos();
        return new int[]{pos.getX(), pos.getY(), pos.getZ()};
    }

    @Override
    public boolean isOnGround() {
        return entity.onGround();
    }

    @Override
    public boolean isFlying() {
        return entity instanceof Player player && player.getAbilities().flying;
    }

    @Override
    public boolean fits(double dx, double dy, double dz) {
        return level().noCollision(entity, entity.getBoundingBox().move(dx, dy, dz).deflate(HAIR));
    }

    @Override
    public void moveTo(double x, double y, double z) {
        entity.teleportTo(x, y, z);
    }

    @Override
    public void push(double dx, double dy, double dz) {
        entity.push(dx, dy, dz);
        entity.hurtMarked = true;
    }

    @Override
    public void hurtByLightning(float damage) {
        entity.hurt(level().damageSources().lightningBolt(), damage);
    }

    @Override
    public void ignite(int ticks) {
        entity.igniteForTicks(ticks);
    }

    @Override
    public void calm() {
        if (entity instanceof EnderMan enderman) {
            enderman.setTarget(null);
        }
    }

    @Override
    public void give(Effect effect, int ticks, int level, boolean bubbles) {
        BuiltInRegistries.MOB_EFFECT.getHolder(ResourceLocation.withDefaultNamespace(effect.id))
                .ifPresentOrElse(
                known -> entity.addEffect(new MobEffectInstance(known, ticks, level, false, bubbles)), () -> AbandonedCities.missing("effect", effect.id));
    }
}
