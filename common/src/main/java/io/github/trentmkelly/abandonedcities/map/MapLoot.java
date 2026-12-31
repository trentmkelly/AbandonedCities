package io.github.trentmkelly.abandonedcities.map;

import net.minecraft.resources.Identifier;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.entries.EmptyLootItem;
import net.minecraft.world.level.storage.loot.entries.LootItem;

import java.util.Map;
import java.util.Optional;

import static java.util.Map.entry;

/** Regional maps in chests of the game itself. Those in cities are in the loot tables of cities. */
public final class MapLoot {

    /** Chance of a map in percent, for each kind of chest. */
    private static final Map<String, Integer> CHANCES = Map.ofEntries(
            entry("village/village_cartographer", 40), entry("shipwreck_map", 35), entry("stronghold_library", 35),
            entry("abandoned_camp_common_chest", 20), entry("abandoned_camp_secret_chest", 30), entry("pillager_outpost", 25),
            entry("woodland_mansion", 20), entry("simple_dungeon", 12), entry("abandoned_mineshaft", 10), entry("igloo_chest", 15),
            entry("desert_pyramid", 10), entry("jungle_temple", 15), entry("underwater_ruin_big", 10), entry("stronghold_corridor", 10),
            entry("stronghold_crossing", 10), entry("ruined_portal", 8), entry("village/village_plains_house", 6),
            entry("village/village_desert_house", 6), entry("village/village_savanna_house", 6), entry("village/village_snowy_house", 6),
            entry("village/village_taiga_house", 6),
            // Where a map is first picked up decides what it shows, so these are maps of the Nether
            entry("nether_bridge", 12), entry("bastion_other", 12), entry("bastion_bridge", 15), entry("bastion_treasure", 20));

    private MapLoot() {
    }

    public static int chance(Identifier table) {
        String path = table.getPath();
        return table.getNamespace().equals("minecraft") && path.startsWith("chests/") ? CHANCES.getOrDefault(path.substring("chests/".length()), 0) : 0;
    }

    /** What to add to a loot table, if anything. */
    public static Optional<LootPool.Builder> extra(Identifier table) {
        int chance = chance(table);
        return chance == 0 ? Optional.empty() : Optional.of(LootPool.lootPool()
                .add(LootItem.lootTableItem(CityItems.regionMap()).setWeight(chance))
                .add(EmptyLootItem.emptyItem().setWeight(100 - chance)));
    }
}
