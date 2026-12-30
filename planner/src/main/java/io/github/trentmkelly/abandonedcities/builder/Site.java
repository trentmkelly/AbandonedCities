package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.CityLayout;
import io.github.trentmkelly.abandonedcities.planner.Identity;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Street;

import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicReferenceArray;

/** One city, ready to be built: its layout plus everything worked out once and shared by all of its chunks. */
final class Site {

    final long seed;
    final CityLayout layout;
    final Identity identity;
    final Palette palette;
    final Decay decay;
    final Ground ground;
    final Lines<Street> streets = new Lines<>(18);
    final StreetProps props;
    final SubwayBuilder subway;

    private final Map<Lot, Integer> numbers = new IdentityHashMap<>();
    private final AtomicReferenceArray<Building> buildings;

    Site(long worldSeed, CityLayout layout, Palette palette, Map<String, List<String>> worn) {
        this.layout = layout;
        this.identity = layout.plan().city().identity();
        this.palette = palette;
        this.seed = Rand.hash(worldSeed, layout.plan().city().x(), layout.plan().city().z());
        this.decay = new Decay(seed, identity.ending(), worn);
        this.ground = new Ground(layout.plan(), identity.has("flood"));
        for (Street street : layout.streets()) {
            double along = 0;
            for (int i = 1; i < street.points().size(); i++) {
                Street.Vec a = street.points().get(i - 1);
                Street.Vec b = street.points().get(i);
                Lines.Segment<Street> segment = new Lines.Segment<>(street, i, a.x(), a.z(), b.x(), b.z(), along);
                streets.add(segment);
                along += segment.length();
            }
        }
        List<Lot> lots = layout.lots().lots();
        for (int i = 0; i < lots.size(); i++) {
            numbers.put(lots.get(i), i);
        }
        this.buildings = new AtomicReferenceArray<>(lots.size());
        this.props = new StreetProps(this);
        this.subway = new SubwayBuilder(this);
    }

    /** The building on this lot, or null if nothing stood there. */
    Building building(Lot lot) {
        if (lot == null || lot.storeys() <= 0) {
            return null;
        }
        int i = numbers.get(lot);
        Building building = buildings.get(i);
        if (building == null) {
            // Two threads may both build it. They get the same result, so it does not matter which is kept.
            building = new Building(seed, layout.lots(), lot, ground, palette, decay, identity);
            buildings.set(i, building);
        }
        return building;
    }

    /**
     * Height of open land between the lots, given its natural height. Near water it eases back to its natural shape,
     * so that rivers keep their banks. Further inland any pond or cave mouth is filled in.
     */
    int landscaped(int x, int z, int surface) {
        double influence = ground.influence(x + 0.5, z + 0.5);
        if (influence <= 0) {
            return surface;
        }
        double above = layout.plan().heightAt(x + 0.5, z + 0.5) - seaLevel();
        double dry = Math.max(0, Math.min(1, above / 6));
        double street = ground.level(x + 0.5, z + 0.5);
        double bank = surface + (Math.min(street, seaLevel() + above * 2 + 1) - surface) * dry * dry * (3 - 2 * dry);
        double level = bank + (street - bank) * ground.inland(x + 0.5, z + 0.5);
        return (int) Math.round(surface + (level - surface) * influence);
    }

    int seaLevel() {
        return layout.plan().seaLevel();
    }
}
