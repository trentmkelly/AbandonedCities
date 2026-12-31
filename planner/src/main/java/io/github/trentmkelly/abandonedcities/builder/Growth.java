package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Rand;

/** A tree of the kind that grows without a sky: giant mushrooms, and ferns as tall as houses. */
record Growth(int x, int z, int ground, Kind kind, int height, double size, long luck) {

    enum Kind { FERN, BROWN_CAP, RED_CAP, AZALEA }

    /** @param room  0 for places where only something small fits */
    static Growth sprout(int x, int z, int ground, int room, Rand rand) {
        double roll = rand.nextDouble();
        if (room == 0) {
            return new Growth(x, z, ground, Kind.AZALEA, 3 + rand.nextInt(2), 2.2, rand.nextLong());
        }
        if (roll < 0.45) {
            return new Growth(x, z, ground, Kind.FERN, 9 + rand.nextInt(13), 5.5, rand.nextLong());
        }
        Kind kind = roll < 0.72 ? Kind.BROWN_CAP : roll < 0.86 ? Kind.RED_CAP : Kind.AZALEA;
        return new Growth(x, z, ground, kind, kind == Kind.AZALEA ? 5 : 6 + rand.nextInt(11), kind == Kind.AZALEA ? 3 : rand.between(3, 5.5), rand.nextLong());
    }

    void build(Canvas canvas, boolean lit, Mood mood) {
        boolean alive = lit || mood.recent();
        if (ground <= Hollow.WATER) {
            return;
        }
        switch (kind) {
            case FERN -> fern(canvas, alive);
            case AZALEA -> azalea(canvas, alive);
            default -> mushroom(canvas);
        }
    }

    private void fern(Canvas canvas, boolean alive) {
        for (int i = 1; i <= height; i++) {
            canvas.set(x, ground + i, z, "stripped_mangrove_log[axis=y]");
            if (i < 3) {
                for (int[] side : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                    canvas.set(x + side[0], ground + i, z + side[1], "mangrove_roots");
                }
            }
        }
        if (!alive) {
            return;
        }
        // Fronds that rise a little and then hang
        for (int n = 0; n < 9; n++) {
            double angle = n * Math.PI * 2 / 9 + Rand.roll(luck, n, 0, 0) * 0.4;
            double length = size + Rand.roll(luck, n, 1, 0) * 2;
            for (double d = 0.5; d <= length; d += 0.5) {
                int fx = x + (int) Math.round(Math.cos(angle) * d);
                int fz = z + (int) Math.round(Math.sin(angle) * d);
                int fy = ground + height + (int) Math.round(1.6 * Math.sin(Math.min(Math.PI, d / length * 3.6)) - Math.pow(d / length, 3) * 3.4);
                canvas.set(fx, fy, fz, "jungle_leaves[persistent=true]");
            }
        }
        canvas.set(x, ground + height + 1, z, "jungle_leaves[persistent=true]");
    }

    private void azalea(Canvas canvas, boolean alive) {
        for (int i = 1; i < height; i++) {
            canvas.set(x, ground + i, z, "oak_log[axis=y]");
        }
        for (int dx = -3; dx <= 3 && alive; dx++) {
            for (int dy = -1; dy <= 2; dy++) {
                for (int dz = -3; dz <= 3; dz++) {
                    double roll = Rand.roll(luck, dx, dy, dz);
                    if (Math.hypot(Math.hypot(dx, dz), dy * 1.5) < size - 0.4 + roll * 0.7 && (dx != 0 || dz != 0 || dy > 0)) {
                        canvas.set(x + dx, ground + height + dy, z + dz, roll < 0.3 ? "flowering_azalea_leaves[persistent=true]" : "azalea_leaves[persistent=true]");
                    }
                }
            }
        }
    }

    private void mushroom(Canvas canvas) {
        boolean red = kind == Kind.RED_CAP;
        for (int i = 1; i < height; i++) {
            canvas.set(x, ground + i, z, "mushroom_stem");
        }
        int reach = (int) Math.ceil(size);
        for (int dx = -reach; dx <= reach; dx++) {
            for (int dz = -reach; dz <= reach; dz++) {
                double off = Math.hypot(dx, dz);
                if (off > size) {
                    continue;
                }
                // A shell without anything inside, which hangs down at its rim
                int rise = (int) Math.round(Math.sqrt(Math.max(0, 1 - off * off / (size * size))) * (red ? size * 0.9 : 1.6));
                int rim = off > size - 1.2 ? red ? 2 : 1 : 0;
                for (int y = rise - rim; y <= rise; y++) {
                    canvas.set(x + dx, ground + height + y, z + dz, red ? "red_mushroom_block" : "brown_mushroom_block");
                }
                if (off < size - 1 && Rand.roll(luck, dx, 9, dz) < 0.1) {
                    canvas.set(x + dx, ground + height + rise - 1, z + dz, "shroomlight");
                }
            }
        }
    }
}
