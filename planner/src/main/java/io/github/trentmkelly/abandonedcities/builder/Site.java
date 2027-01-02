package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.CityLayout;
import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.Identity;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Street;

import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.atomic.AtomicReferenceArray;

/** One city, ready to be built: its layout plus everything worked out once and shared by all of its chunks. */
final class Site {

    /** How far the land may rise above what the plan expected before it counts as in the way, in blocks. */
    private static final double PEAK = 7;

    final long seed;
    final CityLayout layout;
    final Identity identity;
    final Palette palette;
    final Decay decay;
    final Ground ground;
    final Lines<Street> streets = new Lines<>(18);
    final StreetProps props;
    final SubwayBuilder subway;
    /** Both are null for cities under the open sky. */
    final Dress dress;
    final Ceiling ceiling;
    /** Null unless people still live here. */
    private Survivors survivors;

    private final Map<String, List<Design>> designs;
    /** In the order in which this city's parks use them, so that none appears twice before all have. */
    private final List<Design> monuments;
    private final AtomicReferenceArray<Optional<Designed>> centrepieces;
    private final Map<Lot, Integer> numbers = new IdentityHashMap<>();
    private final AtomicReferenceArray<Structure> buildings;
    private final AtomicReferenceArray<Spawners> spawners;

    Site(long worldSeed, CityLayout layout, Palette palette, Map<String, List<String>> worn, Map<String, List<Design>> designs, int damage) {
        this.designs = designs;
        this.layout = layout;
        this.identity = layout.plan().city().identity();
        this.palette = palette;
        this.seed = Rand.hash(worldSeed, layout.plan().city().x(), layout.plan().city().z());
        this.decay = new Decay(seed, identity.ending(), worn, damage);
        this.ground = new Ground(layout.plan(), Ground.isSunk(identity, damage));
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
        this.spawners = new AtomicReferenceArray<>(lots.size());
        this.centrepieces = new AtomicReferenceArray<>(lots.size());
        this.monuments = new ArrayList<>(designs.getOrDefault("park", List.of()));
        Rand rand = Rand.at(seed, "monuments", 0, 0);
        for (int i = monuments.size(); i > 1; i--) {
            Collections.swap(monuments, i - 1, rand.nextInt(i));
        }
        this.props = new StreetProps(this);
        this.subway = new SubwayBuilder(this);
        boolean underground = layout.cavern() != null;
        this.dress = underground ? new Dress(palette.road(), palette.grass(), decay.ending) : null;
        this.ceiling = underground ? new Ceiling(this, designs.getOrDefault("ceiling", List.of())) : null;
    }

    /** Called once, before anything is built. */
    Site settledBy(Survivors people) {
        survivors = people;
        return this;
    }

    Survivors survivors() {
        return survivors;
    }

    /** The building on this lot, or null if nothing stood there. */
    Structure structure(Lot lot) {
        if (lot == null || lot.storeys() <= 0) {
            return null;
        }
        int i = numbers.get(lot);
        Structure building = buildings.get(i);
        if (building == null) {
            // Two threads may both build it. They get the same result, so it does not matter which is kept.
            building = make(lot);
            buildings.set(i, building);
        }
        return building;
    }

    /**
     * Once everything is built: puts mob spawners into every building in this chunk, except where people live.
     *
     * @param count  how many for a building of ordinary size
     */
    void addSpawners(Canvas canvas, int count) {
        if (survivors != null) {
            return;
        }
        Set<Lot> here = Collections.newSetFromMap(new IdentityHashMap<>());
        for (int i = 0; i < 256; i++) {
            int x = canvas.minX() + i % 16;
            int z = canvas.minZ() + i / 16;
            if (layout.lots().isBuilt(x, z)) {
                here.add(layout.lots().lotAt(x, z));
            }
        }
        for (Lot lot : here) {
            Structure building = structure(lot);
            if (building != null) {
                spawners(lot, building, count).build(canvas);
            }
        }
    }

    Spawners spawners(Lot lot, Structure building, int count) {
        int i = numbers.get(lot);
        Spawners known = spawners.get(i);
        if (known == null || known.count() != count) {
            known = Spawners.in(building, seed, count);
            spawners.set(i, known);
        }
        return known;
    }

    /** The same, or null for buildings that were designed by hand. */
    Building building(Lot lot) {
        return structure(lot) instanceof Building building ? building : null;
    }

