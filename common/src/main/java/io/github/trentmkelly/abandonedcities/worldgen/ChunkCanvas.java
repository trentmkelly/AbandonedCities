package io.github.trentmkelly.abandonedcities.worldgen;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.builder.Canvas;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.DoubleTag;
import net.minecraft.nbt.FloatTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ProtoChunk;
import net.minecraft.world.level.levelgen.Heightmap;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.DoubleFunction;

/** Writes straight into a chunk that has terrain but no light, features or heightmaps yet. */
final class ChunkCanvas implements Canvas {

    /** A parsed block, and whether it must look at its neighbours before it has its final shape. */
    private record Entry(BlockState state, boolean connects) {
    }

    private static final ConcurrentHashMap<String, Entry> STATES = new ConcurrentHashMap<>();

    private final ChunkAccess chunk;
    private final long seed;
    private final int minX;
    private final int minZ;
    private final int[] surface = new int[256];
    private final String[] top = new String[256];
    /** Where blocks stand that hold more than their state. */
    private final Set<BlockPos> special = new HashSet<>();
    private final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();

    ChunkCanvas(ChunkAccess chunk, long seed) {
        this.chunk = chunk;
        this.seed = seed;
        this.minX = chunk.getPos().getMinBlockX();
        this.minZ = chunk.getPos().getMinBlockZ();
        Heightmap.primeHeightmaps(chunk, EnumSet.of(Heightmap.Types.OCEAN_FLOOR));
        for (int i = 0; i < 256; i++) {
            int x = i % 16;
            int z = i / 16;
            surface[i] = chunk.getHeight(Heightmap.Types.OCEAN_FLOOR, minX + x, minZ + z) + 1;
            BlockState ground = chunk.getBlockState(pos.set(minX + x, surface[i] - 1, minZ + z));
            top[i] = BuiltInRegistries.BLOCK.getKey(ground.getBlock()).getPath();
            if (!STATES.containsKey(top[i])) {
                STATES.put(top[i], new Entry(ground, false));
            }
        }
    }

    @Override
    public int minX() {
        return minX;
    }

    @Override
    public int minZ() {
        return minZ;
    }

    @Override
    public int surface(int x, int z) {
        return surface[(x & 15) + (z & 15) * 16];
    }

    @Override
    public String topBlock(int x, int z) {
        return top[(x & 15) + (z & 15) * 16];
    }

    @Override
    public boolean isSolid(int x, int y, int z) {
        return isInside(x, y, z) && Heightmap.Types.OCEAN_FLOOR.isOpaque().test(chunk.getBlockState(pos.set(x, y, z)));
    }

    @Override
    public void set(int x, int y, int z, String block) {
        if (isInside(x, y, z)) {
            Entry entry = STATES.get(block);
            if (entry == null) {
                entry = STATES.computeIfAbsent(block, ChunkCanvas::parse);
            }
            chunk.getSection(chunk.getSectionIndex(y)).setBlockState(x & 15, y & 15, z & 15, entry.state, false);
            if (entry.connects) {
                chunk.markPosForPostProcessing(pos.set(x, y, z));
            }
            if (!special.isEmpty() && special.remove(pos.set(x, y, z))) {
                chunk.removeBlockEntity(pos);
            }
            if (entry.state.hasBlockEntity()) {
                register(new BlockPos(x, y, z));
            }
        }
    }

    /** Leaves a note for the game to create what belongs to this block, such as a banner's cloth, once the chunk is loaded. */
    private void register(BlockPos at) {
        CompoundTag note = new CompoundTag();
        note.putInt("x", at.getX());
        note.putInt("y", at.getY());
        note.putInt("z", at.getZ());
        note.putString("id", "DUMMY");
        chunk.setBlockEntityNbt(note);
        special.add(at);
    }

    @Override
    public void container(int x, int y, int z, String block, String loot) {
        if (!isInside(x, y, z)) {
            return;
        }
        set(x, y, z, block);
        BlockState state = STATES.get(block).state;
        if (state.getBlock() instanceof EntityBlock entityBlock
                && entityBlock.newBlockEntity(new BlockPos(x, y, z), state) instanceof RandomizableContainerBlockEntity container) {
            container.setLootTable(ResourceKey.create(Registries.LOOT_TABLE, Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, loot)),
                    Rand.at(seed, "loot" + y, x, z).nextLong());
            chunk.setBlockEntity(container);
        }
    }

    /** A text display: letters that need no block to hang on and can be read from the road. */
    @Override
    public void text(double x, double y, double z, int side, double scale, int colour, String text) {
        if (!(chunk instanceof ProtoChunk proto) || !isInside((int) Math.floor(x), (int) Math.floor(y), (int) Math.floor(z))) {
            return;
        }
        CompoundTag display = new CompoundTag();
        display.putString("id", "minecraft:text_display");
        display.put("Pos", floats(DoubleTag::valueOf, x, y, z));
        display.put("Rotation", floats(value -> FloatTag.valueOf((float) value), side * 90 - 180, 0));
        CompoundTag content = new CompoundTag();
        content.putString("text", text);
        content.putString("color", "#%06x".formatted(colour));
        content.putBoolean("bold", true);
        display.put("text", content);
        display.putInt("line_width", 1000);
        display.putInt("background", 0);
        display.putFloat("view_range", 2);
        CompoundTag shape = new CompoundTag();
        shape.put("translation", floats(value -> FloatTag.valueOf((float) value), 0, 0, 0));
        shape.put("left_rotation", floats(value -> FloatTag.valueOf((float) value), 0, 0, 0, 1));
        shape.put("scale", floats(value -> FloatTag.valueOf((float) value), scale, scale, scale));
        shape.put("right_rotation", floats(value -> FloatTag.valueOf((float) value), 0, 0, 0, 1));
        display.put("transformation", shape);
        proto.addEntity(display);
    }

    private static ListTag floats(DoubleFunction<Tag> kind, double... values) {
        ListTag list = new ListTag();
        for (double value : values) {
            list.add(kind.apply(value));
        }
        return list;
    }

    private boolean isInside(int x, int y, int z) {
        return x >> 4 == minX >> 4 && z >> 4 == minZ >> 4 && y >= chunk.getMinY() && y <= chunk.getMaxY();
    }

    /** A block the game does not know is left out: an error here would leave the whole world waiting for this chunk. */
    private static Entry parse(String block) {
        try {
            BlockState state = BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK, "minecraft:" + block, false).blockState();
            boolean shaped = state.getBlock() instanceof CrossCollisionBlock || state.getBlock() instanceof WallBlock;
            return new Entry(state, shaped && !block.contains("["));
        } catch (CommandSyntaxException e) {
            AbandonedCities.LOG.error("Not a block: {}", block, e);
            return new Entry(Blocks.AIR.defaultBlockState(), false);
        }
    }
}
