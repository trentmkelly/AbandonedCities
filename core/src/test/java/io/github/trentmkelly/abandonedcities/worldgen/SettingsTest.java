package io.github.trentmkelly.abandonedcities.worldgen;

import com.google.gson.JsonParser;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.EnumMap;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class SettingsTest {

    @TempDir
    private Path folder;

    private Path file() {
        return folder.resolve(Config.FILE);
    }

    private static Map<Rule, Integer> usual() {
        Map<Rule, Integer> rules = new EnumMap<>(Rule.class);
        for (Rule rule : Rule.values()) {
            rules.put(rule, rule.usually());
        }
        return rules;
    }

    @Test
    void firstStartWritesEverything() throws IOException {
        assertEquals(usual(), Config.load(file()));
        var written = JsonParser.parseString(Files.readString(file())).getAsJsonObject();
        for (Rule rule : Rule.values()) {
            assertTrue(written.has(rule.id), rule.id);
        }
        assertEquals(usual(), Config.load(file()));
    }

    @Test
    void oldConfigKeepsWhatItSaysAndGetsTheRest() throws IOException {
        Files.writeString(file(), "{\"city_spacing\": 2500, \"towns\": false, \"nether_city_size\": 99999}");
        Map<Rule, Integer> expected = usual();
        expected.put(Rule.CITY_SPACING, 2500);
        expected.put(Rule.TOWNS, 0);
        expected.put(Rule.NETHER_CITY_SIZE, Rule.NETHER_CITY_SIZE.most);
        assertEquals(expected, Config.load(file()));
        assertTrue(Files.readString(file()).contains("\"end_cities\": true"));
    }

    @Test
    void citiesWithoutDamageStayThatWay() throws IOException {
        Files.writeString(file(), "{\"ruined_cities\": false}");
        Map<Rule, Integer> expected = usual();
        expected.put(Rule.DAMAGE, 0);
        assertEquals(expected, Config.load(file()));
        assertFalse(Files.readString(file()).contains("ruined_cities"));
        assertEquals(expected, Config.load(file()));
        Files.writeString(file(), "{\"ruined_cities\": true}");
        assertEquals(usual(), Config.load(file()));
        Files.writeString(file(), "{\"ruined_cities\": false, \"damage\": 17}");
        assertEquals(6, Config.load(file()).get(Rule.DAMAGE));
    }

    @Test
    void brokenConfigIsNotOverwritten() throws IOException {
        for (String text : new String[]{"{\"towns\": \"maybe\"}", "{\"city_spacing\": true}", "{", ""}) {
            Files.writeString(file(), text);
            assertThrows(IllegalStateException.class, () -> Config.load(file()), text);
            assertEquals(text, Files.readString(file()));
        }
    }

    @Test
    void worldsKeepTheirOptions() {
        Map<Rule, Integer> rules = usual();
        rules.put(Rule.CITY_SPACING, 3000);
        rules.put(Rule.NETHER_CITIES, 0);
        WorldOptions first = SavedOptions.load(folder, rules::get, Realm.OVERWORLD);
        assertEquals(3000, first.citySpacing());
        assertNull(SavedOptions.load(folder, rules::get, Realm.NETHER));
        assertNotNull(SavedOptions.load(folder, rules::get, Realm.END));
        // Nothing of this may move a city that is already there
        assertEquals(first, SavedOptions.load(folder, usual()::get, Realm.OVERWORLD));
        assertNull(SavedOptions.load(folder, usual()::get, Realm.NETHER));
    }

    @Test
    void worldsFromBeforeTheNetherGetItsCities() throws IOException {
        SavedOptions.load(folder, usual()::get, Realm.OVERWORLD);
        var old = JsonParser.parseString(Files.readString(file())).getAsJsonObject();
        for (String later : new String[]{"nether", "end", "sunken_spacing", "hidden_spacing"}) {
            old.remove(later);
        }
        Files.writeString(file(), old.toString());
        assertEquals(WorldOptions.forNether(2400, 420), SavedOptions.load(folder, usual()::get, Realm.NETHER));
        assertEquals(WorldOptions.HIDDEN_SPACING, SavedOptions.load(folder, usual()::get, Realm.OVERWORLD).hiddenSpacing());
    }
}
