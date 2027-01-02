package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.Game;
import io.github.trentmkelly.abandonedcities.game.RawChunk;
import io.github.trentmkelly.abandonedcities.map.OpenSheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.Street;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Util;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.MapDecorations;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.material.MapColor;

import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.Executor;

/** Minecraft 26.4. Loaders say who they are, and may replace whatever works differently for them. */
public abstract class VanillaGame implements Game {

    public static VanillaGame get() {
        return (VanillaGame) Game.INSTANCE;
    }

    @Override
    public Executor background() {
        return Util.backgroundExecutor();
    }

    @Override
    public BlockKind block(String id, Map<String, String> properties, boolean lenient) {
        Identifier key = Identifier.tryParse(id);
        Block block = key == null ? null : BuiltInRegistries.BLOCK.getOptional(key).orElse(null);
        if (block == null) {
            return null;
        }
        BlockState state = block.defaultBlockState();
        for (Map.Entry<String, String> wanted : properties.entrySet()) {
            Property<?> property = block.getStateDefinition().getProperty(wanted.getKey());
            BlockState changed = property == null ? null : with(state, property, wanted.getValue());
            if (changed == null && !lenient) {
                return null;
            }
            state = changed == null ? state : changed;
        }
        return VanillaBlock.of(state);
    }

    private static <T extends Comparable<T>> BlockState with(BlockState state, Property<T> property, String value) {
        Optional<T> known = property.getValue(value);
        return known.map(one -> state.setValue(property, one)).orElse(null);
    }

    @Override
    public boolean hasMob(String kind) {
        return BuiltInRegistries.ENTITY_TYPE.containsKey(Identifier.withDefaultNamespace(kind));
    }

    @Override
    public int[] mapColours() {
        int[] colours = new int[256];
        Arrays.fill(colours, -1);
        for (int id = 1; id < 64; id++) {
            MapColor colour = MapColor.byId(id);
            for (MapColor.Brightness brightness : colour == MapColor.NONE ? new MapColor.Brightness[0] : MapColor.Brightness.values()) {
                colours[colour.getPackedId(brightness) & 255] = colour.calculateARGBColor(brightness) & 0xFFFFFF;
            }
        }
        return colours;
    }

    // ---- What loaders may replace

    /** Where the cities of a dimension are kept. Returning null opts it out entirely. */
    protected Cities.Keeper keeper(ServerLevel level, RandomState random) {
        return (Cities.Keeper) (Object) random;
    }

    protected ChunkGenerator generator(ServerLevel level) {
        return level.getChunkSource().getGenerator();
    }

    protected int setting(ServerLevel level, Rule rule) {
        return CityRules.read(level.getGameRules(), rule);
    }

    /** See {@link RawChunk#socket}. */
    protected void socket(ChunkAccess chunk, BlockPos pos) {
    }

    protected ItemStack crystal() {
        return new ItemStack(CityItems.crystal());
    }

    protected OpenSheet sheet(ItemStack stack) {
        return stack.get(CityItems.OPEN_SHEET);
    }

    protected void sheet(ItemStack stack, OpenSheet sheet) {
        stack.set(CityItems.OPEN_SHEET, sheet);
    }

    protected void mark(ItemStack stack, CityMap map, CityMap.Sheet sheet) {
        List<CityMap.Place> places = map.placesOn(sheet);
        List<Street.Vec> spots = map.iconsOn(sheet);
        Map<String, MapDecorations.Entry> icons = new LinkedHashMap<>();
        for (int i = 0; i < places.size(); i++) {
            // Icons are upside down unless turned around
            icons.put("place" + i, new MapDecorations.Entry(CityItems.icon(places.get(i).id()), spots.get(i).x(), spots.get(i).z(), 180));
        }
        stack.set(DataComponents.MAP_DECORATIONS, new MapDecorations(icons));
    }
}
