package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.builder.Canvas;
import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.Lettering;
import io.github.trentmkelly.abandonedcities.game.RawChunk;
import io.github.trentmkelly.abandonedcities.game.Resident;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Writes straight into a chunk that has terrain but no light, features or heightmaps yet. */
final class ChunkCanvas implements Canvas {

    private record Pos(int x, int y, int z) {
    }

    private record Life(Pos at, String kind, String job) {
    }

    private static final double[] MIDDLE = {0.5, 0.5};
    /** Half the width of a golem, in blocks. */
    private static final double GOLEM = 0.7;
    /** How far guards stray from their post, in blocks. */
    private static final int BEAT = 14;
    private static final int GOLEM_BEAT = 40;
    private static final String[] CATS = {"tabby", "black", "red", "siamese", "british_shorthair", "calico", "persian", "ragdoll", "white", "jellie"};
    private static final int PARROTS = 5;

    private final RawChunk chunk;
    private final long seed;
    private final int minX;
    private final int minZ;
    private final int[] surface = new int[256];
    private final String[] top = new String[256];
    /** Where blocks stand that hold more than their state. */
    private final Set<Pos> special = new HashSet<>();
    /** Whatever villagers will want to know about. */
    private final Map<Pos, BlockKind> sought = new HashMap<>();
    private final List<Life> lives = new ArrayList<>();
    /** Places right above something that makes water bubble. */
    private final List<Pos> bubbling = new ArrayList<>();

    ChunkCanvas(RawChunk chunk, long seed) {
        this.chunk = chunk;
        this.seed = seed;
        this.minX = chunk.chunkX() << 4;
        this.minZ = chunk.chunkZ() << 4;
        for (int i = 0; i < 256; i++) {
            int x = minX + i % 16;
            int z = minZ + i / 16;
            surface[i] = chunk.surface(x, z);
            BlockKind ground = chunk.at(x, surface[i] - 1, z);
            top[i] = ground.name();
            Blocks.learn(top[i], ground);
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
        return top[(x & 15) + (z & 15) * 16];
    }

    @Override
    public boolean isSolid(int x, int y, int z) {
        return isInside(x, y, z) && chunk.isSolid(x, y, z);
    }

    @Override
    public void set(int x, int y, int z, String block) {
        if (!isInside(x, y, z)) {
            return;
        }
        Blocks.Known entry = Blocks.known(block);
        BlockKind kind = entry.kind();
        chunk.set(x, y, z, kind);
        if (block.equals(Blocks.SOCKET)) {
            chunk.socket(x, y, z);
        }
        if (entry.wakes()) {
            chunk.wakeLater(x, y, z);
        }
        if (kind.bubbles()) {
            bubbling.add(new Pos(x, y + 1, z));
        }
        if (!special.isEmpty() && special.remove(new Pos(x, y, z))) {
            chunk.forgetMore(x, y, z);
        }
        if (kind.holdsMore()) {
            chunk.expectMore(x, y, z);
            special.add(new Pos(x, y, z));
        }
        if (kind.isSought()) {
            sought.put(new Pos(x, y, z), kind);
        } else if (!sought.isEmpty()) {
            sought.remove(new Pos(x, y, z));
        }
    }

    /**
     * Once everything is built, lets people move in, and tells the game where their beds and workplaces are. Water does not
     * start to bubble by itself either.
     */
    void settle() {
        for (Pos at : bubbling) {
            if (isInside(at.x, at.y, at.z) && chunk.at(at.x, at.y, at.z).isWater()) {
                chunk.wakeLater(at.x, at.y, at.z);
            }
        }
        sought.forEach((at, kind) -> chunk.announce(at.x, at.y, at.z, kind));
        for (Life one : lives) {
            String kind = Blocks.mob(one.kind);
            if (kind != null) {
                chunk.add(describe(one.at, kind, one.job));
            }
        }
    }

    private Resident describe(Pos at, String kind, String job) {
        Rand rand = Rand.at(seed, "life" + at.y, at.x, at.z);
        double[] spot = kind.equals("iron_golem") ? roomFor(at) : MIDDLE;
        float facing = (float) rand.between(0, 360);
        String holds = switch (kind) {
            case "pillager" -> "crossbow";
            case "vindicator" -> "iron_axe";
            default -> null;
        };
        boolean golem = kind.equals("iron_golem");
        String variant = switch (kind) {
            case "cat" -> CATS[rand.nextInt(CATS.length)];
            case "parrot" -> Integer.toString(rand.nextInt(PARROTS));
            default -> null;
        };
        return new Resident(at.x + spot[0], at.y, at.z + spot[1], facing, kind, job, holds, golem || holds != null ? new int[]{at.x, at.y, at.z} : null,
                golem ? GOLEM_BEAT : BEAT, variant);
    }

    /** Golems are wider than a block, so in the middle of one they may be stuck in the wall beside it. */
    private double[] roomFor(Pos at) {
        for (double[] spot : new double[][]{MIDDLE, {0, 0}, {1, 0}, {0, 1}, {1, 1}}) {
            boolean free = true;
            for (int dx = -1; dx <= 1; dx++) {
                for (int dz = -1; dz <= 1; dz++) {
                    boolean touches = dx + 1 > spot[0] - GOLEM && dx < spot[0] + GOLEM && dz + 1 > spot[1] - GOLEM && dz < spot[1] + GOLEM;
                    for (int up = 0; up < 3 && touches; up++) {
                        free &= !isSolid(at.x + dx, at.y + up, at.z + dz);
                    }
                }
            }
            if (free) {
                return spot;
            }
        }
        return MIDDLE;
    }

    @Override
    public void life(int x, int y, int z, String kind, String job) {
        if (isInside(x, y, z)) {
            lives.add(new Life(new Pos(x, y, z), kind, job));
        }
    }

    @Override
    public void spawner(int x, int y, int z, String kind) {
        String mob = Blocks.mob(kind);
        if (isInside(x, y, z) && mob != null) {
            set(x, y, z, "spawner");
            chunk.spawner(x, y, z, mob);
        }
    }

    @Override
    public void container(int x, int y, int z, String block, String loot) {
        if (isInside(x, y, z)) {
            set(x, y, z, block);
            chunk.fill(x, y, z, loot, Rand.at(seed, "loot" + y, x, z).nextLong());
        }
    }

    @Override
    public void text(double x, double y, double z, int side, double scale, int colour, String text) {
        if (isInside((int) Math.floor(x), (int) Math.floor(y), (int) Math.floor(z))) {
            chunk.add(new Lettering(x, y, z, side * 90 - 180, scale, colour, text));
        }
    }

    private boolean isInside(int x, int y, int z) {
        return x >> 4 == minX >> 4 && z >> 4 == minZ >> 4 && y >= chunk.minY() && y <= chunk.maxY();
    }
}
