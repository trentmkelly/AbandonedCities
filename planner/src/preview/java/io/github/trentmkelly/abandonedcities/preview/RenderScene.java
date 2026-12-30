package io.github.trentmkelly.abandonedcities.preview;

import io.github.trentmkelly.abandonedcities.builder.Canvas;
import io.github.trentmkelly.abandonedcities.builder.WorldBuilder;
import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Terrain;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;
import java.util.stream.IntStream;
import java.util.zip.ZipFile;

/** Takes pictures of generated cities without starting the game. Chunks are built when a ray first reaches them. */
public final class RenderScene {

    private static final int BOTTOM = -64;
    private static final int TOP = 320;
    private static final double FAR = 420;
    private static final int[] SUN = {52, 80, 34};

    private final Terrain terrain;
    private final Blocks blocks;
    private final WorldBuilder builder;
    private final SavedWorld saved;
    private final ConcurrentHashMap<Long, Chunk> chunks = new ConcurrentHashMap<>();
    private final AtomicLong buildTime = new AtomicLong();

    private RenderScene(Terrain terrain, Blocks blocks, WorldBuilder builder, SavedWorld saved) {
        this.terrain = terrain;
        this.blocks = blocks;
        this.builder = builder;
        this.saved = saved;
    }

    /**
     * Arguments: output folder, client jar, seed, city name (or a part of it), then any number of cameras as
     * {@code name:x,height,z,yaw,pitch}, with x and z relative to the city centre and height above its ground.
     * Yaw 0 looks south and 90 looks west, as in the game.
     *
     * <p>To photograph a real world instead, give {@code saved} as the seed and the folder with its region files as
     * the city. Positions are then the game's own coordinates.
     */
    public static void main(String[] args) throws IOException {
        if (args[2].equals("saved")) {
            try (ZipFile client = new ZipFile(args[1])) {
                RenderScene scene = new RenderScene(null, new Blocks(client), null, new SavedWorld(new File(args[3])));
                for (int i = 4; i < args.length; i++) {
                    scene.shoot(args[0], args[i], 0, 0, 0);
                }
                System.out.println("No texture for: " + scene.blocks.missing);
            }
            return;
        }
        long seed = Long.parseLong(args[2]);
        Terrain terrain = new FakeTerrain(seed);
        Planner planner = new Planner(seed, terrain, WorldOptions.DEFAULT, Catalog.builtIn());
        List<City> cities = planner.citiesIn(-8000, -8000, 8000, 8000);
        City city = cities.stream().filter(c -> c.identity().name().toLowerCase(Locale.ROOT).contains(args[3].toLowerCase(Locale.ROOT)))
                .findFirst().orElse(null);
        if (city == null) {
            cities.forEach(c -> System.out.printf("%-22s r=%d %s%n", c.identity().name(), c.radius(), describe(c)));
            return;
        }
        System.out.println(city.identity().name() + ": " + describe(city));
        try (ZipFile client = new ZipFile(args[1])) {
            RenderScene scene = new RenderScene(terrain, new Blocks(client), new WorldBuilder(seed, planner, terrain.seaLevel()), null);
            for (int i = 4; i < args.length; i++) {
                String[] at = args[i].substring(args[i].indexOf(':') + 1).split(",");
                int x = city.x() + (int) Double.parseDouble(at[0]);
                int z = city.z() + (int) Double.parseDouble(at[2]);
                scene.shoot(args[0], args[i], city.x() + 0.5, Math.max(terrain.height(x, z), terrain.seaLevel()), city.z() + 0.5);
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
        ImageIO.write(photograph(x + v[0], y + v[1], z + v[2], v[3], v[4]), "png", file);
        System.out.printf("%s in %d ms%n", file.getName(), (System.nanoTime() - start) / 1_000_000);
    }

    private static String describe(City c) {
        return String.join(", ", c.identity().purpose().name(), c.identity().material().name(), c.identity().tradition().name(),
                c.identity().fortune().name(), c.identity().ending().name(), c.identity().quirk().name());
    }

    private final class Chunk implements Canvas {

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
            return model != null && !model.name().equals("water");
        }

        @Override
        public void set(int x, int y, int z, String block) {
            if (x >> 4 == minX >> 4 && z >> 4 == minZ >> 4 && y >= BOTTOM && y < TOP) {
                cells[(x & 15) + (z & 15) * 16 + (y - BOTTOM) * 256] = blocks.id(block);
            }
        }

        @Override
        public void container(int x, int y, int z, String block, String loot) {
            set(x, y, z, block);
        }

        short at(int x, int y, int z) {
            return y < BOTTOM || y >= TOP ? 0 : cells[(x & 15) + (z & 15) * 16 + (y - BOTTOM) * 256];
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
                builder.build(() -> canvas, cx * 16, cz * 16);
            }
            buildTime.addAndGet(System.nanoTime() - start);
            Chunk other = chunks.putIfAbsent(key, chunk);
            chunk = other == null ? chunk : other;
        }
        return chunk;
    }

