package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.GreatSite;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.IntBinaryOperator;

/**
 * Where everything stands on one kind of great site. All positions are blocks from its middle, with the front in the south; the site is
 * turned as a whole later on.
 */
final class GreatPlan {

    enum Surface { ROAD, TRACK, PATH, RAILS }

    /** A way through the land as it is, which bends at each of these points. */
    record Trail(int[]... points) {
    }

    /**
     * A design on its plot.
     *
     * @param minX   its lowest corner
     * @param turns  clockwise quarter turns, in addition to those of the site
     * @param up     how much higher than the rest of the site it stands
     * @param wild   whether the land around it was left as it was, as far as possible
     */
    record Plot(Design design, int minX, int minZ, int turns, int up, boolean wild) {

        int middleX() {
            return minX + design.size / 2;
        }

        int middleZ() {
            return minZ + design.size / 2;
        }

        Design.Mark mark(String kind, int number, String facing) {
            return design.marks.stream().filter(mark -> mark.kind().equals(kind) && mark.number() == number && (facing == null || facing.equals(mark.facing())))
                    .findFirst().orElseThrow(() -> new IllegalArgumentException(design.id + " has no " + kind + " " + number));
        }
    }

    /** Level ground with something on it that leads from one place to another, along one axis. */
    record Lane(Surface surface, int minX, int minZ, int maxX, int maxZ) {

        boolean isEastWest() {
            return maxX - minX > maxZ - minZ;
        }
    }

    /**
     * Goes on with whatever a design has at a mark on its edge, straight ahead.
     *
     * @param length  in blocks
     * @param rise    how much higher the end is
     * @param side    how far it reaches to each side of the mark
     * @param below   the lowest layer that belongs to it, from the mark
     * @param above   the highest one
     */
    record Stretch(Plot from, Design.Mark mark, int length, int rise, int side, int below, int above, Ending ending) {
    }

    /** What a {@link Stretch} looks like at its far end, and under it. */
    enum Ending {
        /** It simply meets something. */
        OPEN,
        /** It stands on legs on its way. */
        LEGS,
        /** It goes into the ground. */
        ELBOW,
        /** Its roof came down. */
        CAVE_IN
    }

    /** A cable between two marks. */
    record Wire(Plot from, Design.Mark start, Plot to, Design.Mark end) {
    }

    /** Something that hangs from a cable, far above the land. {@code y} is the height of its floor above that of the site. */
    record Hanging(Design design, int x, int y, int z) {
    }

    /** An oval basin that is filled to the brim. */
    record Pond(int x, int z, int radiusX, int radiusZ, int depth) {
    }

    final List<Plot> plots = new ArrayList<>();
    final List<Lane> lanes = new ArrayList<>();
    final List<Stretch> stretches = new ArrayList<>();
    final List<Wire> wires = new ArrayList<>();
    final List<Trail> trails = new ArrayList<>();
    final List<Hanging> hanging = new ArrayList<>();
    /** These are null on most sites. */
    Pond pond;
    Pit pit;
    Ring ring;
    /** Whether whatever was filled in is sand. */
    boolean beach;

    private final Map<String, Design> designs;
    private final Rand rand;
    private final IntBinaryOperator land;

    /** @param land  how much higher the natural land is than the floor of the site, at any x and z */
    GreatPlan(GreatSite site, Map<String, Design> designs, IntBinaryOperator land) {
        this.land = land;
        this.designs = designs;
        this.rand = Rand.at(site.luck(), "great plan", 0, 0);
        switch (site.kind()) {
            case POWER_STATION -> powerStation(site);
            case MINE -> mine(site);
            case OBSERVATORY -> observatory();
            case SEA_PLATFORM -> seaPlatform();
            case LABORATORY -> laboratory();
            case LAUNCH_SITE -> launchSite();
            case PARK -> park();
            case GLASSHOUSES -> glasshouses();
            case DRILL -> drill();
            case WRECKS -> wrecks();
            case RESORT -> resort(site);
        }
    }

