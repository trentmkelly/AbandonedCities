package io.github.trentmkelly.abandonedcities.preview;

import io.github.trentmkelly.abandonedcities.builder.Canvas;
import io.github.trentmkelly.abandonedcities.builder.Mood;
import io.github.trentmkelly.abandonedcities.builder.WorldBuilder;
import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.FakeEnd;
import io.github.trentmkelly.abandonedcities.planner.FakeNether;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.GreatSite;
import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.planner.NetherTerrain;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.SunkenCity;
import io.github.trentmkelly.abandonedcities.planner.Terrain;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;

import javax.imageio.ImageIO;
import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;
import java.util.zip.ZipFile;

/** Takes pictures of generated cities without starting the game. Chunks are built when a ray first reaches them. */
public final class RenderScene {

    private static final int BOTTOM = -64;
    private static final int TOP = 320;
    /** Shows cities as they were before their end. */
    private static final int DAMAGE = Boolean.getBoolean("intact") ? Mood.WHOLE : Integer.getInteger("damage", Mood.RUINED);
    /** Shows cities below the ground as they were minutes after their people had left. */
    private static final boolean RECENT = Boolean.getBoolean("recent");
    /** Shows cities of the Nether. */
    private static final boolean NETHER = Boolean.getBoolean("nether");
    /** Shows a city of the End, whatever city was asked for. */
    private static final boolean END = Boolean.getBoolean("end");
    /** Leaves out all water, to see what lies under it. */
    private static final boolean DRAINED = Boolean.getBoolean("drained");
    private static final FakeNether CAVES = new FakeNether(5);

    private final Terrain terrain;
    private final Blocks blocks;
    private final WorldBuilder builder;
    private final SavedWorld saved;
    private final Tracer tracer;
    private final ConcurrentHashMap<Long, Chunk> chunks = new ConcurrentHashMap<>();
    private final AtomicLong buildTime = new AtomicLong();

    private RenderScene(Terrain terrain, Blocks blocks, WorldBuilder builder, SavedWorld saved, double[] lamp) {
        this.terrain = terrain;
        this.blocks = blocks;
        this.builder = builder;
        this.saved = saved;
        this.tracer = new Tracer(blocks, BOTTOM, TOP, this::chunk, END ? Tracer.Sky.END : lamp != null ? Tracer.Sky.CAVERN : NETHER ? Tracer.Sky.NETHER : Tracer.Sky.DAY, lamp);
    }