    private BufferedImage photograph(double x, double y, double z, double yaw, double pitch) {
        int width = 1280;
        int height = 800;
        BufferedImage image = new BufferedImage(width, height, BufferedImage.TYPE_INT_RGB);
        double yr = Math.toRadians(yaw);
        double pr = Math.toRadians(pitch);
        double[] forward = {-Math.sin(yr) * Math.cos(pr), -Math.sin(pr), Math.cos(yr) * Math.cos(pr)};
        double[] right = {-Math.cos(yr), 0, -Math.sin(yr)};
        double[] up = {right[1] * forward[2] - right[2] * forward[1], right[2] * forward[0] - right[0] * forward[2], right[0] * forward[1] - right[1] * forward[0]};
        double zoom = Math.tan(Math.toRadians(37));
        IntStream.range(0, height).parallel().forEach(row -> {
            for (int column = 0; column < width; column++) {
                double sx = (column + 0.5 - width / 2.0) / (height / 2.0) * zoom;
                double sy = -(row + 0.5 - height / 2.0) / (height / 2.0) * zoom;
                double[] d = new double[3];
                double length = 0;
                for (int i = 0; i < 3; i++) {
                    d[i] = forward[i] + right[i] * sx + up[i] * sy;
                    length += d[i] * d[i];
                }
                for (int i = 0; i < 3; i++) {
                    d[i] /= Math.sqrt(length);
                }
                image.setRGB(column, row, trace(x, y, z, d));
            }
        });
        return image;
    }

    /** What a ray ran into: distance, face (0 to 5), and where on the texture. */
    private static final class Strike {
        double t;
        int face;
        double u;
        double v;
    }

    private int trace(double x, double y, double z, double[] d) {
        double[] colour = {0, 0, 0};
        double left = 1;
        double t = 0;
        Strike strike = new Strike();
        for (int layer = 0; layer < 12 && left > 0.03; layer++) {
            Blocks.Model model = cast(x, y, z, d, t, FAR, strike, false);
            if (model == null) {
                break;
            }
            int[] texture = strike.face == 1 || strike.face == 0 ? model.top() : model.side();
            int pixel = texture[Math.min(15, (int) (strike.u * 16)) + Math.min(15, (int) (strike.v * 16)) * 16];
            double light = new double[]{0.5, 1, 0.82, 0.82, 0.66, 0.66}[strike.face];
            double hx = x + d[0] * strike.t;
            double hy = y + d[1] * strike.t;
            double hz = z + d[2] * strike.t;
            double sunLength = Math.sqrt(SUN[0] * SUN[0] + SUN[1] * SUN[1] + SUN[2] * SUN[2]);
            double[] sun = {SUN[0] / sunLength, SUN[1] / sunLength, SUN[2] / sunLength};
            if (cast(hx, hy, hz, sun, 0.02, 160, new Strike(), true) != null) {
                light *= 0.55;
            }
            double haze = Math.min(1, Math.pow(strike.t / FAR, 1.8));
            double solid = model.opacity() * left;
            int sky = sky(d);
            for (int i = 0; i < 3; i++) {
                int shift = 16 - i * 8;
                colour[i] += solid * ((pixel >> shift & 255) * light * (1 - haze) + (sky >> shift & 255) * haze);
            }
            left -= solid;
            t = strike.t + (model.opacity() < 1 ? 1.0 : 0.001);
        }
        int sky = sky(d);
        int rgb = 0;
        for (int i = 0; i < 3; i++) {
            rgb = rgb << 8 | (int) Math.min(255, colour[i] + left * (sky >> 16 - i * 8 & 255));
        }
        return rgb;
    }