    private void powerStation(GreatSite site) {
        Plot reactor = plot("reactor_hall", -100, -32, 0);
        Plot turbine = plot("turbine_hall", -39, -32, 0);
        Plot yard = plot("switchyard", 40, -30, 0);
        for (int i = 0; i < 3; i++) {
            wires.add(new Wire(turbine, turbine.mark("wire", i, "east"), yard, yard.mark("wire", i, "west")));
        }
        Plot anchor = plot("pylon_anchor", GreatSite.LINE_X - 8, GreatSite.LINE_Z - 8, 0);
        conductors(yard, "north", anchor, "south");
        line(anchor, site.masts());
        Plot first = plot("cooling_tower", -96, -100, 0);
        Plot second = plot("cooling_tower_2", -30, -100, 0);
        for (Plot tower : List.of(first, second)) {
            stretch(tower, tower.mark("pipe", 0, "south"), 19, 0, 2, -2, 2, Ending.OPEN);
        }
        Plot intake = plot("power_intake", -140, -84, 0);
        pond = new Pond(-122, -104, 32, 36, 14);
        stretches.addAll(intake.design.marks.stream().filter(mark -> mark.kind().equals("pipe")).map(mark -> new Stretch(intake, mark, 7, 0, 2, -2, 2, Ending.ELBOW)).toList());
        stretch(intake, intake.mark("tunnel", 0, "south"), 14, 0, 2, -1, 4, Ending.CAVE_IN);

        Plot control = plot("control_house", -30, 54, 0);
        plot("visitor_centre", -95, 54, 0);
        Plot gate = plot("power_gate", 36, 92, 0);
        lane(Surface.ROAD, -104, 39, 92, 45);
        lane(Surface.ROAD, gate.minX + 11, 46, gate.minX + 17, 91);
        lane(Surface.ROAD, gate.minX + 11, 121, gate.minX + 17, 134);
        lane(Surface.PATH, control.minX + 19, 46, control.minX + 21, 53);
        lane(Surface.PATH, reactor.minX + 29, 29, reactor.minX + 31, 38);
        lane(Surface.PATH, turbine.minX + 31, 33, turbine.minX + 33, 38);
        lane(Surface.PATH, yard.minX + 23, 19, yard.minX + 25, 38);
        lane(Surface.PATH, -76, 95, -74, 98);
        lane(Surface.PATH, -76, 99, -42, 101);
        lane(Surface.PATH, -44, 46, -42, 98);
        lane(Surface.PATH, -41, 77, -31, 79);
    }

    private void line(Plot anchor, List<GreatSite.Mast> masts) {
        Plot before = anchor;
        String leaves = "north";
        for (GreatSite.Mast mast : masts) {
            int ground = land.applyAsInt(mast.x(), mast.z());
            boolean far = Math.abs(mast.x() - before.middleX()) + Math.abs(mast.z() - before.middleZ()) > 84;
            String id = mast.last() ? "substation" : far ? "pylon_crossing" : List.of("pylon_tall", "pylon_tall", "pylon_tall_2", "pylon_tall_3").get(rand.nextInt(4));
            Plot next = plotOnLand(id, mast.x(), mast.z(), mast.turns());
            conductors(before, leaves, next, mast.last() ? "south" : null);
            before = next;
            leaves = null;
        }
    }

    private void conductors(Plot from, String leaves, Plot to, String arrives) {
        for (int i = 0; i < 6; i++) {
            wires.add(new Wire(from, from.mark("wire", i, leaves), to, to.mark("wire", i, arrives)));
        }
    }

    private void mine(GreatSite site) {
        pit = new Pit(0, -46, 100, site.luck());
        Plot crusher = plot("mine_crusher", -20, 30, 0);
        Plot loadout = plot("mine_loadout", -40, 98, 0);
        stretch(crusher, crusher.mark("belt", 0, "south"), 27, 8, 3, -1, 4, Ending.LEGS);
        plot("stone_arch", -12, -46 - 100 - 12, 2);
        plot("bucket_wheel", -39, -98, 2, -Pit.DEPTH);
        plot("haul_truck", 26, -14, 1, -Pit.DEPTH);
        Plot sump = plot("mine_sump", -166, -66, 0);
        stretch(sump, sump.mark("tunnel", 0, "east"), 40, 0, 2, -1, 3, Ending.OPEN);
        stretch(sump, sump.mark("tunnel", 0, "west"), 18, 0, 2, -1, 3, Ending.CAVE_IN);
        Plot workshop = plot("mine_workshop", 48, 62, 0);
        Plot office = plot("mine_office", 56, 119, 0);
        plot("haul_truck_2", 112, 70, 3);
        lane(Surface.TRACK, workshop.minX + 23, 57, workshop.minX + 33, 61);
        lane(Surface.TRACK, 24, 46, 127, 56);
        lane(Surface.TRACK, 117, -42, 127, 45);
        lane(Surface.TRACK, 102, -46, 127, -36);
        lane(Surface.TRACK, 102, -35, 112, -23);
        lane(Surface.TRACK, 107, 57, 121, 69);
        lane(Surface.ROAD, office.minX + 17, 160, office.minX + 23, 169);
        for (int row : new int[]{30, 43}) {
            lane(Surface.RAILS, -150, loadout.minZ + row - 1, -41, loadout.minZ + row + 1);
            lane(Surface.RAILS, 9, loadout.minZ + row - 1, 42, loadout.minZ + row + 1);
        }
        lane(Surface.PATH, -147, -25, -145, 60);
        lane(Surface.PATH, -147, 61, -21, 63);
    }