    /**
     * Arguments: output folder, client jar, seed, city name (or a part of it, or a place as {@code @x,z}, {@code sunken} for the first city below the sea, {@code hidden} for the first one below the ground, or {@code site:} and the kind of a great site), then any number of cameras as
     * {@code name:x,height,z,yaw,pitch}, with x and z relative to the city centre and height above its ground.
     * Yaw 0 looks south and 90 looks west, as in the game.
     *
     * <p>To photograph a real world instead, give {@code saved} as the seed and the folder with its region files as
     * the city. Positions are then the game's own coordinates.
     */
    public static void main(String[] args) throws IOException {
        if (args[2].equals("saved")) {
            try (ZipFile client = new ZipFile(args[1])) {
                RenderScene scene = new RenderScene(null, new Blocks(client), null, new SavedWorld(new File(args[3])), null);
                for (int i = 4; i < args.length; i++) {
                    scene.shoot(args[0], args[i], 0, 0, 0);
                }
                System.out.println("No texture for: " + scene.blocks.missing);
            }
            return;
        }
        long seed = Long.parseLong(args[2]);
        if (END) {
            Terrain islands = new FakeEnd(seed);
            Planner planner = new Planner(seed, islands, WorldOptions.forEnd(WorldOptions.END_SPACING), Catalog.of(Realm.END));
            BrokenCity city = planner.brokenTouching(-7000, -7000, 7000, 7000).getFirst();
            WorldBuilder builder = new WorldBuilder(seed, planner, 0);
            int[] middle = builder.broken(city).middle();
            System.out.printf("At %d, %d, needle at %d, %d%n", city.x(), city.z(), middle[0], middle[2]);
            shoot(args, islands, builder, middle[0], middle[2]);
            return;
        }
        Terrain terrain = NETHER ? new NetherTerrain(seed) : new FakeTerrain(seed);
        Planner planner = new Planner(seed, terrain, NETHER ? WorldOptions.forNether(2400, 420) : WorldOptions.DEFAULT,
                Catalog.of(NETHER ? Realm.NETHER : Realm.OVERWORLD));
        if (args[3].equals("sunken")) {
            for (int reach = 8000; reach < 100000; reach *= 2) {
                List<SunkenCity> found = planner.sunkenTouching(-reach, -reach, reach, reach);
                if (!found.isEmpty()) {
                    System.out.println("At " + found.getFirst().x() + ", " + found.getFirst().z());
                    shoot(args, terrain, new WorldBuilder(seed, planner, terrain.seaLevel()), found.getFirst().x(), found.getFirst().z());
                    return;
                }
            }
            throw new IOException("No sunken city near the origin of this world");
        }
        if (args[3].equals("hidden")) {
            for (int reach = 8000; reach < 100000; reach *= 2) {
                List<HiddenCity> found = planner.hiddenTouching(-reach, -reach, reach, reach);
                if (!found.isEmpty()) {
                    HiddenCity city = found.getFirst();
                    System.out.printf("At %d, %d below %s, gate towards %.0f degrees%n", city.x(), city.z(), city.host().name(), Math.toDegrees(city.towardsHost()));
                    shoot(args, terrain, new WorldBuilder(seed, planner, terrain.seaLevel()), city.x(), city.z(), new double[]{city.x() + 0.5, 6.5, city.z() + 0.5});
                    return;
                }
            }
            throw new IOException("No hidden city near the origin of this world");
        }
        if (args[3].startsWith("site:")) {
            GreatSite.Kind kind = GreatSite.Kind.valueOf(args[3].substring(5).toUpperCase(Locale.ROOT));
            for (int reach = 6000; reach < 100000; reach *= 2) {
                for (GreatSite site : planner.sitesTouching(-reach, -reach, reach, reach)) {
                    if (site.kind() == kind) {
                        System.out.printf("At %d, %d, height %d, turned %d times%n", site.x(), site.z(), site.floor(), site.turns());
                        // Cameras are placed as if its front were in the south
                        for (int i = 4; i < args.length; i++) {
                            String[] camera = args[i].split("[:,]");
                            double x = Double.parseDouble(camera[1]);
                            double z = Double.parseDouble(camera[3]);
                            for (int n = 0; n < site.turns(); n++) {
                                double old = x;
                                x = -z;
                                z = old;
                            }
                            args[i] = camera[0] + ":" + x + "," + camera[2] + "," + z + "," + (Double.parseDouble(camera[4]) + site.turns() * 90) + "," + camera[5];
                        }
                        shoot(args, terrain, new WorldBuilder(seed, planner, terrain.seaLevel()), site.x(), site.z());
                        return;
                    }
                }
            }
            throw new IOException("No such site near the origin of this world");
        }
        if (args[3].startsWith("@")) {
            String[] place = args[3].substring(1).split(",");
            shoot(args, terrain, new WorldBuilder(seed, planner, terrain.seaLevel()), Integer.parseInt(place[0]), Integer.parseInt(place[1]));
            return;
        }
        List<City> cities = new ArrayList<>(planner.citiesIn(-8000, -8000, 8000, 8000));
        planner.townsIn(-6000, -6000, 6000, 6000).forEach(town -> cities.add(town.place()));
        City city = cities.stream().filter(c -> c.identity().name().toLowerCase(Locale.ROOT).contains(args[3].toLowerCase(Locale.ROOT)))
                .findFirst().orElse(null);
        if (city == null) {
            cities.forEach(c -> System.out.printf("%-22s r=%d %s%n", c.identity().name(), c.radius(), describe(c)));
            return;
        }
        System.out.println(city.identity().name() + ": " + describe(city));
        shoot(args, terrain, new WorldBuilder(seed, planner, terrain.seaLevel()), city.x(), city.z());
    }

    private static void shoot(String[] args, Terrain terrain, WorldBuilder builder, int middleX, int middleZ) throws IOException {
        shoot(args, terrain, builder, middleX, middleZ, null);
    }

    /** @param lamp  the sun of a cavern, or null under the open sky. Heights of cameras in a cavern or the End are those of the world */
    private static void shoot(String[] args, Terrain terrain, WorldBuilder builder, int middleX, int middleZ, double[] lamp) throws IOException {
        try (ZipFile client = new ZipFile(args[1])) {
            RenderScene scene = new RenderScene(terrain, new Blocks(client), builder, null, lamp);
            for (int i = 4; i < args.length; i++) {
                String[] at = args[i].substring(args[i].indexOf(':') + 1).split(",");
                int x = middleX + (int) Double.parseDouble(at[0]);
                int z = middleZ + (int) Double.parseDouble(at[2]);
                scene.shoot(args[0], args[i], middleX + 0.5, lamp != null || END ? 0 : Math.max(terrain.height(x, z), terrain.seaLevel()), middleZ + 0.5);
            }
            System.out.printf("%d chunks, %.2f ms of building each%n", scene.chunks.size(), scene.buildTime.get() / 1e6 / scene.chunks.size());
            System.out.println("No texture for: " + scene.blocks.missing);
        }
    }

