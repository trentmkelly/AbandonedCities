package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.game.BlockKind;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.ai.village.poi.PoiTypes;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockState;

import java.util.concurrent.ConcurrentHashMap;

/** There is only one of these for each state. */
final class VanillaBlock implements BlockKind {

    private static final ConcurrentHashMap<BlockState, VanillaBlock> ALL = new ConcurrentHashMap<>();

    final BlockState state;
    private final String name;
    private final boolean sought;

    private VanillaBlock(BlockState state) {
        this.state = state;
        this.name = BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath();
        this.sought = PoiTypes.hasPoi(state);
    }

    static VanillaBlock of(BlockState state) {
        VanillaBlock known = ALL.get(state);
        return known != null ? known : ALL.computeIfAbsent(state, VanillaBlock::new);
    }

    static BlockState state(BlockKind kind) {
        return ((VanillaBlock) kind).state;
    }

    @Override
    public String name() {
        return name;
    }

    @Override
    public boolean is(BlockKind other) {
        return state.is(state(other).getBlock());
    }

    @Override
    public boolean isAir() {
        return state.isAir();
    }

    @Override
    public boolean isWater() {
        return state.is(Blocks.WATER);
    }

    @Override
    public boolean joins() {
        return state.getBlock() instanceof CrossCollisionBlock || state.getBlock() instanceof WallBlock;
    }

    @Override
    public boolean bubbles() {
        return state.is(Blocks.MAGMA_BLOCK) || state.is(Blocks.SOUL_SAND);
    }

    @Override
    public boolean isSought() {
        return sought;
    }

    @Override
    public boolean holdsMore() {
        return state.hasBlockEntity();
    }
}