    private void observatory() {
        int row = -68;
        plot("dish", -118, row, 0);
        plot("dish_2", -68, row, 0);
        plot("dish", -18, row, 0);
        plot("dish", 32, row, 0);
        Plot level = plot("dish_level", 86, row, 0);
        plot("dish", -93, row - 56, 0);
        plot("dish_down", 7, row - 56, 0);
        plot("array_control", -43, 20, 0);
        Plot gate = plot("quiet_gate", -109, 96, 0);
        // The stone stands on a hill, exactly where the dish looks
        plot("far_marker", level.middleX() - 4, row + 32 + 118 - 2, 0, 33);
        lane(Surface.ROAD, -102, -30, 107, -24);
        lane(Surface.ROAD, -105, -23, -99, 95);
        lane(Surface.ROAD, -105, 113, -99, 134);
        lane(Surface.PATH, -20, -23, -18, 19);
        lane(Surface.PATH, -98, 39, -44, 41);
    }

    private void laboratory() {
        ring = new Ring(0, 18, 50, 60);
        int half = ring.half();
        int north = ring.z() - half - 31;
        plot("ring_hall", -30, north, 0);
        // The ring passes the door at the foot of each shed
        int inside = half - 17;
        for (int aside : new int[]{-32, 32}) {
            plot("ring_shed", aside - 7, ring.z() + inside, 0);
            plot(aside < 0 ? "ring_shed_2" : "ring_shed", inside, ring.z() + aside - 7, 3);
            plot("ring_shed", -inside - 14, ring.z() + aside - 7, 1);
        }
        Plot campus = plot("ring_campus", -99, north - 10, 0);
        lane(Surface.PATH, -42, north + 33, -31, north + 35);
        lane(Surface.ROAD, campus.minX + 25, campus.minZ + 57, campus.minX + 31, 139);
    }

    private void launchSite() {
        plot("launch_assembly", -37, -155, 0);
        Plot pad = plot("launch_pad", -39, 35, 0);
        stretch(pad, pad.mark("tunnel", 0, "south"), 14, 0, 2, -1, 3, Ending.CAVE_IN);
        Plot crawler = plot("launch_crawler", -18, -25, 0);
        // Its windows look at the pad
        Plot control = plot("launch_control", -125, 54, 1);
        Plot tanks = plot("launch_tanks", 72, 28, 0);
        stretch(tanks, tanks.mark("pipe", 0, "north"), 8, 0, 2, -2, 2, Ending.ELBOW);
        plot("launch_stand", 50, 117, 0);
        // Wide enough for what the crawler carries
        lane(Surface.TRACK, -7, -80, 7, crawler.minZ - 1);
        lane(Surface.TRACK, -7, crawler.minZ + crawler.design.size, 7, pad.minZ - 1);
        lane(Surface.ROAD, -130, -45, -8, -39);
        lane(Surface.ROAD, 8, -45, 125, -39);
        lane(Surface.ROAD, -66, -38, -60, 159);
        lane(Surface.PATH, control.minX + 41, control.minZ + 19, -67, control.minZ + 21);
        lane(Surface.PATH, 76, -38, 78, 27);
        lane(Surface.PATH, -59, 158, 71, 159);
    }

