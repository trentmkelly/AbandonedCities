package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.LandmarkType;
import org.junit.jupiter.api.Test;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.Collectors;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class DesignTest {

    private static final int SMALLEST_ROOM = 8;
    private static final Map<String, List<Design>> ALL = Design.all();
    private static final Palette BRICK = Palette.all().get("red_brick");
    private static final Skin SKIN = new Skin(BRICK, Skin.walls(BRICK, 0));

    @Test
    void everyDesignFitsItsPlot() {
        Map<String, Integer> sizes = Catalog.builtIn().landmarks().stream().collect(Collectors.toMap(LandmarkType::id, LandmarkType::size));
        ALL.forEach((type, designs) -> {
            for (Design design : designs) {
                if (Set.of("park", "plaza").contains(type)) {
                    assertTrue(design.size <= 15, design.id + " is too big for a monument");
                } else {
                    assertEquals(sizes.get(type), design.size, design.id);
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
        Map<String, Double> shares = new ConcurrentHashMap<>();
        ALL.values().stream().flatMap(List::stream).filter(design -> !Set.of("park", "plaza").contains(design.type)).parallel().forEach(design -> {
            shares.put(design.id, explored(design, 0));
            assertEquals(shares.get(design.id), explored(design, 1), 0.01, design.id + " changes when it is turned");
        });
        System.out.println("Share of each building that can be reached on foot: " + shares.entrySet().stream()
                .sorted(Map.Entry.comparingByValue()).map(entry -> "%s %.0f%%".formatted(entry.getKey(), entry.getValue() * 100))
                .collect(Collectors.joining(", ")));
        shares.values().removeIf(share -> share > 0.8);
        assertEquals(Map.of(), shares, "Too little of these can be reached");
    }

    /** The share of places with something overhead that can be walked to from the front. */
    private static double explored(Design design, int turns) {
        TestWorld world = new TestWorld(design, SKIN, turns);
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
                    if (world.stands(x, feet, z) && world.clear(x, z, feet, 4)) {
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
