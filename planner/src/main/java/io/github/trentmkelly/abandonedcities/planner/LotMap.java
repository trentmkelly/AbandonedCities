package io.github.trentmkelly.abandonedcities.planner;

import java.util.List;

/** Who owns each patch of ground, on a grid of 2-block cells covering the whole plan. */
public final class LotMap {

    public static final int CELL = 2;

    static final short NOTHING = 0;
    static final short PAVEMENT = -1;
    /** Carriageways are stored as this minus the street kind. */
    static final short ROAD = -10;

    private final int minX;
    private final int minZ;
    private final int size;
    private final short[] cells;
    private final boolean[] built;
    private final List<Lot> lots;

    LotMap(int minX, int minZ, int size, short[] cells, boolean[] built, List<Lot> lots) {
        this.minX = minX;
        this.minZ = minZ;
        this.size = size;
        this.cells = cells;
        this.built = built;
        this.lots = List.copyOf(lots);
    }

    public List<Lot> lots() {
        return lots;
    }

    /** The lot at this position, or null on streets and outside the city. */
    public Lot lotAt(int x, int z) {
        short cell = cell(x, z);
        return cell > 0 ? lots.get(cell - 1) : null;
    }

    /** The street whose carriageway is here, or null. */
    public Street.Kind roadAt(int x, int z) {
        short cell = cell(x, z);
        return cell <= ROAD ? Street.Kind.values()[ROAD - cell] : null;
    }

    public boolean isPavement(int x, int z) {
        return cell(x, z) == PAVEMENT;
    }

    /** True if a building covers this position, as opposed to its garden or yard. */
    public boolean isBuilt(int x, int z) {
        int i = index(x, z);
        return i >= 0 && built[i];
    }

    private short cell(int x, int z) {
        int i = index(x, z);
        return i < 0 ? NOTHING : cells[i];
    }

    private int index(int x, int z) {
        int cx = Math.floorDiv(x - minX, CELL);
        int cz = Math.floorDiv(z - minZ, CELL);
        return cx < 0 || cz < 0 || cx >= size || cz >= size ? -1 : cx + cz * size;
    }
}
