package io.github.trentmkelly.abandonedcities.map;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Style;
import org.junit.jupiter.api.Test;

import java.util.HashMap;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

class SavedMapsTest {

    @Test
    void sheetsSurviveBeingSaved() {
        OpenSheet sheet = new OpenSheet(-300, 700, new Sheet(Style.DISTRICT, 12, -34, 1));
        assertEquals(sheet, OpenSheet.load(sheet.save()));
    }

    @Test
    void madeUpSheetsAreRefused() {
        Map<String, Integer> good = new OpenSheet(1, 2, new Sheet(Style.CITY, 3, 4, 2)).save();
        for (String key : good.keySet()) {
            Map<String, Integer> less = new HashMap<>(good);
            less.remove(key);
            assertNull(OpenSheet.load(less), key);
        }
        for (var wrong : Map.of("style", 99, "scale", -1).entrySet()) {
            Map<String, Integer> bad = new HashMap<>(good);
            bad.put(wrong.getKey(), wrong.getValue());
            assertNull(OpenSheet.load(bad), wrong.getKey());
        }
    }

    /** What version 0.1.0 wrote. */
    @Test
    void printedMapsOfOldWorldsAreKnown() {
        JsonObject old = JsonParser.parseString("{\"maps\":[{\"sheet\":{\"city_x\":1126,\"city_z\":1435,\"style\":0,\"x\":1100,\"z\":1400,\"scale\":3},\"id\":7}]}").getAsJsonObject();
        assertEquals(old, PrintedMaps.KIND.load().apply(old).save());
    }

    @Test
    void inkIsAsCloseAsTheGameAllows() {
        assertEquals(4, PrintedMaps.closest(0xEE2211));
        assertEquals((byte) 200, PrintedMaps.closest(0x202080));
    }
}
