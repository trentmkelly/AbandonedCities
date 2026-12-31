package io.github.trentmkelly.abandonedcities.builder;

/** A chain of stone links, each as large as a cart, that keeps a small island from drifting away from a large one. */
record Tether(double x1, double y1, double z1, double x2, double y2, double z2, double sag) {

    private static final int LINK = 5;
    private static final double REACH = 2.2;

    void draw(Sketch s) {
        double length = Math.hypot(x2 - x1, z2 - z1);
        double dx = (x2 - x1) / length;
        double dz = (z2 - z1) / length;
        for (int x = s.minX; x < s.minX + 16; x++) {
            for (int z = s.minZ; z < s.minZ + 16; z++) {
                double u = (x + 0.5 - x1) * dx + (z + 0.5 - z1) * dz;
                double a = Math.abs((x + 0.5 - x1) * -dz + (z + 0.5 - z1) * dx);
                if (a > REACH || u < -4 || u > length + 4) {
                    continue;
                }
                double t = Math.clamp(u / length, 0, 1);
                double middle = y1 + (y2 - y1) * t - sag * 4 * t * (1 - t);
                double steep = ((y2 - y1) - sag * 4 * (1 - 2 * t)) / length;
                int number = (int) Math.floor(u / LINK);
                double in = u - number * LINK;
                boolean flat = (number & 1) == 0;
                boolean end = in < 1 || in >= LINK - 1;
                int thick = (int) Math.ceil(Math.abs(steep) * 0.7);
                for (int up = -2 - thick; up <= 2 + thick; up++) {
                    double off = Math.abs(up) - thick * 0.5;
                    boolean bar = flat ? off <= 0.6 && (a > 0.7 && a <= 1.7 || end && a <= 1.7) : a <= 0.6 && (off > 0.7 && off <= 1.7 || end && off <= 1.7);
                    if (bar) {
                        s.add(x, (int) Math.round(middle) + up, z, (number * 7 + x * 3 + z) % 23 == 0 ? "crying_obsidian" : "obsidian");
                    }
                }
            }
        }
    }
}
