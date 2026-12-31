package io.github.trentmkelly.abandonedcities.sun;

import io.github.trentmkelly.abandonedcities.mend.Mending;
import io.github.trentmkelly.abandonedcities.worldgen.BlockName;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;

/** A holder for a warm crystal. What it does depends on where it stands, see {@link Suns} and {@link Mending}. */
public final class CrystalSocketBlock extends Block {

    public static final BooleanProperty FILLED = BooleanProperty.create("filled");

    public CrystalSocketBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FILLED, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FILLED);
    }

    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (!stack.is(SunItems.crystal()) || state.getValue(FILLED)) {
            return InteractionResult.TRY_WITH_EMPTY_HAND;
        }
        return level instanceof ServerLevel server ? insert(server, pos, player, stack) : InteractionResult.SUCCESS;
    }

    public static InteractionResult insert(ServerLevel server, BlockPos pos, Player player, ItemStack stack) {
        if (!Suns.accept(server, pos) && !Mending.accept(server, pos)) {
            // It does not hold: either this is only an old piece of metal, or nothing may be repaired in this world
            server.playSound(null, pos, SoundEvents.COPPER_BULB_TURN_OFF, SoundSource.BLOCKS, 1, 0.6F);
            return InteractionResult.SUCCESS_SERVER;
        }
        server.setBlockAndUpdate(pos, BlockName.of("abandonedcities:crystal_socket[filled=true]").state());
        stack.consume(1, player);
        return InteractionResult.SUCCESS;
    }
}
