package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.game.Being;
import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.CityBiome;
import io.github.trentmkelly.abandonedcities.game.Memory;
import io.github.trentmkelly.abandonedcities.game.Phantoms;
import io.github.trentmkelly.abandonedcities.game.RawChunk;
import io.github.trentmkelly.abandonedcities.game.Sound;
import io.github.trentmkelly.abandonedcities.game.Spark;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Container;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.saveddata.maps.MapId;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.phys.AABB;

import java.nio.file.Path;
import java.util.List;
import java.util.Map;

/** A thin coat around a dimension. Cheap to make, so nobody has to keep one. */
public record ServerWorld(ServerLevel level) implements World {

    private static final int QUIETLY = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS;

    public static ServerWorld of(ServerLevel level) {
        return new ServerWorld(level);
    }

    public RawChunk raw(ChunkAccess chunk) {
        return new VanillaChunk(level, chunk);
    }

    @Override
    public long seed() {
        return level.getSeed();
    }

    @Override
    public Realm realm() {
        return Cities.realm(level);
    }

    @Override
    public Path folder() {
        return level.getServer().getWorldPath(LevelResource.ROOT);
    }

    @Override
    public int setting(Rule rule) {
        return CityRules.read(level.getGameRules(), rule);
    }

    @Override
    public CityWorld cities() {
        return Cities.of(level);
    }

    @Override
    public long time() {
        return level.getGameTime();
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends Memory> T recall(Memory.Kind<T> kind) {
        return (T) SavedMemory.of(level, kind).memory;
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends Memory> T recallIfAny(Memory.Kind<T> kind) {
        SavedMemory saved = SavedMemory.ifAny(level, kind);
        return saved == null ? null : (T) saved.memory;
    }

    // ---- Blocks

    private LevelChunk chunk(int chunkX, int chunkZ) {
        return level.getChunkSource().getChunkNow(chunkX, chunkZ);
    }

    @Override
    public boolean isLoaded(int chunkX, int chunkZ) {
        return chunk(chunkX, chunkZ) != null;
    }

    @Override
    public boolean isMoving(int x, int z) {
        return level.isPositionEntityTicking(new BlockPos(x, 0, z));
    }

    @Override
    public BlockKind at(int x, int y, int z) {
        return VanillaBlock.of(level.getBlockState(new BlockPos(x, y, z)));
    }

    @Override
    public boolean isReplaceable(int x, int y, int z) {
        return level.getBlockState(new BlockPos(x, y, z)).canBeReplaced();
    }

    @Override
    public void set(int x, int y, int z, BlockKind block, How how) {
        level.setBlock(new BlockPos(x, y, z), VanillaBlock.state(block), how == How.QUIETLY ? QUIETLY : Block.UPDATE_ALL);
    }

    @Override
    public boolean holdsThings(int x, int y, int z) {
        BlockEntity entity = level.getBlockEntity(new BlockPos(x, y, z));
        // Asking those that nobody opened yet whether they are empty would fill them
        return entity instanceof Container container && !(entity instanceof RandomizableContainerBlockEntity chest && chest.getLootTable() != null) && !container.isEmpty();
    }

    @Override
    public void fill(int x, int y, int z, String lootTable, long seed) {
        if (level.getBlockEntity(new BlockPos(x, y, z)) instanceof RandomizableContainerBlockEntity container) {
            container.setLootTable(ResourceKey.create(Registries.LOOT_TABLE, CityItems.id(lootTable)), seed);
        }
    }

    @Override
    public void join(int x, int y, int z) {
        BlockPos pos = new BlockPos(x, y, z);
        BlockState state = level.getBlockState(pos);
        BlockState joined = Block.updateFromNeighbourShapes(state, level, pos);
        if (joined != state && joined.is(state.getBlock())) {
            level.setBlock(pos, joined, QUIETLY);
        }
    }

    @Override
    public boolean ripen(int x, int y, int z) {
        BlockPos pos = new BlockPos(x, y, z);
        if (!(level.getBlockState(pos).getBlock() instanceof CropBlock crop)) {
            return false;
        }
        level.setBlock(pos, crop.getStateForAge(crop.getMaxAge()), Block.UPDATE_CLIENTS);
        return true;
    }

    @Override
    public void paint(int chunkX, int chunkZ, Painter painter) {
        LevelChunk chunk = chunk(chunkX, chunkZ);
        Map<CityBiome, Holder<Biome>> ours = Cities.find(level).biomes();
        chunk.fillBiomesFromNoise((quartX, quartY, quartZ, climate) -> {
            Holder<Biome> old = chunk.getNoiseBiome(quartX, quartY, quartZ);
            CityBiome now = painter.at(QuartPos.toBlock(quartX), QuartPos.toBlock(quartY), QuartPos.toBlock(quartZ),
                    ours.keySet().stream().filter(one -> ours.get(one).equals(old)).findFirst().orElse(null));
            return now == null ? old : ours.get(now);
        }, level.getChunkSource().randomState().sampler());
        chunk.setUnsaved(true);
        level.getChunkSource().chunkMap.resendBiomesForChunks(List.of(chunk));
    }

    // ---- Whoever is there

    @Override
    public List<? extends Being> players() {
        return level.players().stream().map(Carrier::new).toList();
    }

    @Override
    public List<? extends Being> beings(double minX, double minY, double minZ, double maxX, double maxY, double maxZ, boolean monsters) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(minX, minY, minZ, maxX, maxY, maxZ), one -> !monsters || one instanceof Monster).stream().map(Body::of).toList();
    }