    private void park() {
        Plot coaster = plot("park_coaster", -47, -95, 0);
        plot("park_carousel", -12, 20, 0);
        plot("park_wheel", -94, 15, 0);
        plot("park_dark_ride", 42, 25, 0);
        plot("park_drop_tower", 72, -28, 0);
        plot("park_gate", -20, 96, 0);
        int middle = coaster.minZ + 47;
        lane(Surface.PATH, -2, 0, 2, 19);
        lane(Surface.PATH, -2, 45, 2, 67);
        lane(Surface.PATH, -2, 73, 2, 95);
        lane(Surface.PATH, -106, 68, 106, 72);
        lane(Surface.PATH, -106, middle - 1, -48, middle + 1);
        lane(Surface.PATH, -106, middle + 2, -102, 67);
        lane(Surface.PATH, 48, middle - 1, 106, middle + 1);
        lane(Surface.PATH, 102, middle + 2, 106, 67);
        lane(Surface.PATH, 80, -8, 82, -4);
        lane(Surface.PATH, 80, -3, 101, -1);
    }

    private void glasshouses() {
        List<String> kinds = new ArrayList<>(List.of("glasshouse", "glasshouse_2", "glasshouse_3", "glasshouse_4", "glasshouse", "glasshouse_2"));
        for (int i = 0; i < 6; i++) {
            plot(kinds.remove(rand.nextInt(kinds.size())), -101 + i % 3 * 52, -124 + i / 3 * 58, 0);
        }
        Plot hall = plot("packing_plant", -28, 22, 0);
        Plot boiler = plot("boiler_house", -84, 16, 0);
        stretch(boiler, boiler.mark("pipe", 0, "north"), 35, 0, 2, -2, 2, Ending.LEGS);
        plot("glasshouse_tended", 64, 2, 0);
        lane(Surface.PATH, -101, -76, 49, -72);
        lane(Surface.ROAD, -55, -16, 124, -10);
        lane(Surface.ROAD, -3, -9, 3, hall.minZ - 1);
        lane(Surface.ROAD, 115, -9, 121, 124);
        lane(Surface.PATH, 50, -76, 54, -17);
        lane(Surface.RAILS, -124, hall.minZ + 46, hall.minX - 1, hall.minZ + 48);
        lane(Surface.RAILS, hall.minX + 57, hall.minZ + 46, 112, hall.minZ + 48);
    }

    private void drill() {
        plot("drill_rig", -22, -22, 0);
        lane(Surface.TRACK, -5, 23, 5, 74);
        lane(Surface.TRACK, 6, 50, 50, 60);
        plot("haul_truck", 51, 47, 1);
    }

    private void wrecks() {
        beach = true;
        Plot bow = plot("freighter_bow", -22, 0, 0);
        plot("freighter_hold", -22, -45, 0);
        plot("freighter_stern", -22, -90, 0);
        plot("breakers_yard", -28, 62, 0);
        plot("wreck_windjammer", 48, -62, 0);
        plot("wreck_ferry", -96, -50, 0);
        plot("wreck_trawler", 40, 20, 0);
        plot("wreck_rowing_boats", -62, 30, 0);
        lane(Surface.TRACK, -32, bow.minZ - 19, -23, bow.minZ - 9);
        lane(Surface.TRACK, -36, bow.minZ - 19, -30, 61);
    }