    private void shoot(String folder, String camera, double x, double y, double z) throws IOException {
        String[] parts = camera.split(":");
        double[] v = java.util.Arrays.stream(parts[1].split(",")).mapToDouble(Double::parseDouble).toArray();
        File file = new File(folder, "scene-" + parts[0] + ".png");
        long start = System.nanoTime();
        ImageIO.write(tracer.photograph(1280, 800, x + v[0], y + v[1], z + v[2], v[3], v[4]), "png", file);
        System.out.printf("%s in %d ms%n", file.getName(), (System.nanoTime() - start) / 1_000_000);
    }

    private static String describe(City c) {
        return String.join(", ", c.identity().purpose().name(), c.identity().material().name(), c.identity().tradition().name(),
                c.identity().fortune().name(), c.identity().ending().name(), c.identity().quirk().name());
    }

    private final class Chunk implements Canvas, Tracer.Chunk {

        final int minX;
        final int minZ;
        final short[] cells = new short[16 * 16 * (TOP - BOTTOM)];
        final int[] surface = new int[256];

        Chunk(int cx, int cz) {
            minX = cx * 16;
            minZ = cz * 16;
            if (saved != null) {
                saved.read(cx, cz, this::set);
                return;
            }
            if (terrain instanceof FakeEnd islands) {
                boolean[][] rock = islands.chunk(minX, minZ);
                for (int i = 0; i < 256; i++) {
                    for (int y = 0; y < rock[i].length; y++) {
                        if (rock[i][y]) {
                            set(minX + i % 16, y, minZ + i / 16, "end_stone");
                        }
                    }
                }
                return;
            }
            if (NETHER) {
                for (int i = 0; i < 256; i++) {
                    int[] cave = CAVES.caveAt(minX + i % 16, minZ + i / 16);
                    for (int y = 0; y < 128; y++) {
                        set(minX + i % 16, y, minZ + i / 16, CAVES.blockAt(cave, y));
                    }
                }
                return;
            }
            for (int i = 0; i < 256; i++) {
                int x = minX + i % 16;
                int z = minZ + i / 16;
                surface[i] = (int) Math.round(terrain.height(x, z) + Rand.roll(5, x >> 2, 0, z >> 2) * 1.2);
                for (int y = BOTTOM; y < Math.max(surface[i], terrain.seaLevel()); y++) {
                    set(x, y, z, y >= surface[i] ? "water" : y < surface[i] - 4 ? "stone" : y < surface[i] - 1 ? "dirt" : topBlock(x, z));
                }
            }
        }

        @Override
        public int minX() {
            return minX;
        }

        @Override
        public int minZ() {
            return minZ;
        }

        @Override
        public int surface(int x, int z) {
            return surface[(x & 15) + (z & 15) * 16];
        }

        @Override
        public String topBlock(int x, int z) {
            return surface(x, z) < terrain.seaLevel() ? "gravel" : terrain.temperature(x, z) > 0.68 && terrain.moisture(x, z) < 0.5 ? "sand"
                    : terrain.temperature(x, z) < 0.27 ? "snow_block" : "grass_block";
        }

        @Override
        public boolean isSolid(int x, int y, int z) {
            Blocks.Model model = blocks.models.get(at(x, y, z));
            return model != null && !model.name().equals("water") && !model.name().equals("lava");
        }

        @Override
        public void set(int x, int y, int z, String block) {
            if (x >> 4 == minX >> 4 && z >> 4 == minZ >> 4 && y >= BOTTOM && y < TOP) {
                cells[(x & 15) + (z & 15) * 16 + (y - BOTTOM) * 256] = blocks.id(block.startsWith("light[") ? "air" : block);
            }
        }

        @Override
        public void container(int x, int y, int z, String block, String loot) {
            set(x, y, z, block);
        }

        @Override
        public short at(int x, int y, int z) {
            short id = y < BOTTOM || y >= TOP ? 0 : cells[(x & 15) + (z & 15) * 16 + (y - BOTTOM) * 256];
            return DRAINED && id == blocks.water ? 0 : id;
        }
    }

    private Chunk chunk(int cx, int cz) {
        long key = ((long) cx << 32) ^ (cz & 0xffffffffL);
        Chunk chunk = chunks.get(key);
        if (chunk == null) {
            chunk = new Chunk(cx, cz);
            long start = System.nanoTime();
            Chunk canvas = chunk;
            if (builder != null) {
                builder.build(() -> canvas, cx * 16, cz * 16, new Mood(DAMAGE, RECENT));
            }
            buildTime.addAndGet(System.nanoTime() - start);
            Chunk other = chunks.putIfAbsent(key, chunk);
            chunk = other == null ? chunk : other;
        }
        return chunk;
    }
}