    static void send(List<? extends Being> who, Packet<?> packet) {
        who.forEach(one -> ((Carrier) one).player.connection.send(packet));
    }

    // ---- Things to see and hear

    @Override
    public void sound(Sound sound, double x, double y, double z, float volume, float pitch) {
        BuiltInRegistries.SOUND_EVENT.getHolder(ResourceLocation.withDefaultNamespace(sound.id)).ifPresentOrElse(
                known -> level.playSound(null, x, y, z, known, SoundSource.BLOCKS, volume, pitch), () -> AbandonedCities.missing("sound", sound.id));
    }

    @Override
    public void sparks(Spark spark, double x, double y, double z, int count, double spreadX, double spreadY, double spreadZ, double speed) {
        if (BuiltInRegistries.PARTICLE_TYPE.get(ResourceLocation.withDefaultNamespace(spark.id)) instanceof ParticleOptions particle) {
            show(particle, x, y, z, count, spreadX, spreadY, spreadZ, speed);
        } else {
            AbandonedCities.missing("simple particle", spark.id);
        }
    }

    /** Unlike the game's own way to send them to everybody, this does not leave out those who are far away. */
    private void show(ParticleOptions particle, double x, double y, double z, int count, double spreadX, double spreadY, double spreadZ, double speed) {
        level.players().forEach(player -> level.sendParticles(player, particle, true, x, y, z, count, spreadX, spreadY, spreadZ, speed));
    }

    /** They are always white in this version. */
    @Override
    public void glow(double x, double y, double z, int colour) {
        show(ParticleTypes.FLASH, x, y, z, 1, 0, 0, 0, 0);
    }

    @Override
    public void lightning(double x, double y, double z) {
        LightningBolt bolt = EntityType.LIGHTNING_BOLT.create(level);
        if (bolt != null) {
            bolt.moveTo(x, y, z);
            bolt.setVisualOnly(true);
            level.addFreshEntity(bolt);
        }
    }

    @Override
    public void drop(int x, int y, int z) {
        BlockPos pos = new BlockPos(x, y, z);
        FallingBlockEntity falling = FallingBlockEntity.fall(level, pos, level.getBlockState(pos));
        falling.setHurtsEntities(0.5F, 12);
        falling.disableDrop();
    }

    @Override
    public void pretend(List<? extends Being> who, int x, int y, int z, BlockKind block) {
        BlockPos pos = new BlockPos(x, y, z);
        send(who, new ClientboundBlockUpdatePacket(pos, block == null ? level.getBlockState(pos) : VanillaBlock.state(block)));
    }

    @Override
    public Phantoms phantoms(List<? extends Being> who, List<Phantoms.Path> paths, int ticks) {
        return new Displays(level, who, paths, ticks);
    }

    @Override
    public void popCrystal(int x, int y, int z) {
        Block.popResource(level, new BlockPos(x, y, z), new ItemStack(CityItems.crystal()));
    }

    // ---- Maps

    @Override
    public boolean hasMap(int number) {
        return level.getMapData(new MapId(number)) != null;
    }

    @Override
    public boolean isMapOfHere(int number) {
        MapItemSavedData map = level.getMapData(new MapId(number));
        return map != null && map.dimension == level.dimension();
    }

    @Override
    public int newMapNumber() {
        return level.getFreeMapId().id();
    }

    /** Goes through the save format, because the game itself only makes maps that line up with its own grid. */
    @Override
    public void printMap(int number, CityMap.Sheet sheet, byte[] picture) {
        CompoundTag tag = new CompoundTag();
        tag.putString("dimension", level.dimension().location().toString());
        tag.putInt("xCenter", sheet.centreX());
        tag.putInt("zCenter", sheet.centreZ());
        tag.putByte("scale", (byte) sheet.scale());
        tag.putByteArray("colors", picture);
        tag.put("banners", new ListTag());
        tag.put("frames", new ListTag());
        tag.putBoolean("trackingPosition", true);
        // Whoever is far away sees at the edge which way to go
        tag.putBoolean("unlimitedTracking", true);
        // Keeps the game from drawing the land over it
        tag.putBoolean("locked", true);
        MapItemSavedData map = MapItemSavedData.load(tag, level.registryAccess());
        map.setDirty();
        level.setMapData(new MapId(number), map);
    }

    // ---- For the exam

    @Override
    public void keepLoaded(int chunkX, int chunkZ, boolean loaded) {
        level.setChunkForced(chunkX, chunkZ, loaded);
    }

    @Override
    public boolean hasLoot(String table) {
        return level.getServer().reloadableRegistries().getLootTable(ResourceKey.create(Registries.LOOT_TABLE, CityItems.id(table))) != LootTable.EMPTY;
    }

    @Override
    public void stopServer() {
        level.getServer().halt(false);
    }
}
