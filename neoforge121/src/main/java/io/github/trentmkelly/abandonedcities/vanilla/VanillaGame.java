package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.Game;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.SharedConstants;
import net.minecraft.Util;
import net.minecraft.util.FastColor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.fml.loading.FMLPaths;

import java.nio.file.Path;
import java.util.Arrays;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.Executor;

/** Minecraft 1.21.1 with NeoForge. */
public final class VanillaGame implements Game {

    @Override
    public String name() {
        return "NeoForge " + SharedConstants.getCurrentVersion().getName();
    }

    @Override
    public Path configFolder() {
        return FMLPaths.CONFIGDIR.get();
    }

    @Override
    public Executor background() {
        return Util.backgroundExecutor();
    }

    @Override
    public BlockKind block(String id, Map<String, String> properties, boolean lenient) {
        ResourceLocation key = ResourceLocation.tryParse(id);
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
        return BuiltInRegistries.ENTITY_TYPE.containsKey(ResourceLocation.withDefaultNamespace(kind));
    }

    @Override
    public int[] mapColours() {
        int[] colours = new int[256];
        Arrays.fill(colours, -1);
        for (int id = 1; id < 64; id++) {
            MapColor colour = MapColor.byId(id);
            for (MapColor.Brightness brightness : colour == MapColor.NONE ? new MapColor.Brightness[0] : MapColor.Brightness.values()) {
                colours[colour.getPackedId(brightness) & 255] = FastColor.ABGR32.fromArgb32(colour.calculateRGBColor(brightness)) & 0xFFFFFF;
            }
        }
        return colours;
    }
}
