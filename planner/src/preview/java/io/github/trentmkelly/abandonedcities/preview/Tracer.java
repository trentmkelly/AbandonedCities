package io.github.trentmkelly.abandonedcities.preview;

import java.awt.image.BufferedImage;
import java.util.regex.Pattern;
import java.util.stream.IntStream;

/** A small ray tracer for blocks, with sunlight, shadows and haze. */
public final class Tracer {

    private static final double FAR = Integer.getInteger("far", 420);
    private static final int[] SUN = {52, 80, 34};

    /** Radius of the lamp in a cavern, without its shutters. */
    private static final double LAMP = 11.7;
    private static final Pattern GLOWS = Pattern.compile("froglight|shroomlight|lit=true|glowstone|lantern|end_rod");

    /** What is above and around everything. */
    public enum Sky {
        DAY(0), NETHER(0x4a1712), CAVERN(0x2b221a), END(0x1c1426);

        /** The only colour of it, unless it is the one of a day. */
        final int colour;

        Sky(int colour) {
            this.colour = colour;
        }
    }

    public interface World {
        Chunk chunk(int cx, int cz);
    }

    /** A column of 16 by 16 blocks, as numbers handed out by {@link Blocks#id}. */
    public interface Chunk {
        short at(int x, int y, int z);
    }

    private final Blocks blocks;
    private final int bottom;
    private final int top;
    private final World world;
    private final Sky sky;
    /** Where the light of a cavern hangs, or null under the open sky. */
    private final double[] lamp;

    /** Nothing may stand below {@code bottom} or at {@code top} and above. */
    public Tracer(Blocks blocks, int bottom, int top, World world) {
        this(blocks, bottom, top, world, Sky.DAY, null);
    }

    public Tracer(Blocks blocks, int bottom, int top, World world, Sky sky, double[] lamp) {
        this.sky = sky;
        this.lamp = lamp;
        this.blocks = blocks;
        this.bottom = bottom;
        this.top = top;
        this.world = world;
    }

    /** Yaw 0 looks south and 90 looks west; positive pitch looks down. */
    public BufferedImage photograph(int width, int height, double x, double y, double z, double yaw, double pitch) {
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
        int[] texture;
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
            int pixel = strike.texture[Math.min(15, (int) (strike.u * 16)) + Math.min(15, (int) (strike.v * 16)) * 16];
            double light = new double[]{0.5, 1, 0.82, 0.82, 0.66, 0.66}[strike.face];
            double hx = x + d[0] * strike.t;
            double hy = y + d[1] * strike.t;
            double hz = z + d[2] * strike.t;
            double sunLength = Math.sqrt(SUN[0] * SUN[0] + SUN[1] * SUN[1] + SUN[2] * SUN[2]);
            double[] sun = {SUN[0] / sunLength, SUN[1] / sunLength, SUN[2] / sunLength};
            if (lamp != null) {
                light = GLOWS.matcher(model.name()).find() ? 1.1 : light * lampLight(hx, hy, hz);
            } else if (sky == Sky.END) {
                light = GLOWS.matcher(model.name()).find() ? 1.15 : light * 0.9;
            } else if (sky != Sky.NETHER && cast(hx, hy, hz, sun, 0.02, 160, new Strike(), true) != null) {
                light *= 0.55;
            }
            double haze = Math.min(1, Math.pow(strike.t / FAR, 1.8));
            double solid = model.opacity() * left;
            int behind = sky(d);
            for (int i = 0; i < 3; i++) {
                int shift = 16 - i * 8;
                colour[i] += solid * ((pixel >> shift & 255) * light * (1 - haze) + (behind >> shift & 255) * haze);
            }
            left -= solid;
            t = strike.t + (model.opacity() < 1 ? 1.0 : 0.001);
        }
        int behind = sky(d);
        int rgb = 0;
        for (int i = 0; i < 3; i++) {
            rgb = rgb << 8 | (int) Math.min(255, colour[i] + left * (behind >> 16 - i * 8 & 255));
        }
        return rgb;
    }

    /** Brighter where nothing stands between here and the lamp, closed shutters included. */
    private double lampLight(double x, double y, double z) {
        double[] d = {lamp[0] - x, lamp[1] - y, lamp[2] - z};
        double distance = Math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]);
        for (int i = 0; i < 3; i++) {
            d[i] = d[i] / distance + 1e-9;
        }
        return distance > LAMP && cast(x, y, z, d, 0.02, distance - LAMP, new Strike(), true) != null ? 0.45 : 1;
    }

    private int sky(double[] d) {
        if (sky != Sky.DAY) {
            return sky.colour;
        }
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
        int chunkX = 0;
        int chunkZ = 0;
        while (t < to) {
            if (by >= top && d[1] >= 0 || by < bottom) {
                return null;
            }
            if (chunk == null || bx >> 4 != chunkX || bz >> 4 != chunkZ) {
                chunkX = bx >> 4;
                chunkZ = bz >> 4;
                chunk = world.chunk(chunkX, chunkZ);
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
                if (t > from && t < best && px >= 0 && px < 1 && py >= 0 && py < 1 && opaque(model.faces()[0][2], px, 1 - py)) {
                    best = t;
                    set(strike, t, 1, model.faces()[0][2], px, 1 - py);
                }
            }
            return best < Double.MAX_VALUE;
        }
        for (int n = 0; n < model.boxes().length; n++) {
            double[] b = model.boxes()[n];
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
            int face = axis == 1 ? d[1] < 0 ? 1 : 0 : axis == 2 ? d[2] > 0 ? 2 : 3 : d[0] > 0 ? 4 : 5;
            int[] texture = model.faces()[n][face];
            if (opaque(texture, u, v)) {
                best = near;
                set(strike, near, face, texture, u, v);
            }
        }
        return best < Double.MAX_VALUE;
    }

    private static void set(Strike strike, double t, int face, int[] texture, double u, double v) {
        strike.t = t;
        strike.texture = texture;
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
