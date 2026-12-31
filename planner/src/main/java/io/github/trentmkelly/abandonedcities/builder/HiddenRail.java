package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Street.Vec;
import io.github.trentmkelly.abandonedcities.planner.Subway.Station;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The line that is on no map: from a platform below one of the ordinary city's stations, down to the gate of the hidden city. The way to
 * that platform is a hatch at the foot of the station's stairs.
 */
final class HiddenRail {

    /** Half the width of the halls at both ends, and of the track bed in them. */
    private static final double HALL = 7.5;
    private static final double BED = 3.6;
    private static final int HALL_LENGTH = 30;
    private static final int HALL_HEIGHT = 7;
    /** Room at the very end of a hall, behind the bend of the rails. */
    private static final int LOBBY = 8;
    /** The tunnel is a tube that was melted into the rock. */
    private static final double TUBE = 4.4;
    /** Rock between this line and everything else that runs below the city. */
    private static final int DEEPER = 12;
    private static final int LOWEST = -40;
    private static final int LAMPS = 26;
    /** How far to one side of the stairs the line begins. */
    private static final int ASIDE = 16;
    private static final int REACH = 14;
    private static final int SHAFT = SubwayBuilder.SHAFT;

    /** Steps below the open hatch before there is room to stand under the closed floor. */
    private static final int HATCH = 7;
    /** Distance from the gate at which a buried tunnel ends. */
    private static final int FALL = 44;

    private final Mood mood;
    private final HiddenCity city;
    private final Lines<HiddenRail> lines = new Lines<>(REACH);
    private final Map<Long, List<Rails.Rail>> railsByChunk = new HashMap<>();
    private final double length;
    /** Height of the rails at both ends. */
    private final int high;
    private final int low;
    private final int shaftX;
    private final int shaftZ;
    private final int shaftTop;
    private final int shaftBottom;
    private final boolean buried;
    /** Where the passage from the stairs meets the hall. */
    private final Vec landing;
    private final List<Rails.Rail> loop;

    /** Null if there is no gate. Where the ordinary city has no station to begin in, the tunnel ends below a rock fall instead. */
    static HiddenRail lay(HiddenCity city, HiddenSite site, Site host, Mood mood) {
        if (site.gate() == null) {
            return null;
        }
        Station station = host.layout.subway().stations().stream().filter(each -> host.subway.shaft(each) != null)
                .min(Comparator.comparingDouble(each -> Math.hypot(each.x() - city.x(), each.z() - city.z()))).orElse(null);
        return new HiddenRail(city, site.gate(), host.subway, station, mood);
    }

    private HiddenRail(HiddenCity city, HiddenLot gate, SubwayBuilder subway, Station station, Mood mood) {
        this.city = city;
        this.mood = mood;
        this.low = gate.ground;
        int[] back = gate.back();
        Vec end = new Vec(back[0] + 0.5 + back[2] * LOBBY, back[1] + 0.5 + back[3] * LOBBY);
        Vec approach = new Vec(end.x() + back[2] * 70.0, end.z() + back[3] * 70.0);
        Vec bend = new Vec(end.x() + back[2] * 36.0, end.z() + back[3] * 36.0);
        this.buried = station == null;
        List<Vec> corners;
        if (buried) {
            this.shaftX = 0;
            this.shaftZ = 0;
            this.shaftTop = 0;
            this.shaftBottom = 0;
            this.landing = null;
            this.high = low;
            corners = List.of(approach, bend, end);
        } else {
            int[] shaft = subway.shaft(station);
            this.shaftX = shaft[0];
            this.shaftZ = shaft[1];
            this.shaftTop = shaft[2];
            this.shaftBottom = shaft[3];
            double dx = approach.x() - shaftX;
            double dz = approach.z() - shaftZ;
            double far = Math.hypot(dx, dz);
            dx /= far;
            dz /= far;
            this.landing = new Vec(shaftX + 0.5 - dz * ASIDE, shaftZ + 0.5 + dx * ASIDE);
            // The last steps must not come down where the passage begins
            int side = Math.abs(dx) > Math.abs(dz) ? dx > 0 ? 2 : 0 : dz > 0 ? 3 : 1;
            this.high = depth(Math.max(LOWEST, Math.min(subway.lowest(), shaftBottom) - DEEPER), side);
            corners = List.of(new Vec(landing.x() - dx * 14, landing.z() - dz * 14), new Vec(landing.x() + dx * 40, landing.z() + dz * 40), approach, bend, end);
        }

        List<Vec> track = new ArrayList<>();
        List<Vec> directions = new ArrayList<>();
        for (int i = 0; i < corners.size(); i++) {
            Vec before = towards(corners, Math.max(0, i - 1));
            Vec after = towards(corners, Math.min(corners.size() - 2, i));
            double both = Math.hypot(before.x() + after.x(), before.z() + after.z());
            directions.add(new Vec((before.x() + after.x()) / both, (before.z() + after.z()) / both));
        }
        for (int i = 0; i < corners.size() - 1; i++) {
            Vec b = corners.get(i);
            Vec c = corners.get(i + 1);
            Vec from = directions.get(i);
            Vec to = directions.get(i + 1);
            double leg = Math.hypot(c.x() - b.x(), c.z() - b.z());
            // The long leg is straight, except close to its ends
            double pull = Math.min(leg, 90);
            int count = Math.max(3, (int) (leg / 8));
            for (int s = 0; s < count; s++) {
                double t = s / (double) count;
                track.add(new Vec(curve(b.x(), from.x() * pull, c.x(), to.x() * pull, t), curve(b.z(), from.z() * pull, c.z(), to.z() * pull, t)));
            }
        }
        track.add(end);
        double along = 0;
        for (int i = 1; i < track.size(); i++) {
            Lines.Segment<HiddenRail> segment = new Lines.Segment<>(this, i, track.get(i - 1).x(), track.get(i - 1).z(), track.get(i).x(), track.get(i).z(), along);
            lines.add(segment);
            along += segment.length();
        }
        this.length = along;
        this.loop = Rails.loop(track, (x, z) -> level(lines.nearest(x + 0.5, z + 0.5)), y -> false);
        for (Rails.Rail rail : loop) {
            if (buried && Math.hypot(rail.x() - end.x(), rail.z() - end.z()) > FALL) {
                continue;
            }
            railsByChunk.computeIfAbsent(key(rail.x() >> 4, rail.z() >> 4), k -> new ArrayList<>()).add(rail);
        }
    }

