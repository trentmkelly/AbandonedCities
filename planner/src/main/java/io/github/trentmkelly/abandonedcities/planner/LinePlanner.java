package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayList;
import java.util.List;

/** Leads a power line from a great site to the edge of the city it was built for, with one corner at most. */
final class LinePlanner {

    /** Longer lines end somewhere on their way. */
    static final int LONGEST = 2600;
    private static final int SPAN = 58;
    /** How far a mast can be moved along the line to get out of the way of something. */
    private static final int SHIFT = 20;
    /** Between the last mast and the middle of what it leads to. */
    private static final int LAST_SPAN = 44;
    private static final int ROAD = 16;
    private static final int TOWN = 24;
    private static final int CITY = 60;
    /** Lines that are further aside than this turn a corner. */
    private static final int ASIDE = 90;

    private final Planner planner;
    private final GreatSite site;

    LinePlanner(Planner planner, GreatSite site) {
        this.planner = planner;
        this.site = site;
    }

    /** All masts in order, seen from the site, where the line leaves to the north. */
    List<GreatSite.Mast> plan() {
        City city = null;
        int most = LONGEST * 3;
        for (City other : planner.citiesIn(site.x() - most, site.z() - most, site.x() + most, site.z() + most)) {
            if (city == null || distance(other) < distance(city)) {
                city = other;
            }
        }
        if (city == null) {
            return List.of();
        }
        int[] goal = site.planned(city.x(), city.z());
        int edge = Planner.reach(city.radius()) + CITY;
        int startX = GreatSite.LINE_X;
        int startZ = GreatSite.LINE_Z;
        int aside = goal[0] - startX;
        boolean corner = Math.abs(aside) > ASIDE;
        // North until it is beside the city, then straight towards it. Or simply north until it is there
        int cornerZ = corner ? Math.min(startZ - SPAN * 2, goal[1]) : goal[1] + edge;
        List<GreatSite.Mast> masts = new ArrayList<>();
        int walked = 0;
        int z = startZ;
        while (z - SPAN > cornerZ + LAST_SPAN && walked < LONGEST) {
            z -= SPAN;
            walked += SPAN;
            if (!add(masts, startX, z, 0, -1, 0, city)) {
                return masts;
            }
        }
        if (!corner) {
            return end(masts, startX, z - LAST_SPAN, 0, walked, city);
        }
        int sign = aside < 0 ? -1 : 1;
        int turns = aside < 0 ? 3 : 1;
        int x = startX;
        int goalX = goal[0] - sign * edge;
        z -= SPAN / 2;
        while ((goalX - x) * sign > SPAN + LAST_SPAN && walked < LONGEST) {
            x += sign * SPAN;
            walked += SPAN;
            if (!add(masts, x, z, sign, 0, turns, city)) {
                return masts;
            }
        }
        return end(masts, x + sign * LAST_SPAN, z, turns, walked, city);
    }

    private List<GreatSite.Mast> end(List<GreatSite.Mast> masts, int x, int z, int turns, int walked, City city) {
        if (walked < LONGEST && walked > 0 && isFree(x, z, ROAD + 14, city)) {
            masts.add(new GreatSite.Mast(x, z, turns, true));
        }
        return masts;
    }

    /** False if the line cannot go on. */
    private boolean add(List<GreatSite.Mast> masts, int x, int z, int dx, int dz, int turns, City city) {
        for (int shift = 0; shift <= SHIFT; shift += 5) {
            for (int way = -1; way <= 1; way += 2) {
                int atX = x + dx * shift * way;
                int atZ = z + dz * shift * way;
                if (isFree(atX, atZ, ROAD, city)) {
                    masts.add(new GreatSite.Mast(atX, atZ, turns, false));
                    return true;
                }
            }
        }
        return false;
    }

    private boolean isFree(int plannedX, int plannedZ, int room, City goal) {
        int[] at = site.world(plannedX, plannedZ);
        int x = at[0];
        int z = at[1];
        if (planner.isRoadWithin(x, z, room)) {
            return false;
        }
        for (City city : planner.citiesTouching(x - room, z - room, x + room, z + room)) {
            if (city.cellX() != goal.cellX() || city.cellZ() != goal.cellZ() || Math.hypot((double) city.x() - x, (double) city.z() - z) < Planner.reach(city.radius()) + room) {
                return false;
            }
        }
        for (Town town : planner.townsTouching(x - room, z - room, x + room, z + room)) {
            if (Math.hypot((double) town.x() - x, (double) town.z() - z) < town.reach() + TOWN) {
                return false;
            }
        }
        return planner.sitesWithoutLines(x - room, z - room, x + room, z + room).stream().allMatch(other -> other.x() == site.x() && other.z() == site.z());
    }

    private double distance(City city) {
        return Math.hypot((double) city.x() - site.x(), (double) city.z() - site.z());
    }
}
