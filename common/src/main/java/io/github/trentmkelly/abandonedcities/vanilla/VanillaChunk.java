package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.Lettering;
import io.github.trentmkelly.abandonedcities.game.RawChunk;
import io.github.trentmkelly.abandonedcities.game.Resident;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.entity.SpawnerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ProtoChunk;
import net.minecraft.world.level.levelgen.Heightmap;

import java.util.EnumSet;

final class VanillaChunk implements RawChunk {

    private final ServerLevel level;
    private final ChunkAccess chunk;
    private final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
    private boolean measured;

    VanillaChunk(ServerLevel level, ChunkAccess chunk) {
        this.level = level;
        this.chunk = chunk;
    }

    @Override
    public int chunkX() {
        return chunk.getPos().x();
    }

    @Override
    public int chunkZ() {
        return chunk.getPos().z();
    }

    @Override
    public int minY() {
        return chunk.getMinY();
    }

    @Override
    public int maxY() {
        return chunk.getMaxY();
    }

    @Override
    public int surface(int x, int z) {
        if (!measured) {
            Heightmap.primeHeightmaps(chunk, EnumSet.of(Heightmap.Types.OCEAN_FLOOR));
            measured = true;
        }
        return chunk.getHeight(Heightmap.Types.OCEAN_FLOOR, x, z) + 1;
    }

    @Override
    public BlockKind at(int x, int y, int z) {
        return VanillaBlock.of(chunk.getBlockState(pos.set(x, y, z)));
    }

    @Override
    public boolean isSolid(int x, int y, int z) {
        return Heightmap.Types.OCEAN_FLOOR.isOpaque().test(chunk.getBlockState(pos.set(x, y, z)));
    }

    @Override
    public void set(int x, int y, int z, BlockKind block) {
        chunk.getSection(chunk.getSectionIndex(y)).setBlockState(x & 15, y & 15, z & 15, VanillaBlock.state(block), false);
    }

    @Override
    public void wakeLater(int x, int y, int z) {
        chunk.markPosForPostProcessing(pos.set(x, y, z));
    }

    @Override
    public void expectMore(int x, int y, int z) {
        CompoundTag note = new CompoundTag();
        note.putInt("x", x);
        note.putInt("y", y);
        note.putInt("z", z);
        note.putString("id", "DUMMY");
        chunk.setBlockEntityNbt(note);
    }

    @Override
    public void forgetMore(int x, int y, int z) {
        chunk.removeBlockEntity(pos.set(x, y, z));
    }

    @Override
    public void announce(int x, int y, int z, BlockKind block) {
        level.updatePOIOnBlockStateChange(new BlockPos(x, y, z), Blocks.AIR.defaultBlockState(), VanillaBlock.state(block));
    }

    @Override
    public void fill(int x, int y, int z, String lootTable, long seed) {
        BlockPos at = new BlockPos(x, y, z);
        BlockState state = chunk.getBlockState(at);
        if (state.getBlock() instanceof EntityBlock entityBlock && entityBlock.newBlockEntity(at, state) instanceof RandomizableContainerBlockEntity container) {
            container.setLootTable(ResourceKey.create(Registries.LOOT_TABLE, CityItems.id(lootTable)), seed);
            chunk.setBlockEntity(container);
        }
    }

    @Override
    public void socket(int x, int y, int z) {
        VanillaGame.get().socket(chunk, new BlockPos(x, y, z));
    }

    @Override
    public void spawner(int x, int y, int z, String kind) {
        BlockPos at = new BlockPos(x, y, z);
        SpawnerBlockEntity spawner = new SpawnerBlockEntity(at, chunk.getBlockState(at));
        spawner.setEntityId(BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.withDefaultNamespace(kind)), RandomSource.create(at.asLong()));
        chunk.setBlockEntity(spawner);
    }

    @Override
    public void add(Resident resident) {
        if (chunk instanceof ProtoChunk proto) {
            proto.addEntity(Tags.of(resident, chunk));
        }
    }

    @Override
    public void add(Lettering lettering) {
        if (chunk instanceof ProtoChunk proto) {
            proto.addEntity(Tags.of(lettering));
        }
    }
}
