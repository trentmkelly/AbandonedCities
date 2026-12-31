package io.github.trentmkelly.abandonedcities.worldgen;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.ai.village.poi.PoiTypes;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockState;

import java.util.concurrent.ConcurrentHashMap;

/**
 * What the game has for the name of a block, as cities are built from them.
 *
 * @param connects  true if it must look at its neighbours before it has its final shape
 * @param bubbles   true if water above it turns into a column of bubbles
 * @param sought    true if villagers look for it, such as beds and workplaces
 */
public record BlockName(BlockState state, boolean connects, boolean bubbles, boolean sought) {

    private static final ConcurrentHashMap<String, BlockName> KNOWN = new ConcurrentHashMap<>();

    private BlockName(BlockState state, boolean connects) {
        this(state, connects, state.is(Blocks.MAGMA_BLOCK) || state.is(Blocks.SOUL_SAND), PoiTypes.hasPoi(state));
    }

    public static BlockName of(String name) {
        BlockName known = KNOWN.get(name);
        return known != null ? known : KNOWN.computeIfAbsent(name, BlockName::parse);
    }

    /** From now on this name means this very state, unless it already meant something. */
    static void learn(String name, BlockState state) {
        if (!KNOWN.containsKey(name)) {
            KNOWN.put(name, new BlockName(state, false));
        }
    }

    /** A block the game does not know is left out: an error here would leave the whole world waiting for this chunk. */
    private static BlockName parse(String block) {
        try {
            block = Platform.INSTANCE.block(block);
            BlockState state = BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK, block.indexOf(':') < 0 ? "minecraft:" + block : block, false).blockState();
            boolean shaped = state.getBlock() instanceof CrossCollisionBlock || state.getBlock() instanceof WallBlock;
            return new BlockName(state, shaped && (!block.contains("[") || block.endsWith("[waterlogged=true]")));
        } catch (CommandSyntaxException e) {
            AbandonedCities.LOG.error("Not a block: {}", block, e);
            return new BlockName(Blocks.AIR.defaultBlockState(), false);
        }
    }
}
