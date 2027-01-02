package io.github.trentmkelly.abandonedcities.worldgen;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.function.Function;
import java.util.function.Predicate;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * What to use in versions of the game that do not have something yet. Cities are always drawn with the newest blocks there are. An older
 * version looks for each of them and, where there is none, for what the list {@code stand_ins.json} says instead, and so on
 * until it finds something. So the list is the same for all versions, and a new version needs no entries at all.
 */
final class StandIns {

    /**
     * @param pattern     with a group for each star
     * @param instead     what it becomes, where each star stands for the same as in the pattern
     * @param properties  new names of properties
     */
    private record Entry(Pattern pattern, String instead, Map<String, String> properties) {

        static Entry of(String pattern, String instead, Map<String, String> properties) {
            return new Entry(Pattern.compile(pattern.replace("*", "(.*)")), instead, properties);
        }

        /** Null if this is about something else. */
        String replace(String id) {
            Matcher matcher = pattern.matcher(id);
            if (!matcher.matches()) {
                return null;
            }
            String result = instead;
            for (int i = 1; i <= matcher.groupCount() && result.contains("*"); i++) {
                int star = result.indexOf('*');
                result = result.substring(0, star) + matcher.group(i) + result.substring(star + 1);
            }
            return result;
        }
    }

    /** A block that may take the place of another. */
    record Candidate(String id, Map<String, String> properties) {
    }

    private static final Map<String, List<Entry>> ALL = load();

    private StandIns() {
    }

    /** The first of its stand-ins that fits, or null if none does. */
    static <T> T block(String id, Map<String, String> properties, Function<Candidate, T> find) {
        Set<Candidate> next = new LinkedHashSet<>(List.of(new Candidate(id, properties)));
        Set<Candidate> seen = new LinkedHashSet<>();
        while (!next.isEmpty()) {
            Set<Candidate> further = new LinkedHashSet<>();
            for (Candidate one : next) {
                if (!seen.add(one)) {
                    continue;
                }
                for (Entry entry : ALL.get("blocks")) {
                    String other = entry.replace(one.id);
                    if (other == null) {
                        continue;
                    }
                    Map<String, String> renamed = new HashMap<>();
                    one.properties.forEach((name, value) -> renamed.put(entry.properties.getOrDefault(name, name), value));
                    Candidate candidate = new Candidate(other, renamed);
                    T found = find.apply(candidate);
                    if (found != null) {
                        return found;
                    }
                    further.add(candidate);
                }
            }
            next = further;
        }
        return null;
    }

    /** This kind of creature or the first of its stand-ins that exists, or null if none does. */
    static String mob(String kind, Predicate<String> exists) {
        String now = kind;
        for (int i = 0; now != null && i < 8; i++) {
            if (exists.test(now)) {
                return now;
            }
            String missing = now;
            now = ALL.get("mobs").stream().map(entry -> entry.replace(missing)).filter(Objects::nonNull).findFirst().orElse(null);
        }
        return null;
    }

    private static Map<String, List<Entry>> load() {
        JsonObject file;
        try (InputStreamReader reader = new InputStreamReader(Objects.requireNonNull(StandIns.class.getResourceAsStream("/abandonedcities/stand_ins.json")), StandardCharsets.UTF_8)) {
            file = new Gson().fromJson(reader, JsonObject.class);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
        Map<String, List<Entry>> all = new HashMap<>();
        for (String group : List.of("blocks", "mobs")) {
            List<Entry> entries = new ArrayList<>();
            for (JsonElement element : file.getAsJsonArray(group)) {
                JsonArray line = element.getAsJsonArray();
                Map<String, String> properties = new HashMap<>();
                if (line.size() > 2) {
                    line.get(2).getAsJsonObject().entrySet().forEach(entry -> properties.put(entry.getKey(), entry.getValue().getAsString()));
                }
                entries.add(Entry.of(line.get(0).getAsString(), line.get(1).getAsString(), properties));
            }
            all.put(group, entries);
        }
        return all;
    }
}