    private Structure make(Lot lot) {
        if (lot.landmark() >= 0) {
            CityPlan.Landmark landmark = layout.plan().landmarks().get(lot.landmark());
            // Without survivors, something ordinary stands where they would have had their commons
            List<Design> choices = survivors == null && landmark.type().id().equals("commons") ? List.of() : designs.getOrDefault(landmark.type().id(), List.of());
            int minX = landmark.x() - landmark.type().size() / 2;
            int minZ = landmark.z() - landmark.type().size() / 2;
            if (!choices.isEmpty() && isWhole(lot, minX, minZ, landmark.type().size())) {
                Rand rand = Rand.at(seed, "landmark design", lot.minX(), lot.minZ());
                Design design = choices.get(rand.nextInt(choices.size()));
                Skin skin = new Skin(palette, Skin.walls(palette, rand.nextInt(1 << 20)));
                return Designed.facingStreet(seed, design, skin, decay, palette, minX, minZ, layout.lots(), ground);
            }
        }
        return new Building(seed, layout.lots(), lot, ground, palette, decay, identity);
    }

    /** What stands in the middle of a park or square, or null if that is only a fountain. */
    Designed monument(Lot lot) {
        int i = numbers.get(lot);
        Optional<Designed> monument = centrepieces.get(i);
        if (monument == null) {
            monument = Optional.ofNullable(raise(lot, i));
            centrepieces.set(i, monument);
        }
        return monument.orElse(null);
    }

    private Designed raise(Lot lot, int number) {
        if (layout.plan().city().isTown()) {
            return null;
        }
        Rand rand = Rand.at(seed, "monument", lot.minX(), lot.minZ());
        boolean plaza = lot.use() == Lot.Use.PLAZA;
        List<Design> grand = designs.getOrDefault("plaza", List.of());
        if (plaza ? grand.isEmpty() : monuments.isEmpty() || rand.chance(0.25)) {
            return null;
        }
        int before = (int) layout.lots().lots().subList(0, number).stream().filter(other -> other.use() == Lot.Use.PARK).count();
        int middleX = plaza ? layout.plan().city().x() : (lot.minX() + lot.maxX()) / 2;
        int middleZ = plaza ? layout.plan().city().z() : (lot.minZ() + lot.maxZ()) / 2;
        List<Design> choices = plaza ? grand : monuments;
        int first = plaza ? rand.nextInt(grand.size()) : before;
        for (int n = 0; n < choices.size(); n++) {
            Design design = choices.get((first + n) % choices.size());
            int minX = middleX - design.size / 2;
            int minZ = middleZ - design.size / 2;
            Skin skin = new Skin(palette, Skin.walls(palette, rand.nextInt(1 << 20)));
            Designed monument = new Designed(seed, design, skin, decay, palette, minX, minZ,
                    (int) Math.round(ground.level(middleX + 0.5, middleZ + 0.5)), rand.nextInt(4), 0);
            // One block to walk around it. The round square may cut the corners off the paving, but nothing else.
            if (plaza ? standsOn(lot, monument, minX, minZ) : isWhole(lot, minX - 1, minZ - 1, design.size + 2)) {
                return monument;
            }
        }
        return null;
    }

    private boolean standsOn(Lot lot, Designed monument, int minX, int minZ) {
        for (int x = minX; x < minX + monument.design.size; x++) {
            for (int z = minZ; z < minZ + monument.design.size; z++) {
                if (layout.lots().lotAt(x, z) != lot && !monument.isOpen(x, z)) {
                    return false;
                }
            }
        }
        return true;
    }

    /** False if a street took a corner off the plot, which leaves too little space for a design. */
    private boolean isWhole(Lot lot, int minX, int minZ, int size) {
        for (int x = minX; x < minX + size; x++) {
            for (int z = minZ; z < minZ + size; z++) {
                if (layout.lots().lotAt(x, z) != lot) {
                    return false;
                }
            }
        }
        return true;
    }

    /**
     * Height of open land between the lots, given its natural height. Near water it eases back to its natural shape,
     * so that rivers keep their banks. Further inland any pond or cave mouth is filled in.
     */
    int landscaped(int x, int z, int natural) {
        double influence = ground.influence(x + 0.5, z + 0.5);
        if (influence <= 0) {
            return natural;
        }
        double planned = layout.plan().heightAt(x + 0.5, z + 0.5);
        // Where the land is wild, peaks can stand a hundred blocks above anything the plan knows of. The city took them down, banks or not
        double surface = layout.cavern() == null ? Math.min(natural, Math.max(planned + PEAK, seaLevel())) : natural;
        double above = planned - seaLevel();
        double dry = Math.max(0, Math.min(1, above / 6));
        double street = ground.level(x + 0.5, z + 0.5);
        double bank = surface + (Math.min(street, seaLevel() + above * 2 + 1) - surface) * dry * dry * (3 - 2 * dry);
        double level = bank + (street - bank) * ground.inland(x + 0.5, z + 0.5);
        return (int) Math.round(natural + (level - natural) * influence);
    }

    int seaLevel() {
        return layout.plan().seaLevel();
    }
}