    /** How deep the stairs go: the first height from here down at which they do not end in front of the passage. */
    private int depth(int deep, int side) {
        int best = deep;
        int least = Integer.MAX_VALUE;
        for (int each = deep; each > deep - 8; each--) {
            int conflict = 0;
            for (int up = 0; up < 5; up++) {
                int step = Math.floorMod((shaftTop - 1 - (each + 1 + up)) * 2, 16);
                conflict += Math.abs(Math.IEEEremainder(step - (side * 4 + 2), 16)) < 4 ? 5 - up : 0;
            }
            if (conflict < least) {
                least = conflict;
                best = each;
            }
        }
        return best;
    }

    /** Direction from one corner to the next. */
    private static Vec towards(List<Vec> corners, int i) {
        double dx = corners.get(i + 1).x() - corners.get(i).x();
        double dz = corners.get(i + 1).z() - corners.get(i).z();
        double length = Math.hypot(dx, dz);
        return new Vec(dx / length, dz / length);
    }

    /** Hermite curve between two points with the given directions. */
    private static double curve(double b, double from, double c, double to, double t) {
        double t2 = t * t;
        double t3 = t2 * t;
        return (2 * t3 - 3 * t2 + 1) * b + (t3 - 2 * t2 + t) * from + (3 * t2 - 2 * t3) * c + (t3 - t2) * to;
    }

    private static long key(int cx, int cz) {
        return ((long) cx << 32) ^ (cz & 0xffffffffL);
    }

    List<Rails.Rail> loop() {
        return loop;
    }

    /** Where the hatch is: x, z and the height of the floor it lies in, or null if there is none. */
    int[] hatch() {
        return buried ? null : new int[]{shaftX, shaftZ, shaftBottom};
    }

    int platform() {
        return high;
    }

    private int level(Lines.Hit<HiddenRail> hit) {
        if (buried) {
            return low;
        }
        double flat = HALL_LENGTH + 14;
        double t = Math.clamp((hit.along() - flat) / (length - flat * 2), 0, 1);
        return (int) Math.round(high + (low - high) * t);
    }

    /** Whether some part of the line, or of the stairs down to it, is this close. */
    boolean isWithin(int x, int y, int z, int room) {
        if (!buried && Math.abs(x - shaftX) < room + ASIDE && Math.abs(z - shaftZ) < room + ASIDE && y > high - room && y < shaftTop + room) {
            return true;
        }
        for (int dx = -room; dx <= room; dx += room) {
            for (int dz = -room; dz <= room; dz += room) {
                Lines.Hit<HiddenRail> hit = lines.nearest(x + dx, z + dz);
                if (hit != null && Math.abs(hit.across()) < REACH && Math.abs(y - level(hit)) < room + HALL_HEIGHT) {
                    return true;
                }
            }
        }
        return false;
    }

