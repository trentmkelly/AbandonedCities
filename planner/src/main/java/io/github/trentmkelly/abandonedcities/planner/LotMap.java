package io.github.trentmkelly.abandonedcities.planner;

import java.util.List;

/** Who owns each patch of ground, on a grid of 2-block cells covering the whole plan. */
public final class LotMap {

    public static final int CELL = 2;

    static final short NOTHING = 0;
    static final short PAVEMENT = -1;
    /** Kept clear for a highway on its way out of the city. */
    static final short RESERVED = -2;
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

    /** True where a highway passes that the city did not turn into a street. */
    public boolean isReserved(int x, int z) {
        return cell(x, z) == RESERVED;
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

    /**
     * The cell that decides what is at this position. Usually the one it lies in, but along slanted edges the
     * corners of a cell belong to its neighbours, so that diagonals climb in steps of one block instead of two.
     */
    private int index(int x, int z) {
        int cx = Math.floorDiv(x - minX, CELL);
        int cz = Math.floorDiv(z - minZ, CELL);
        if (cx < 1 || cz < 1 || cx >= size - 1 || cz >= size - 1) {
            return -1;
        }
        int i = cx + cz * size;
        int sideX = Math.floorMod(x - minX, CELL) == 0 ? -1 : 1;
        int sideZ = Math.floorMod(z - minZ, CELL) == 0 ? -size : size;
        boolean corner = same(i + sideX, i + sideZ) && !same(i, i + sideX);
        // Without a slope running past it, this is the corner of something square and should stay sharp
        boolean slanted = same(i, i + sideX - sideZ) || same(i, i - sideX + sideZ);
        return corner && slanted ? i + sideX : i;
    }

    private boolean same(int a, int b) {
        return cells[a] == cells[b] && built[a] == built[b];
    }
}
