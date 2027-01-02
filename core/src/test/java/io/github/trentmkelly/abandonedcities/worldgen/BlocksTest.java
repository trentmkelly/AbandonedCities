package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.OldGame;
import io.github.trentmkelly.abandonedcities.game.BlockKind;
import org.junit.jupiter.api.Test;

import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class BlocksTest {

    private static void means(String name, String block, Map<String, String> properties) {
        BlockKind found = Blocks.lookUp(name);
        assertEquals(new OldGame.Kind(block, properties), found, name);
    }

    @Test
    void knownBlocksAreTakenAsTheyAre() {
        means("stone", "stone", Map.of());
        means("minecraft:birch_log[axis=x]", "birch_log", Map.of("axis", "x"));
    }

    @Test
    void newBlocksGetStandIns() {
        means("pale_oak_log[axis=x]", "birch_log", Map.of("axis", "x"));
        means("waxed_oxidized_lightning_rod[facing=up]", "lightning_rod", Map.of("facing", "up"));
        // Renamed properties
        means("leaf_litter[facing=east,segment_amount=3]", "pink_petals", Map.of("facing", "east", "flower_amount", "3"));
    }

    @Test
    void standInsMayHaveStandIns() {
        means("waxed_exposed_copper_chain[axis=y,waterlogged=false]", "chain", Map.of("axis", "y", "waterlogged", "false"));
        means("oak_shelf[facing=east]", "bookshelf", Map.of());
    }

    @Test
    void nonsenseIsNotABlock() {
        for (String name : new String[]{"no_such_thing", "stone[", "birch_log[axis]", "birch_log[axis=x,axis=y]"}) {
            assertNull(Blocks.lookUp(name), name);
        }
        // Better a hole in a wall than a world that never loads
        assertTrue(Blocks.of("no_such_thing").isAir());
    }

    @Test
    void onlyUnfinishedFencesWake() {
        assertTrue(Blocks.wakes("oak_fence"));
        assertTrue(Blocks.wakes("oak_fence[waterlogged=true]"));
        assertFalse(Blocks.wakes("oak_fence[north=true]"));
        assertFalse(Blocks.wakes("stone"));
    }

    @Test
    void creaturesGetStandInsToo() {
        assertEquals("villager", Blocks.mob("villager"));
        assertEquals("allay", Blocks.mob("copper_golem"));
        assertNull(Blocks.mob("dragonfly"));
    }
}
