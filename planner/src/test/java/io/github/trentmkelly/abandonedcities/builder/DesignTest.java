package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.LandmarkType;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import org.junit.jupiter.api.Test;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.Collectors;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class DesignTest {

    private static final int SMALLEST_ROOM = 8;
    private static final Set<String> HUTS = Set.of("villager_hut", "pillager_hut");
    private static final Set<String> MONUMENTS = Set.of("park", "plaza", "ceiling");

    @Test
    void everyDesignFitsItsPlot() {
        for (Realm realm : Realm.values()) {
            if (realm != Realm.END) {
                fits(realm);
            }
        }
        Map<String, Set<Integer>> sizes = Map.of("heart", Set.of(45), "great", Set.of(25, 27, 29, 31), "rim", Set.of(17, 19, 21), "dock", Set.of(29, 31, 33), "hanging", Set.of(17, 19, 21),
                "home_first", Set.of(11, 13, 15), "home_second", Set.of(11, 13, 15), "home_third", Set.of(11, 13, 15), "plaza", Set.of(9, 11, 13), "islet", Set.of(9, 11));
        Map<String, List<Design>> end = Design.all(Realm.END);
        assertEquals(sizes.keySet(), end.keySet());
        end.forEach((type, designs) -> designs.forEach(design -> assertTrue(sizes.get(type).contains(design.size) && design.bottom >= -24, design.id)));
    }

    private static void fits(Realm realm) {
        Map<String, Integer> sizes = Stream.concat(Catalog.of(realm).landmarks().stream(), Catalog.of(realm).townLandmarks().stream())
                .collect(Collectors.toMap(LandmarkType::id, LandmarkType::size));
        Design.all(realm).forEach((type, designs) -> {
            for (Design design : designs) {
                if (type.equals("ceiling")) {
                    assertTrue(design.size <= 88 && design.top <= 50, design.id + " is too big to hang from a roof");
                } else if (MONUMENTS.contains(type)) {
                    assertTrue(design.size <= 15, design.id + " is too big for a monument");
                } else if (HUTS.contains(type)) {
                    assertTrue(Set.of(7, 9, 11).contains(design.size) && design.names(0).stream().anyMatch(block -> block.startsWith(Design.LIFE)), design.id);
                } else if (type.equals("roadblock")) {
                    assertEquals(17, design.size, design.id);
                } else {
                    assertEquals(sizes.get(type), design.size, design.id);
                }
            }
        });
    }

    /** The game refuses blocks with a property written twice. */
    @Test
    void noBlockSetsAPropertyTwice() {
        Stream<List<Design>> drawn = Stream.of(Realm.values()).flatMap(realm -> Design.all(realm).values().stream());
        Stream.concat(drawn, Design.in(List.of("deep/", "hidden/", "site/")).values().stream()).flatMap(List::stream).forEach(design -> {
            for (String block : design.names(1)) {
                if (block != null && block.contains("[")) {
                    List<String> keys = Stream.of(block.substring(block.indexOf('[') + 1).split(",")).map(pair -> pair.split("=")[0]).toList();
                    assertEquals(Set.copyOf(keys).size(), keys.size(), design.id + ": " + block);
                }
            }
        });
    }

    @Test
    void turningAllTheWayRoundChangesNothing() {
        for (String block : List.of("oak_stairs[facing=east,half=top,shape=inner_left]", "oak_log[axis=x]", "rail[shape=ascending_west]", "rail[shape=south_east]",
                "glass_pane[east=true,west=true]", "stone_brick_wall[east=low,north=none,up=true]", "white_banner[rotation=7]", "ladder[facing=north]")) {
            String turned = block;
            for (int i = 0; i < 4; i++) {
                turned = Design.turned(turned, 1);
            }
            assertEquals(Set.of(block.split("[\\[\\],]")), Set.of(turned.split("[\\[\\],]")));
            assertEquals(Design.turned(Design.turned(block, 1), 1), Design.turned(block, 2));
        }
        assertEquals("oak_stairs[facing=south]", Design.turned("oak_stairs[facing=east]", 1));
    }

    /** Turned or not, whoever comes in at the front can get to nearly every room. */
    @Test
    void everyRoomCanBeReached() {
        explore(Realm.OVERWORLD, "red_brick");
    }

    @Test
    void everyRoomInTheNetherCanBeReached() {
        explore(Realm.NETHER, "nether_brick");
    }

    private static void explore(Realm realm, String material) {
        Palette palette = Palette.all(realm).get(material);
        Skin skin = new Skin(palette, Skin.walls(palette, 0));
        Map<String, Double> shares = new ConcurrentHashMap<>();
        Design.all(realm).values().stream().flatMap(List::stream).filter(design -> !MONUMENTS.contains(design.type)).parallel().forEach(design -> {
            shares.put(design.id, explored(design, skin, 0));
            assertEquals(shares.get(design.id), explored(design, skin, 1), 0.01, design.id + " changes when it is turned");
        });
        System.out.println("Share of each building that can be reached on foot: " + shares.entrySet().stream()
                .sorted(Map.Entry.comparingByValue()).map(entry -> "%s %.0f%%".formatted(entry.getKey(), entry.getValue() * 100))
                .collect(Collectors.joining(", ")));
        shares.values().removeIf(share -> share > 0.8);
        assertEquals(Map.of(), shares, "Too little of these can be reached");
    }

    /** The share of places with something overhead that can be walked to from the front. */
    private static double explored(Design design, Skin skin, int turns) {
        TestWorld world = new TestWorld(design, skin, turns);
        int last = design.size - 1;
        Set<Long> reached = world.walk(world.standingPlaces(turns == 0 ? design.entrance : -1, turns == 0 ? last + 1 : design.entrance, 0, 2));
        Set<Long> missed = new HashSet<>();
        int found = 0;
        for (int x = 0; x <= last; x++) {
            for (int z = 0; z <= last; z++) {
                int highest = design.top;
                while (highest > 0 && design.at(x, highest, z, turns) == null) {
                    highest--;
                }
                for (int feet = design.bottom * 2; feet <= highest * 2 - 4; feet++) {
                    if (world.stands(x, feet, z) && world.clear(x, z, feet, 4) && !world.at(x, Math.floorDiv(feet, 2), z).startsWith("lava")) {
                        if (reached.contains(TestWorld.key(x, feet, z))) {
                            found++;
                        } else {
                            missed.add(TestWorld.key(x, feet, z));
                        }
                    }
                }
            }
        }
        return found / (double) Math.max(1, found + rooms(missed));
    }

    /** How many of these places belong together in groups the size of a room. The rest are sills and the tops of cupboards. */
    private static int rooms(Set<Long> places) {
        int total = 0;
        while (!places.isEmpty()) {
            Deque<Long> open = new ArrayDeque<>(List.of(places.iterator().next()));
            places.removeAll(open);
            int size = 0;
            while (!open.isEmpty()) {
                long at = open.poll();
                size++;
                for (long side : new long[]{1L << 38, -(1L << 38), 1L << 12, -(1L << 12)}) {
                    for (int step = -2; step <= 2; step++) {
                        if (places.remove(at + side + step)) {
                            open.add(at + side + step);
                        }
                    }
                }
            }
            total += size >= SMALLEST_ROOM ? size : 0;
        }
        return total;
    }
}
