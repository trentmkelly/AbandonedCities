package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Cavern;
import io.github.trentmkelly.abandonedcities.planner.NetherTerrain;
import io.github.trentmkelly.abandonedcities.planner.Planner;

/**
 * A chunk of the Nether. Hollows out the cavern of a city first, with a floor to build on. After that it looks to
 * everyone else like land under an open sky, and ordinary blocks become those of the Nether.
 */
final class Underworld implements Canvas {

    private static final int SEA = NetherTerrain.SEA;
    /** Thickness of the rock that is guaranteed above a cavern, so that things can hang from it. */
    private static final int SHELL = 5;
    /** How deep the ground is filled up where the Nether has a cave or a lava sea instead. */
    private static final int DEPTH = 44;

    private final Canvas rock;
    private final Planner planner;
    private final int[] surface = new int[256];
    /** First layer of the roof, or 0 where nothing was hollowed out. */
    private final int[] roof = new int[256];
    private final String[] top = new String[256];
    private Dress dress = Dress.PLAIN;

    Underworld(Canvas rock, Planner planner) {
        this.rock = rock;
        this.planner = planner;
    }

    /** Everything set from now on belongs to this city, or to none. */
    void enter(Site site) {
        dress = site == null ? Dress.PLAIN : site.dress;
    }

    void hollow(Site site) {
        enter(site);
        for (int i = 0; i < 256; i++) {
            int x = minX() + i % 16;
            int z = minZ() + i / 16;
            double open = site.layout.cavern().openness(x + 0.5, z + 0.5);
            if (open > 0) {
                hollow(site, i, x, z, open);
            }
        }
    }

    private void hollow(Site site, int i, int x, int z, double open) {
        Cavern cavern = site.layout.cavern();
        int floor = (int) Math.round(planner.heightAt(x, z));
        int above = cavern.roofAt(x + 0.5, z + 0.5, floor);
        if (above < floor + 3) {
            return;
        }
        surface[i] = floor;
        roof[i] = above;
        double patch = site.decay.area(x * 2.3, z * 2.3);
        double roll = site.decay.roll(x, 11, z);
        top[i] = floor < SEA ? patch > 0.55 ? "magma_block" : "blackstone"
                : patch > 0.66 ? "soul_soil" : patch < 0.3 ? "blackstone" : roll < 0.7 ? site.palette.grass() : "netherrack";
        // Towards the rim the ground becomes a ledge, where there is a cave to look into
        int bottom = floor - (int) (4 + (DEPTH - 4) * open);
        for (int y = floor - 1; y >= Math.max(5, bottom); y--) {
            if (y == floor - 1) {
                rock.set(x, y, z, top[i]);
            } else if (!rock.isSolid(x, y, z)) {
                rock.set(x, y, z, y < floor - 6 && patch < 0.45 ? "blackstone" : "netherrack");
            }
        }
        for (int y = floor; y < above; y++) {
            rock.set(x, y, z, y < SEA ? dress.of("water", y == SEA - 1) : Decay.AIR);
        }
        for (int y = above; y < above + SHELL; y++) {
            if (!rock.isSolid(x, y, z)) {
                rock.set(x, y, z, patch < 0.4 ? "blackstone" : "netherrack");
            }
        }
    }

    /** First layer of the rock above, or 0 where nothing was hollowed out. */
    int roof(int x, int z) {
        return roof[index(x, z)];
    }

    /** True if a road at this height would run into rock instead of through a cave. */
    boolean isBuried(int x, int y, int z) {
        int solid = 0;
        for (int above = 1; above <= 6; above++) {
            solid += rock.isSolid(x, y + above, z) ? 1 : 0;
        }
        return solid >= 3;
    }

    private static int index(int x, int z) {
        return (x & 15) + (z & 15) * 16;
    }

    @Override
    public boolean isOpen(int x, int z) {
        return roof[index(x, z)] > 0;
    }

    @Override
    public int minX() {
        return rock.minX();
    }

    @Override
    public int minZ() {
        return rock.minZ();
    }

    @Override
    public int surface(int x, int z) {
        return isOpen(x, z) ? surface[index(x, z)] : (int) Math.round(planner.heightAt(x, z));
    }

    @Override
    public String topBlock(int x, int z) {
        return isOpen(x, z) ? top[index(x, z)] : "netherrack";
    }

    @Override
    public boolean isSolid(int x, int y, int z) {
        return rock.isSolid(x, y, z);
    }

    @Override
    public void set(int x, int y, int z, String block) {
        String own = dress.of(block, y == SEA - 1);
        if (own != null && y < NetherTerrain.ROOF) {
            rock.set(x, y, z, own);
        }
    }

    @Override
    public void place(int x, int y, int z, String block) {
        String own = dress.drawn(block);
        if (own != null && y < NetherTerrain.ROOF) {
            rock.set(x, y, z, own);
        }
    }

    @Override
    public void spawner(int x, int y, int z, String kind) {
        rock.spawner(x, y, z, kind);
    }

    @Override
    public void container(int x, int y, int z, String block, String loot) {
        rock.container(x, y, z, block, "nether/" + loot);
    }
}