    private void resort(GreatSite site) {
        Plot valley = plotOnLand("cable_valley", 40, -115, 2);
        Plot summit = plotOnLand("cable_summit", 40, 118, 0);
        Plot before = valley;
        double left = valley.up() + 14;
        for (int z : new int[]{-45, 30}) {
            double t = (z + 96) / 194.0;
            double line = left + (summit.up() + 10 - left) * t;
            int ground = land.applyAsInt(40, z);
            Plot mast = plotOnLand(line - ground > 26 ? "cable_mast" : "cable_mast_low", 40, z, 0);
            cables(before, before == valley, mast, false);
            before = mast;
        }
        cables(before, false, summit, false);
        cabin("cable_cabin", wires.get(2), 0.55);
        cabin("cable_cabin_2", wires.get(5), 0.4);

        Plot low = plotOnLand("ski_lift_end", -128, -60, 2);
        before = low;
        for (int z = -32; z <= 76; z += 27) {
            Plot mast = plotOnLand("ski_lift_mast", -128, z, 0);
            cables(before, before == low, mast, false);
            before = mast;
        }
        cables(before, false, plotOnLand("ski_lift_end", -128, 104, 0), false);

        plotOnLand("mountain_hotel", -52, -8, 0);
        plotOnLand("ski_jump", 117, 0, 0);
        plotOnLand("summit_restaurant", -22, 124, 0);
        plotOnLand("mountain_hut", 92, 124, 0);
        plotOnLand("ice_rink", -26, -124, 0);
        plotOnLand("chalet", 88, -130, 2);
        plotOnLand("chalet_2", 116, -104, 2);
        plotOnLand("chalet_3", -72, -98, 2);
        plotOnLand("chalet_4", -102, -128, 2);
        trails.add(new Trail(new int[]{-160, -106}, new int[]{-90, -112}, new int[]{-60, -116}, new int[]{-48, -92}, new int[]{0, -88}, new int[]{40, -90}, new int[]{70, -112}, new int[]{100, -118}, new int[]{160, -120}));
        trails.add(new Trail(new int[]{-48, -92}, new int[]{-104, -70}, new int[]{-108, 14}, new int[]{-97, 14}));
        trails.add(new Trail(new int[]{-6, 14}, new int[]{14, 20}, new int[]{14, 90}, new int[]{-22, 102}));
        trails.add(new Trail(new int[]{14, 90}, new int[]{30, 142}, new int[]{74, 142}, new int[]{92, 138}));
        trails.add(new Trail(new int[]{70, -112}, new int[]{74, -60}, new int[]{117, -44}));
    }

    /** Both ropes of a lift. Stations that were turned around have them the other way round. */
    private void cables(Plot from, boolean turned, Plot to, boolean turnedToo) {
        for (int i = 0; i < 2; i++) {
            wires.add(new Wire(from, from.mark("cable", turned ? 1 - i : i, null), to, to.mark("cable", turnedToo ? 1 - i : i, null)));
        }
    }

    private void cabin(String id, Wire wire, double share) {
        Design design = designs.get(id);
        int[] from = place(wire.from, wire.start);
        int[] to = place(wire.to, wire.end);
        int length = Math.abs(to[2] - from[2]);
        int step = (int) (length * share);
        double t = step / (double) length;
        // A rope sags where something hangs from it, and its cabin has to be exactly there
        int y = (int) Math.round(from[1] + (to[1] - from[1]) * t - GreatWorks.sag(length) * 4 * t * (1 - t));
        hanging.add(new Hanging(design, from[0], y - design.top + 2, from[2] + step));
    }

    /** Where a mark is, seen from the middle of the site and its floor. */
    private static int[] place(Plot plot, Design.Mark mark) {
        int half = plot.design.size / 2;
        int[] away = GreatSite.turn(mark.x() - half, mark.z() - half, plot.turns);
        return new int[]{plot.middleX() + away[0], plot.up - 1 + mark.y(), plot.middleZ() + away[1]};
    }

    /** By its middle, at the height of the land there. */
    private Plot plotOnLand(String id, int x, int z, int turns) {
        int half = designs.get(id).size / 2;
        Plot plot = new Plot(designs.get(id), x - half, z - half, turns, land.applyAsInt(x, z), true);
        plots.add(plot);
        return plot;
    }

    private void seaPlatform() {
        Plot great = plot("sea_platform", -64, -39, 0);
        plot("sea_platform_small", 39, -19, 0);
        stretch(great, great.mark("path", 0, "east"), 24, 0, 2, -2, 3, Ending.OPEN);
        plot("supply_ship", -50 + rand.nextInt(60), 58, rand.chance(0.5) ? 0 : 2);
    }

    // ---- Helpers

    private Plot plot(String id, int minX, int minZ, int turns) {
        return plot(id, minX, minZ, turns, 0);
    }

    private Plot plot(String id, int minX, int minZ, int turns, int up) {
        Design design = designs.get(id);
        if (design == null) {
            throw new IllegalArgumentException("No design called " + id);
        }
        Plot plot = new Plot(design, minX, minZ, turns, up, false);
        plots.add(plot);
        return plot;
    }

    private void lane(Surface surface, int minX, int minZ, int maxX, int maxZ) {
        lanes.add(new Lane(surface, minX, minZ, maxX, maxZ));
    }

    private void stretch(Plot from, Design.Mark mark, int length, int rise, int side, int below, int above, Ending ending) {
        stretches.add(new Stretch(from, mark, length, rise, side, below, above, ending));
    }
}