    private static int sky(double[] d) {
        double h = Math.max(0, Math.min(1, d[1] * 1.6 + 0.1));
        return (int) (200 - 80 * h) << 16 | (int) (215 - 45 * h) << 8 | (int) (228 + 20 * h);
    }

    /** Steps from block to block until something opaque enough is hit. Returns null if nothing was. */
    private Blocks.Model cast(double x, double y, double z, double[] d, double from, double to, Strike strike, boolean shadow) {
        double t = from;
        int bx = (int) Math.floor(x + d[0] * t);
        int by = (int) Math.floor(y + d[1] * t);
        int bz = (int) Math.floor(z + d[2] * t);
        int sx = d[0] > 0 ? 1 : -1;
        int sy = d[1] > 0 ? 1 : -1;
        int sz = d[2] > 0 ? 1 : -1;
        Chunk chunk = null;
        while (t < to) {
            if (by >= TOP && d[1] >= 0 || by < BOTTOM) {
                return null;
            }
            if (chunk == null || bx >> 4 != chunk.minX >> 4 || bz >> 4 != chunk.minZ >> 4) {
                chunk = chunk(bx >> 4, bz >> 4);
            }
            short id = chunk.at(bx, by, bz);
            if (id != 0) {
                Blocks.Model model = blocks.models.get(id);
                if (!(shadow && model.opacity() < 1) && hit(model, x - bx, y - by, z - bz, d, from, strike)) {
                    return model;
                }
            }
            double tx = (bx + (sx > 0 ? 1 : 0) - x) / d[0];
            double ty = (by + (sy > 0 ? 1 : 0) - y) / d[1];
            double tz = (bz + (sz > 0 ? 1 : 0) - z) / d[2];
            if (tx <= ty && tx <= tz) {
                bx += sx;
                t = tx;
            } else if (ty <= tz) {
                by += sy;
                t = ty;
            } else {
                bz += sz;
                t = tz;
            }
        }
        return null;
    }

    private static boolean hit(Blocks.Model model, double x, double y, double z, double[] d, double from, Strike strike) {
        double best = Double.MAX_VALUE;
        if (model.cross()) {
            for (int s = -1; s <= 1; s += 2) {
                // The planes x = z and x = 1 - z
                double t = s < 0 ? (z - x) / (d[0] - d[2]) : (1 - z - x) / (d[0] + d[2]);
                double px = x + d[0] * t;
                double py = y + d[1] * t;
                if (t > from && t < best && px >= 0 && px < 1 && py >= 0 && py < 1 && opaque(model.side(), px, 1 - py)) {
                    best = t;
                    set(strike, t, 1, px, 1 - py);
                }
            }
            return best < Double.MAX_VALUE;
        }
        for (double[] b : model.boxes()) {
            double near = from;
            double far = Double.MAX_VALUE;
            int axis = -1;
            double[] o = {x, y, z};
            for (int i = 0; i < 3; i++) {
                double a = (b[i] - o[i]) / d[i];
                double c = (b[i + 3] - o[i]) / d[i];
                if (Math.min(a, c) > near) {
                    near = Math.min(a, c);
                    axis = i;
                }
                far = Math.min(far, Math.max(a, c));
            }
            if (axis < 0 || near >= far || near >= best) {
                continue;
            }
            double px = clamp(x + d[0] * near);
            double py = clamp(y + d[1] * near);
            double pz = clamp(z + d[2] * near);
            double u = axis == 0 ? pz : px;
            double v = axis == 1 ? pz : 1 - py;
            if (opaque(axis == 1 ? model.top() : model.side(), u, v)) {
                best = near;
                set(strike, near, axis == 1 ? d[1] < 0 ? 1 : 0 : axis == 2 ? 2 : 4, u, v);
            }
        }
        return best < Double.MAX_VALUE;
    }

    private static void set(Strike strike, double t, int face, double u, double v) {
        strike.t = t;
        strike.face = face;
        strike.u = u;
        strike.v = v;
    }

    private static boolean opaque(int[] texture, double u, double v) {
        return (texture[Math.min(15, (int) (clamp(u) * 16)) + Math.min(15, (int) (clamp(v) * 16)) * 16] >>> 24) > 90;
    }

    private static double clamp(double v) {
        return Math.max(0, Math.min(1, v));
    }
}
