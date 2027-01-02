package io.github.trentmkelly.abandonedcities;

import io.github.trentmkelly.abandonedcities.builder.BrokenSite;
import io.github.trentmkelly.abandonedcities.builder.HiddenSite;
import io.github.trentmkelly.abandonedcities.builder.Inventory;
import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.Leaf;
import io.github.trentmkelly.abandonedcities.game.Phantoms;
import io.github.trentmkelly.abandonedcities.game.Reader;
import io.github.trentmkelly.abandonedcities.game.Sound;
import io.github.trentmkelly.abandonedcities.game.Spark;
import io.github.trentmkelly.abandonedcities.game.Text;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.map.CityMaps;
import io.github.trentmkelly.abandonedcities.map.OpenSheet;
import io.github.trentmkelly.abandonedcities.map.RegionMaps;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.GreatSite;
import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.sun.Sockets;
import io.github.trentmkelly.abandonedcities.worldgen.Blocks;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.function.IntFunction;
import java.util.function.Supplier;
import java.util.stream.Collectors;

/**
 * Tries out what a version of the game has to provide for the mod: names, maps, and the repair of a sun and of a city in the End.
 * Only runs with {@code -Dabandonedcities.exam=true}, on a server whose world may be thrown away. Writes what it found to
 * {@code exam.txt} in the world's folder, and stops the server. Can be repeated on the same world, to see whether it remembers everything.
 */
final class Exam {

    private static final boolean ON = Boolean.getBoolean("abandonedcities.exam");
    private static final Map<Realm, Exam> ALL = new EnumMap<>(Realm.class);
    private static final List<String> RESULTS = new ArrayList<>();
    private static final int PATIENCE = 20 * 100;
    /** How far from its middle a city is loaded, in chunks. */
    private static final int ROOM = 6;

    /**
     * @param missing  what there is still to wait for, or null if it is time to go on. Empty to say nothing new
     */
    private record Step(String what, Supplier<String> missing, Runnable then) {
    }

    private final World world;
    private final CityWorld cities;
    private final List<Step> steps = new ArrayList<>();
    private final List<int[]> loading = new ArrayList<>();
    private int waited;
    private String lacking;

    private Exam(World world) {
        this.world = world;
        this.cities = world.cities();
    }

    static void tick(World world) {
        if (!ON || world.realm() == null) {
            return;
        }
        Exam exam = ALL.get(world.realm());
        if (exam == null) {
            exam = new Exam(world);
            ALL.put(world.realm(), exam);
            exam.start();
        }
        exam.go();
    }

    private void go() {
        if (steps.isEmpty()) {
            return;
        }
        Step step = steps.get(0);
        try {
            String missing = step.missing.get();
            if (missing != null) {
                lacking = missing.isEmpty() ? lacking : missing;
                if (++waited < PATIENCE) {
                    return;
                }
                report(false, step.what, "still waiting for " + lacking);
            } else {
                step.then.run();
            }
        } catch (RuntimeException | LinkageError e) {
            AbandonedCities.LOG.error("Exam", e);
            report(false, step.what, e.toString());
        }
        waited = 0;
        steps.remove(step);
        if (steps.isEmpty() && ALL.size() == Realm.values().length && ALL.values().stream().allMatch(exam -> exam.steps.isEmpty())) {
            finish();
        }
    }

