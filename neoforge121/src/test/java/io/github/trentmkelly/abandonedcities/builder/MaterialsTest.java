package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.platform.Platform;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.registries.BuiltInRegistries;
import org.junit.jupiter.api.Test;

import java.util.HashSet;
import java.util.List;
import java.util.TreeSet;

import static org.junit.jupiter.api.Assertions.assertTrue;

class MaterialsTest {
    /** Ask the target game's own block parser, bypassing BlockName's fallback to air. */
    @Test
    void allDesignsAndPalettesFit1211() {
        var states = new HashSet<String>();
        for (String folder : List.of("", "nether/", "deep/", "hidden/", "end/")) {
            var folders = folder.isEmpty() ? List.of("", "town/", "outpost/") : List.of(folder);
            var names = new HashSet<String>();
            for (var group : Design.in(folders).values()) {
                for (var design : group) {
                    for (int turns = 0; turns < 4; turns++) names.addAll(design.names(turns));
                }
            }
            names.removeIf(s -> s.startsWith(Design.LIFE) || s.startsWith(Design.SOCKET) || s.startsWith(Building.LOOT));
            for (var palette : Palette.in(folder).values()) {
                for (var pair : palette.walls()) {
                    var skin = new Skin(palette, pair);
                    for (String name : names) states.add(skin.block(name));
                }
                palette.towers().forEach(states::addAll);
                palette.imports().forEach(states::addAll);
            }
            Palette.wornIn(folder).forEach((name, replacements) -> {
                states.add(name);
                states.addAll(replacements);
            });
        }
        var errors = new TreeSet<String>();
        for (String state : states) {
            String mapped = Platform.INSTANCE.block(state);
            try {
                BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK.asLookup(), mapped, false);
            } catch (com.mojang.brigadier.exceptions.CommandSyntaxException e) {
                errors.add(state + " -> " + mapped + " (" + e.getMessage() + ")");
            }
        }
        System.out.println("Checked " + states.size() + " distinct block states");
        assertTrue(errors.isEmpty(), () -> String.join("\n", errors));
    }
}
