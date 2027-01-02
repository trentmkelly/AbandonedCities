package io.github.trentmkelly.abandonedcities.worldgen;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import com.google.gson.JsonPrimitive;
import io.github.trentmkelly.abandonedcities.game.Game;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.EnumMap;
import java.util.Map;

/** The config file: what the {@link Rule}s of new worlds start with. */
public final class Config {

    static final String FILE = "abandonedcities.json";
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static final String COMMENT = "What the game rules of new worlds start with. Spacing is the average distance between cities in blocks: "
            + "2000 is common, 4000 is somewhat rare, 10000 is very rare. The size of a Nether city is the largest radius it can have. "
            + "Damage goes from 0 (nothing is broken) over 3 (ruins) to 6 (nothing but smoking rubble). "
            + "Spawners is how many mob spawners an ordinary building has: 0 is none, 2 is a challenge, 10 is the most.";

    private static final class Loaded {

        static final Map<Rule, Integer> VALUES = load(Game.INSTANCE.configFolder().resolve(FILE));
    }

    private Config() {
    }

    /** With 0 and 1 for false and true. */
    public static int of(Rule rule) {
        return Loaded.VALUES.get(rule);
    }

    /** Reads the file, and adds whatever is missing from it. */
    static Map<Rule, Integer> load(Path file) {
        JsonObject old = Files.exists(file) ? read(file) : new JsonObject();
        JsonObject now = new JsonObject();
        now.addProperty("comment", COMMENT);
        Map<Rule, Integer> values = new EnumMap<>(Rule.class);
        for (Rule rule : Rule.values()) {
            JsonElement written = old.get(rule.id);
            int value = rule == Rule.DAMAGE && isWhole(old) ? rule.least : rule.usually();
            if (written != null && !written.isJsonNull()) {
                if (!(written instanceof JsonPrimitive plain) || (rule.isNumber ? !plain.isNumber() : !plain.isBoolean())) {
                    throw new IllegalStateException("In " + file + ", " + rule.id + " has to be " + (rule.isNumber ? "a number" : "true or false"));
                }
                value = rule.isNumber ? rule.within(plain.getAsInt()) : plain.getAsBoolean() ? 1 : 0;
            }
            values.put(rule, value);
            if (rule.isNumber) {
                now.addProperty(rule.id, value);
            } else {
                now.addProperty(rule.id, value != 0);
            }
        }
        if (!now.equals(old)) {
            write(file, now);
        }
        return values;
    }

    /** Whether a file from before there was a {@link Rule#DAMAGE} wants cities without any. */
    private static boolean isWhole(JsonObject old) {
        return old.get(Rule.RUINED_CITIES) instanceof JsonPrimitive ruined && ruined.isBoolean() && !ruined.getAsBoolean();
    }

    static JsonObject read(Path file) {
        try {
            JsonObject value = GSON.fromJson(Files.readString(file), JsonObject.class);
            if (value == null) {
                throw new IllegalStateException(file + " is empty");
            }
            return value;
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        } catch (JsonParseException e) {
            throw new IllegalStateException("Cannot read " + file, e);
        }
    }

    static void write(Path file, JsonObject value) {
        try {
            Files.createDirectories(file.getParent());
            Files.writeString(file, GSON.toJson(value) + "\n");
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