    void build(Canvas canvas) {
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                Lines.Hit<HiddenRail> hit = lines.nearest(x + 0.5, z + 0.5);
                if (hit != null && Math.abs(hit.across()) < REACH) {
                    dig(canvas, x, z, hit);
                }
            }
        }
        if (!buried && Math.abs(shaftX - canvas.minX() - 8) < 40 && Math.abs(shaftZ - canvas.minZ() - 8) < 40) {
            passage(canvas);
            stairs(canvas);
        }
        for (Rails.Rail rail : railsByChunk.getOrDefault(key(canvas.minX() >> 4, canvas.minZ() >> 4), List.of())) {
            canvas.set(rail.x(), rail.y() - 2, rail.z(), "polished_deepslate");
            canvas.set(rail.x(), rail.y() - 1, rail.z(), rail.type() == Rails.Type.POWERED ? "redstone_block" : "polished_deepslate");
            canvas.set(rail.x(), rail.y(), rail.z(), rail.block(false));
            canvas.set(rail.x(), rail.y() + 1, rail.z(), Decay.AIR);
            canvas.set(rail.x(), rail.y() + 2, rail.z(), Decay.AIR);
        }
    }

    private void dig(Canvas canvas, int x, int z, Lines.Hit<HiddenRail> hit) {
        double fromStart = hit.along();
        double fromEnd = length - fromStart;
        if (buried && fromEnd > FALL + 8) {
            return;
        }
        double across = Math.abs(hit.across());
        // Beyond the last point of the line, the distance from it is no longer sideways
        double beyond = 0;
        Lines.Segment<HiddenRail> segment = hit.segment();
        boolean atEnd = fromEnd < 1e-6;
        if (atEnd || fromStart < 1e-6) {
            double dx = (segment.x2() - segment.x1()) / segment.length();
            double dz = (segment.z2() - segment.z1()) / segment.length();
            double px = x + 0.5 - (atEnd ? segment.x2() : segment.x1());
            double pz = z + 0.5 - (atEnd ? segment.z2() : segment.z1());
            beyond = Math.abs(px * dx + pz * dz);
            across = Math.abs(px * dz - pz * dx);
        }
        int level = level(hit);
        boolean hall = fromEnd < HALL_LENGTH || !buried && fromStart < HALL_LENGTH;
        int along = (int) Math.floor(fromStart);
        if (!hall) {
            tube(canvas, x, z, across, level, along);
            if (buried && across <= TUBE) {
                // Rubble in a slope up to the roof
                for (int y = level; y <= level + 7 && y - level < fromEnd - FALL + 5 * Rand.roll(city.luck(), x, 0, z); y++) {
                    double roll = Rand.roll(city.luck(), x, y, z);
                    canvas.set(x, y, z, roll < 0.5 ? "cobbled_deepslate" : roll < 0.8 ? "tuff" : "deepslate");
                }
            }
            return;
        }
        // The lobby ends exactly where the building begins
        double last = LOBBY + 0.5;
        if (across > HALL + 1 || beyond > last + (atEnd ? 0 : 1)) {
            return;
        }
        boolean wall = across > HALL || beyond > last;
        boolean bed = !wall && across < BED && beyond < 3.6;
        int height = HALL_HEIGHT - (across > HALL - 1.5 ? 2 : across > HALL - 3 ? 1 : 0);
        for (int y = level - 2; y <= level + HALL_HEIGHT + 1; y++) {
            int up = y - level;
            String block;
            if (up < 0) {
                block = bed && up == -1 ? "polished_deepslate" : "tuff_bricks";
            } else if (wall || up > height) {
                block = up == 3 ? "waxed_cut_copper" : up == 0 || up > height ? "polished_tuff" : "tuff_bricks";
            } else if (up == 0) {
                block = bed ? Decay.AIR : across < BED + 1 && beyond < 3.6 ? "waxed_cut_copper" : Math.floorMod(x + z, 2) == 0 ? "tuff_bricks" : "polished_tuff";
            } else {
                boolean pillar = across > 5 && across < 6 && along % 7 == 3 && beyond == 0;
                block = pillar ? up == height ? "chiseled_tuff_bricks" : "polished_tuff" : up == height && along % 7 == 0 && across < 1 ? lamp(x, y, z) : Decay.AIR;
            }
            canvas.set(x, y, z, block);
        }
    }

    private void tube(Canvas canvas, int x, int z, double across, int level, int along) {
        if (across > TUBE + 1.2) {
            return;
        }
        boolean ring = along % LAMPS < 2;
        for (int y = level - 2; y <= level + 7; y++) {
            double off = Math.hypot(across, y - level - 1.6);
            if (off > TUBE + 1.2) {
                continue;
            }
            boolean inside = off <= TUBE && y >= level;
            canvas.set(x, y, z, inside ? off > TUBE - 1 && along % LAMPS == 0 && y > level + 1 ? lamp(x, y, z) : Decay.AIR
                    : ring ? "waxed_cut_copper" : y < level ? "polished_deepslate" : Rand.roll(city.luck(), x, y, z) < 0.12 ? "black_stained_glass" : "smooth_basalt");
        }
        if (Math.abs(across) <= TUBE) {
            // Behind glass there is rock, whatever was there before
            for (int y = level + 5; y <= level + 8; y++) {
                if (!canvas.isSolid(x, y, z) && Math.hypot(across, y - level - 1.6) > TUBE + 1.2) {
                    canvas.set(x, y, z, "deepslate");
                }
            }
        }
    }

    private String lamp(int x, int y, int z) {
        return "waxed_copper_bulb[lit=" + (Rand.roll(city.luck(), x, y, z) < (mood.recent() ? 0.9 : 0.25)) + "]";
    }

    /** From the foot of the stairs to the platform. */
    private void passage(Canvas canvas) {
        Lines.Segment<HiddenRail> way = new Lines.Segment<>(this, 0, shaftX + 0.5, shaftZ + 0.5, landing.x(), landing.z(), 0);
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                Lines.Hit<HiddenRail> hit = Lines.hit(way, x + 0.5, z + 0.5);
                if (hit.along() > ASIDE - BED - 1 || hit.along() < 1 || Math.abs(hit.across()) > 2.6) {
                    continue;
                }
                boolean inShaft = Math.abs(x - shaftX) < SHAFT && Math.abs(z - shaftZ) < SHAFT;
                boolean inHall = hit.along() > ASIDE - HALL;
                for (int y = high; y <= high + 4 && !inShaft; y++) {
                    boolean open = Math.abs(hit.across()) < 1.6 && y > high && y < high + 4;
                    if (open || !inHall) {
                        canvas.set(x, y, z, open ? Decay.AIR : "tuff_bricks");
                    }
                }
            }
        }
    }

    /** The station's stairs go on below its lowest floor, and turn from the city's stone into another. */
    private void stairs(Canvas canvas) {
        int[][] spiral = SubwayBuilder.SPIRAL;
        for (int dx = -SHAFT; dx <= SHAFT; dx++) {
            for (int dz = -SHAFT; dz <= SHAFT; dz++) {
                int x = shaftX + dx;
                int z = shaftZ + dz;
                if (x < canvas.minX() || z < canvas.minZ() || x > canvas.minX() + 15 || z > canvas.minZ() + 15) {
                    continue;
                }
                int ring = Math.max(Math.abs(dx), Math.abs(dz));
                int step = -1;
                for (int i = 0; i < spiral.length; i++) {
                    step = spiral[i][0] == dx && spiral[i][1] == dz ? i : step;
                }
                canvas.set(x, high, z, "tuff_bricks");
                double nx = (landing.x() - shaftX) / ASIDE;
                double nz = (landing.z() - shaftZ) / ASIDE;
                boolean door = dx * nx + dz * nz > 2 && Math.abs(dx * nz - dz * nx) < 1.6;
                for (int y = high + 1; y < shaftBottom; y++) {
                    int below = shaftTop - 1 - y;
                    boolean old = y < shaftBottom - 4;
                    if (ring == SHAFT) {
                        if (y < shaftBottom - 1) {
                            canvas.set(x, y, z, door && y <= high + 3 ? Decay.AIR : old ? "tuff_bricks" : "white_concrete");
                        }
                    } else if (ring == 2) {
                        int turn = Math.floorMod(below * 2, spiral.length);
                        int ahead = Math.floorMod(step - turn, spiral.length);
                        String open = y < shaftBottom - 1 ? Decay.AIR : ahead <= HATCH ? "spruce_trapdoor[facing=" + (Math.abs(dx) == 2 ? dx > 0 ? "west" : "east" : dz > 0 ? "north" : "south") + ",half=top,open=true]" : "smooth_stone";
                        canvas.set(x, y, z, ahead == 0 ? old ? "polished_tuff" : "smooth_stone" : ahead == 1 ? old ? "polished_tuff_slab" : "smooth_stone_slab" : open);
                    } else {
                        canvas.set(x, y, z, ring == 1 ? old ? "tuff_bricks" : "light_gray_concrete" : old ? below % 9 == 4 ? "waxed_copper_bulb[lit=" + mood.recent() + "]" : "tuff_bricks" : "light_gray_concrete");
                    }
                }
            }
        }
        // Whoever came this way last left the carts where the next one can find them
        double dx = (landing.z() - shaftZ) / ASIDE;
        double dz = -(landing.x() - shaftX) / ASIDE;
        int x = (int) Math.floor(landing.x() - dx * 4 - (landing.x() - shaftX) / ASIDE * 6.4);
        int z = (int) Math.floor(landing.z() - dz * 4 - (landing.z() - shaftZ) / ASIDE * 6.4);
        canvas.container(x, high + 1, z, "chest[facing=north]", "hidden/platform");
    }
}
