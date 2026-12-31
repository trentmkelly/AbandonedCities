package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Outpost;

/** A {@link Design} across a highway. It lies on the road as it is, which may slope a little. */
final class Roadblock implements Camp {

    /** How far the land beside the road can be below it before a wreck would stand on nothing. */
    private static final int DEEPEST = 5;

    private final Outpost outpost;
    private final Designed design;
    private final int minX;
    private final int minZ;

    /**
     * @param level     height of the road's surface in its middle
     * @param eastWest  true if the road runs that way more than north and south
     */
    Roadblock(Outpost outpost, Design design, Skin skin, Decay decay, double level, boolean eastWest) {
        this.outpost = outpost;
        this.minX = outpost.x() - design.size / 2;
        this.minZ = outpost.z() - design.size / 2;
        // Drawn with the traffic coming from the south and the north, and it may come from either
        int turns = (eastWest ? 1 : 0) + (outpost.luck() % 2 == 0 ? 0 : 2);
        this.design = new Designed(outpost.luck(), design, skin, decay, minX, minZ, (int) Math.ceil(level - 0.25), turns, 0);
    }

    @Override
    public boolean covers(double along) {
        return along > outpost.from() - 3 && along < outpost.to() + 3;
    }

    @Override
    public void build(Canvas canvas) {
        int size = design.design.size;
        for (int x = Math.max(minX, canvas.minX()); x < Math.min(minX + size, canvas.minX() + 16); x++) {
            for (int z = Math.max(minZ, canvas.minZ()); z < Math.min(minZ + size, canvas.minZ() + 16); z++) {
                if (Math.hypot(x - outpost.x(), z - outpost.z()) > size / 2.0) {
                    continue;
                }
                int floor = design.floor();
                String first = design.blockAt(x, floor, z);
                boolean stands = first != null && !first.equals(Decay.AIR) && !first.startsWith(Design.LIFE);
                if (stands) {
                    // Half blocks of the road would leave a gap under it
                    canvas.set(x, floor - 1, z, "gray_concrete");
                    for (int y = floor - 2; y > floor - DEEPEST && !canvas.isSolid(x, y, z); y--) {
                        canvas.set(x, y, z, "stone");
                    }
                }
                for (int y = design.bottom(); y < design.top(); y++) {
                    String block = design.blockAt(x, y, z);
                    if (block != null && (y >= floor || !block.equals(Decay.AIR))) {
                        Designed.put(canvas, x, y, z, block);
                    }
                }
            }
        }
    }
}