    private void finish() {
        RESULTS.add(RESULTS.stream().anyMatch(line -> line.startsWith("FAILED")) ? "Exam failed" : "Exam passed");
        try {
            Files.writeString(world.folder().resolve("exam.txt"), String.join("\n", RESULTS) + "\n");
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
        world.stopServer();
    }

    private void report(boolean good, String what, Object details) {
        String line = (good ? "passed " : "FAILED ") + world.realm().name().toLowerCase() + ", " + what + ": " + details;
        RESULTS.add(line);
        AbandonedCities.LOG.info("Exam: {}", line);
    }

    private void step(String what, Supplier<String> missing, Runnable then) {
        steps.add(new Step(what, missing, then));
    }

    private void start() {
        step("cities", () -> null, () -> report(cities != null, "cities", cities == null ? "none" : "planned"));
        if (cities == null) {
            return;
        }
        if (world.realm() == Realm.OVERWORLD) {
            step("names", () -> null, this::names);
        }
        if (world.realm() == Realm.END) {
            end();
            return;
        }
        maps();
        if (world.realm() == Realm.OVERWORLD) {
            sites();
            somewhere(System.getProperty("abandonedcities.exam.at", ""));
            sun();
        }
    }

    // ---- Names

    private void names() {
        Inventory.Names names = Inventory.all();
        TreeSet<String> lost = new TreeSet<>();
        names.blocks().stream().filter(name -> !Blocks.exists(name)).forEach(lost::add);
        report(lost.isEmpty(), "blocks", lost.isEmpty() ? names.blocks().size() : lost);
        lost.clear();
        names.creatures().stream().filter(kind -> Blocks.mob(kind) == null).forEach(lost::add);
        report(lost.isEmpty(), "creatures", lost.isEmpty() ? names.creatures() : lost);
        lost.clear();
        names.loot().stream().filter(table -> !world.hasLoot(table)).forEach(lost::add);
        report(lost.isEmpty(), "loot", lost.isEmpty() ? names.loot().size() : lost);
        // Whatever is missing of these ends up in the log
        for (Sound sound : Sound.values()) {
            world.sound(sound, 0, 100, 0, 1, 1);
        }
        for (Spark spark : Spark.values()) {
            world.sparks(spark, 0, 100, 0, 1, 0, 0, 0, 0);
        }
        world.glow(0, 100, 0, 0xFFFFFF);
        Phantoms phantoms = world.phantoms(List.of(), List.of(new Phantoms.Path(0, 100, 0, 5, 100, 5, Blocks.of("stone"))), 10);
        phantoms.go();
        phantoms.vanish();
        world.pretend(List.of(), 0, 100, 0, Blocks.of("stone"));
        report(true, "things to see and hear", "done");
    }

    // ---- Maps

    private void maps() {
        City city = nearest(reach -> cities.planner().citiesIn(-reach, -reach, reach, reach));
        Somebody reader = new Somebody(city.x() + 20, city.z() + 30);
        Page map = new Page();
        step("first look at a map", () -> {
            reader.clock++;
            CityMaps.carry(map, world, reader, true);
            return map.number < 0 ? "a picture" : null;
        }, () -> report(world.hasMap(map.number) && world.isMapOfHere(map.number) && map.title != null && !map.lines.isEmpty() && map.marked, "map of a city",
                "number " + map.number + ", " + map.lines.size() + " lines about " + city.identity().name()));
        for (int i = 0; i < 3; i++) {
            int[] before = new int[1];
            step("turning a map over", () -> null, () -> {
                before[0] = map.number;
                CityMaps.turn(map, world, reader);
            });
            step("turning a map over", () -> {
                reader.clock++;
                CityMaps.carry(map, world, reader, true);
                return map.number == before[0] ? "another sheet" : null;
            }, () -> report(world.hasMap(map.number), "sheet " + map.sheet.sheet().style(), "number " + map.number));
        }
        Page region = new Page();
        step("map of a region", () -> {
            reader.clock++;
            RegionMaps.carry(region, world, reader, true);
            return region.number < 0 ? "a picture" : null;
        }, () -> report(world.hasMap(region.number) && !region.lines.isEmpty(), "map of a region", "number " + region.number));
    }

    /** Turns around the middle of the world until something is found. */
    private static <T> T nearest(IntFunction<List<T>> search) {
        for (int reach = 2000; reach < 64000; reach *= 2) {
            List<T> found = search.apply(reach);
            if (!found.isEmpty()) {
                return found.get(0);
            }
        }
        throw new IllegalStateException("Nothing within 64000 blocks");
    }

    // ---- Great sites

    /** Loads the middle of the closest one. Or one of each kind from end to end, one after the other, to take pictures of. */
    private void sites() {
        boolean all = Boolean.getBoolean("abandonedcities.exam.sites");
        List<GreatSite> chosen = new ArrayList<>();
        step("finding great sites", () -> null, () -> {
            long start = System.nanoTime();
            List<GreatSite> found = new ArrayList<>(cities.planner().sitesTouching(-12000, -12000, 12000, 12000));
            long took = (System.nanoTime() - start) / 1000000;
            found.sort(Comparator.comparingDouble(site -> Math.hypot(site.x(), site.z())));
            for (GreatSite site : found) {
                // There is nothing in the middle of a laboratory
                if (all ? chosen.stream().noneMatch(other -> other.kind() == site.kind()) : chosen.isEmpty() && site.kind() != GreatSite.Kind.LABORATORY) {
                    chosen.add(site);
                }
            }
            report(!chosen.isEmpty(), "great sites", found.stream().collect(Collectors.groupingBy(GreatSite::kind, TreeMap::new, Collectors.counting())) + " in " + took + " ms");
        });
        for (int i = 0; i < (all ? GreatSite.Kind.values().length : 1); i++) {
            int number = i;
            step("choosing a great site", () -> null, () -> {
                if (number < chosen.size()) {
                    GreatSite site = chosen.get(number);
                    load(site.x() >> 4, site.z() >> 4, all ? site.reach() / 16 + 2 : ROOM);
                }
            });
            step("loading a great site", this::unloaded, () -> {
                if (number < chosen.size()) {
                    count(chosen.get(number), all ? chosen.get(number).kind().radius : 64);
                    letGo();
                }
            });
        }
    }

    /** Loads the land around a position such as 100,-200. Does nothing without one. */
    private void somewhere(String position) {
        if (position.isEmpty()) {
            return;
        }
        int[] at = Arrays.stream(position.split(",")).mapToInt(Integer::parseInt).toArray();
        step("loading a place", () -> null, () -> load(at[0] >> 4, at[1] >> 4, ROOM * 2));
        step("loading a place", this::unloaded, () -> {
            report(true, "place", position);
            letGo();
        });
    }

    private void count(GreatSite site, int room) {
        int made = 0;
        int spawners = 0;
        for (int x = site.x() - room; x < site.x() + room; x += 2) {
            for (int z = site.z() - room; z < site.z() + room; z += 2) {
                for (int y = site.floor() - 31; y < site.floor() + 60; y++) {
                    String name = world.at(x, y, z).name();
                    spawners += name.equals("spawner") ? 1 : 0;
                    made += name.endsWith("concrete") || name.contains("brick") || name.contains("iron_") && !name.endsWith("ore") ? 1 : 0;
                }
            }
        }
        report(made > 400, site.kind().title.toLowerCase(Locale.ROOT), made + " blocks at " + site.x() + ", " + site.floor() + ", " + site.z() + ", turned " + site.turns());
        if (world.setting(Rule.SPAWNERS) > 0) {
            report(spawners > 0, "mob spawners", spawners + " seen");
        }
    }

    private void letGo() {
        loading.forEach(chunk -> world.keepLoaded(chunk[0], chunk[1], false));
        loading.clear();
    }

    // ---- Repairs

    private void load(int chunkX, int chunkZ, int room) {
        for (int x = chunkX - room; x <= chunkX + room; x++) {
            for (int z = chunkZ - room; z <= chunkZ + room; z++) {
                int[] chunk = {x, z};
                if (loading.stream().noneMatch(one -> one[0] == chunk[0] && one[1] == chunk[1])) {
                    loading.add(chunk);
                    world.keepLoaded(x, z, true);
                }
            }
        }
    }

    private String unloaded() {
        long count = loading.stream().filter(chunk -> !world.isLoaded(chunk[0], chunk[1])).count();
        return count == 0 ? null : count + " chunks";
    }

    private void sun() {
        var city = nearest(reach -> cities.planner().hiddenTouching(-reach, -reach, reach, reach));
        HiddenSite site = cities.site(city);
        List<int[]> sockets = new ArrayList<>();
        step("finding a sun", () -> null, () -> {
            load(city.x() >> 4, city.z() >> 4, ROOM);
            for (int i = 0; i <= HiddenSite.DISTRICTS; i++) {
                int[] socket = site.socket(i);
                sockets.add(socket);
                load(socket[0] >> 4, socket[2] >> 4, 0);
            }
        });
        step("loading a hidden city", this::unloaded, () -> {
            report(sockets.stream().allMatch(this::isSocket), "sockets of a sun", sockets.size() + " near " + city.x() + ", " + city.z());
            sockets.forEach(this::insert);
        });
        step("waiting for light", () -> world.time() % 20 == 0 ? some(dark(site)) : "", () -> report(true, "light", "everywhere"));
        int[] last = new int[3];
        step("waiting for the end of it", () -> {
            System.arraycopy(sockets.get(HiddenSite.DISTRICTS), 0, last, 0, 3);
            return world.at(last[0], last[1], last[2]).equals(Blocks.of(Blocks.SOCKET)) ? null : "the crystal";
        }, () -> report(true, "one crystal too many", "came back"));
    }

    /** Places that have no light yet, although they should. */
    private List<String> dark(HiddenSite site) {
        List<String> dark = new ArrayList<>();
        for (int[] chunk : loading) {
            for (int i = 0; i < 256; i++) {
                int x = (chunk[0] << 4) + i % 16;
                int z = (chunk[1] << 4) + i / 16;
                for (int y = HiddenSite.BOTTOM; y < HiddenCity.ROOF; y++) {
                    if (site.isRay(x, y, z) && site.districtAt(x, z) >= 0 && !site.isLit(site.districtAt(x, z)) && site.contains(x, y, z) && world.at(x, y, z).name().endsWith("air")) {
                        dark.add(world.at(x, y, z).name() + " in district " + site.districtAt(x, z) + " at " + x + " " + y + " " + z);
                    }
                }
            }
        }
        return dark;
    }

    /** Null if there are none. */
    private static String some(List<String> all) {
        return all.isEmpty() ? null : all.size() + " blocks, such as " + all.subList(0, Math.min(8, all.size()));
    }

    private void end() {
        var city = nearest(reach -> cities.planner().brokenTouching(-reach, -reach, reach, reach));
        BrokenSite site = cities.site(city);
        List<int[]> sockets = new ArrayList<>();
        step("finding a broken city", () -> null, () -> load(city.x() >> 4, city.z() >> 4, ROOM));
        step("loading a broken city", this::unloaded, () -> {
            if (cities.mood().intact()) {
                // Nothing ever happened to it, so there is nothing to mend
                report(wrong(site, true).isEmpty(), "city that never broke", Objects.requireNonNullElse(some(wrong(site, true)), "as drawn"));
                return;
            }
            for (int[] chunk : loading) {
                for (int i = 0; i < 256 * BrokenSite.TOP; i++) {
                    int[] at = {(chunk[0] << 4) + i % 16, i / 256, (chunk[1] << 4) + i / 16 % 16};
                    if (isSocket(at) && site.socketAt(at[0], at[1], at[2]) >= 0) {
                        sockets.add(at);
                    }
                }
            }
            report(sockets.size() == BrokenSite.PARTS, "sockets of a broken city", sockets.size() + " near " + city.x() + ", " + city.z());
            if (sockets.stream().allMatch(at -> world.at(at[0], at[1], at[2]).equals(Blocks.of(Blocks.SOCKET)))) {
                report(wrong(site, false).isEmpty(), "broken city", Objects.requireNonNullElse(some(wrong(site, false)), "as drawn"));
            }
            int[] chests = new int[1];
            loading.forEach(chunk -> site.compare(chunk[0], chunk[1], 0, BrokenSite.WHOLE, change -> chests[0] += change.old().startsWith("chest") && !change.now().startsWith("chest") ? 1 : 0));
            report(true, "chests on loose pieces", chests[0]);
            sockets.forEach(this::insert);
        });
        step("mending", () -> cities.mood().intact() ? null : world.time() % 20 == 0 ? some(wrong(site, true)) : "", () -> report(true, "mended city", "as drawn"));
    }

    /** What is not as it should be, among all that is different between a broken and a whole city. */
    private List<String> wrong(BrokenSite site, boolean whole) {
        List<String> wrong = new ArrayList<>();
        for (int[] chunk : loading) {
            site.compare(chunk[0], chunk[1], 0, BrokenSite.WHOLE, change -> {
                var wanted = Blocks.of(whole ? change.now() : change.old());
                var there = world.at(change.x(), change.y(), change.z());
                // Grass spreads and withers, and endermen carry it around
                if ((wanted.isAir() ? !there.isAir() : !there.is(wanted)) && !isSoil(wanted) && !isSoil(there)) {
                    wrong.add(there.name() + " instead of " + wanted.name() + " at " + change.x() + " " + change.y() + " " + change.z());
                }
            });
        }
        return wrong;
    }

    private static boolean isSoil(BlockKind block) {
        return block.name().equals("dirt") || block.name().equals("grass_block") || block.name().equals("mycelium");
    }

    private boolean isSocket(int[] at) {
        return world.at(at[0], at[1], at[2]).is(Blocks.of(Blocks.SOCKET)) || world.at(at[0], at[1], at[2]).is(Blocks.of(Blocks.FILLED_SOCKET));
    }

    private void insert(int[] at) {
        if (world.at(at[0], at[1], at[2]).equals(Blocks.of(Blocks.SOCKET))) {
            report(Sockets.insert(world, at[0], at[1], at[2]), "crystal", "in its socket");
        }
    }

    // ---- Stand-ins for what a player does

    private static final class Page implements Leaf {

        private OpenSheet sheet;
        private int number = -1;
        private boolean marked;
        private Text title;
        private List<Text> lines = List.of();

        @Override
        public OpenSheet sheet() {
            return sheet;
        }

        @Override
        public void turnTo(OpenSheet next) {
            sheet = next;
        }

        @Override
        public int number() {
            return number;
        }

        @Override
        public void show(int next) {
            number = next;
        }

        @Override
        public void mark(CityMap map, CityMap.Sheet sheet) {
            marked = true;
        }

        @Override
        public void title(Text text) {
            title = text;
        }

        @Override
        public void notes(List<Text> text) {
            lines = text;
        }
    }

    /** Stands in one place and reads. */
    private static final class Somebody implements Reader {

        private final double x;
        private final double z;
        private int clock;

        Somebody(double x, double z) {
            this.x = x;
            this.z = z;
        }

        @Override
        public int clock() {
            return clock;
        }

        @Override
        public float pitch() {
            return 60;
        }

        @Override
        public boolean isOffHandFree() {
            return true;
        }

        @Override
        public void tell(Text text) {
        }

        @Override
        public double x() {
            return x;
        }

        @Override
        public double y() {
            return 70;
        }

        @Override
        public double z() {
            return z;
        }

        @Override
        public boolean isPresent() {
            return true;
        }

        @Override
        public int[] ground() {
            return new int[]{(int) x, 69, (int) z};
        }

        @Override
        public boolean isOnGround() {
            return true;
        }

        @Override
        public boolean isFlying() {
            return false;
        }

        @Override
        public boolean fits(double dx, double dy, double dz) {
            return true;
        }

        @Override
        public void moveTo(double x, double y, double z) {
        }

        @Override
        public void push(double dx, double dy, double dz) {
        }

        @Override
        public void hurtByLightning(float damage) {
        }

        @Override
        public void ignite(int ticks) {
        }

        @Override
        public void calm() {
        }

        @Override
        public void give(Effect effect, int ticks, int level, boolean bubbles) {
        }
    }
}
