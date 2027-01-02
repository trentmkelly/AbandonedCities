package io.github.trentmkelly.abandonedcities.builder;

import com.google.gson.Gson;
import io.github.trentmkelly.abandonedcities.planner.Realm;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.stream.Collectors;

/**
 * A building or monument that was drawn block by block, with everything on its plot. Most of its blocks are roles, such
 * as {@code wall} or {@code roof_stairs}, for which each city has its own material; see {@link Skin}.
 *
 * <p>Plots are square and are drawn with their front to the south. Layer 0 is the ground itself, so whoever visits
 * stands on layer 1. The scripts that draw them, and a guide, are in the {@code designs} folder of the repository.
 */
final class Design {

    /** What the files hold. {@code cells} lists blocks by number, by x, then z, then y, as {@code number*repeats}. */
    private record Drawing(String name, String type, int size, int bottom, int height, int entrance, List<String> blocks, String cells,
                           int[] cliff, int sea, List<Mark> marks) {
    }

    /**
     * A place on the plot of a great site where something joins on, such as a power line, a railway or a tunnel.
     *
     * @param facing  the way out of the plot, or null
     */
    record Mark(String kind, int x, int y, int z, String facing, int number) {
    }

    private record Index(List<String> landmarks, List<String> monuments) {
    }

    /** Marks where somebody lives; what follows is the kind of creature and its job, as in {@code life:villager:farmer}. */
    static final String LIFE = "life:";
    /** Marks a place for one of the crystals that keep the sun of a hidden city alight; what follows is its number. */
    static final String SOCKET = "socket:";

    private static final String[] NAMES = {"north", "east", "south", "west"};

    final String id;
    final String name;
    /** The kind of landmark this can be. For monuments, where they belong. */
    final String type;
    final int size;
    /** The lowest layer, 0 unless something was dug into the ground. */
    final int bottom;
    /** The first layer above everything. */
    final int top;
    /** Where along the front visitors come in. */
    final int entrance;
    /** North of this row of a great site the land lies {@link #drop} layers lower. 0 if it does not. */
    final int cliff;
    final int drop;
    /** North of this row of a great site there is open sea up to layer 0. */
    final int sea;
    final List<Mark> marks;

    private final short[] cells;
    /** Block names for each number of clockwise quarter turns. The first is null, for nothing. */
    private final String[][] blocks = new String[4][];

    private Design(String id, Drawing drawing) {
        this.id = id;
        this.name = drawing.name;
        this.type = drawing.type;
        this.size = drawing.size;
        this.bottom = drawing.bottom;
        this.top = drawing.bottom + drawing.height;
        this.entrance = drawing.entrance;
        this.cliff = drawing.cliff == null ? 0 : drawing.cliff[0];
        this.drop = drawing.cliff == null ? 0 : drawing.cliff[1];
        this.sea = drawing.sea;
        this.marks = drawing.marks == null ? List.of() : List.copyOf(drawing.marks);
        this.cells = new short[size * size * drawing.height];
        int next = 0;
        for (String run : drawing.cells.split(" ")) {
            int star = run.indexOf('*');
            int repeats = star < 0 ? 1 : Integer.parseInt(run.substring(star + 1));
            Arrays.fill(cells, next, next + repeats, Short.parseShort(star < 0 ? run : run.substring(0, star)));
            next += repeats;
        }
        if (next != cells.length) {
            throw new IllegalArgumentException(id + " has " + next + " cells instead of " + cells.length);
        }
        for (int turns = 0; turns < 4; turns++) {
            blocks[turns] = new String[drawing.blocks.size() + 1];
            for (int i = 0; i < drawing.blocks.size(); i++) {
                blocks[turns][i + 1] = turned(drawing.blocks.get(i), turns);
            }
        }
    }

    static Design read(String id, Reader reader) {
        return new Design(id, new Gson().fromJson(reader, Drawing.class));
    }

    /** Every design that ships with the mod: buildings by the kind of landmark, monuments by the place they are meant for. */
    static Map<String, List<Design>> all(Realm realm) {
        return in(realm.hasTowns ? List.of(realm.folder, "town/", "outpost/") : List.of(realm.folder));
    }

    /** Everything in these folders, each of which ends with a slash. */
    static Map<String, List<Design>> in(List<String> folders) {
        Map<String, List<Design>> result = new HashMap<>();
        for (String folder : folders) {
            Index index = load(folder, "index", reader -> new Gson().fromJson(reader, Index.class));
            for (List<String> ids : List.of(index.landmarks, index.monuments)) {
                for (String id : ids) {
                    Design design = load(folder, id, reader -> read(id, reader));
                    result.computeIfAbsent(design.type, key -> new ArrayList<>()).add(design);
                }
            }
        }
        return result;
    }

    /** Every kind of block in it, after some clockwise quarter turns. */
    List<String> names(int turns) {
        return Arrays.asList(blocks[turns]).subList(1, blocks[turns].length);
    }

    /** True if this kind of creature lives there. */
    boolean houses(String creature) {
        return names(0).stream().anyMatch(block -> block.startsWith(LIFE + creature + ":"));
    }

    /** The loot tables of its chests. */
    Set<String> loot() {
        return names(0).stream().filter(block -> block.startsWith(Building.LOOT))
                .map(block -> Skin.nameOf(block).substring(Building.LOOT.length())).collect(Collectors.toSet());
    }

    private interface Parser<T> {
        T parse(Reader reader);
    }

    private static <T> T load(String folder, String name, Parser<T> parser) {
        String path = "/abandonedcities/builder/" + folder + "designs/" + name + ".json";
        try (Reader reader = new InputStreamReader(Objects.requireNonNull(Design.class.getResourceAsStream(path), path), StandardCharsets.UTF_8)) {
            return parser.parse(reader);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    /**
     * What was drawn at this position of the plot after some clockwise quarter turns, or null for nothing.
     *
     * @param x  from the west edge of the turned plot
     * @param z  from its north edge
     */
    String at(int x, int y, int z, int turns) {
        if (x < 0 || z < 0 || x >= size || z >= size || y < bottom || y >= top) {
            return null;
        }
        int last = size - 1;
        int dx = switch (turns) {
            case 1 -> z;
            case 2 -> last - x;
            case 3 -> last - z;
            default -> x;
        };
        int dz = switch (turns) {
            case 1 -> last - x;
            case 2 -> last - z;
            case 3 -> x;
            default -> z;
        };
        return blocks[turns][cells[dx + (dz + (y - bottom) * size) * size]];
    }

    /** The same block after some clockwise quarter turns. */
    static String turned(String block, int turns) {
        int bracket = block.indexOf('[');
        if (bracket < 0 || turns == 0) {
            return block;
        }
        List<String> result = new ArrayList<>();
        for (String pair : block.substring(bracket + 1, block.length() - 1).split(",")) {
            String key = pair.substring(0, pair.indexOf('='));
            String value = pair.substring(pair.indexOf('=') + 1);
            if (key.equals("axis") && turns % 2 == 1) {
                value = value.equals("x") ? "z" : value.equals("z") ? "x" : value;
            } else if (key.equals("rotation")) {
                value = String.valueOf((Integer.parseInt(value) + turns * 4) % 16);
            } else if (key.equals("shape") && (value.contains("th") || value.contains("st_") || value.endsWith("st"))) {
                value = turnedRail(value, turns);
            } else {
                key = turnedSide(key, turns);
                value = turnedSide(value, turns);
            }
            result.add(key + "=" + value);
        }
        return block.substring(0, bracket) + "[" + String.join(",", result) + "]";
    }

    private static String turnedRail(String shape, int turns) {
        if (shape.startsWith("ascending_")) {
            return "ascending_" + turnedSide(shape.substring(10), turns);
        }
        String[] sides = shape.split("_");
        String a = turnedSide(sides[0], turns);
        String b = turnedSide(sides[1], turns);
        // Names start with north or south, and straight ones with north or east
        boolean swap = a.equals("south") && b.equals("north") || a.equals("west") && b.equals("east")
                || (a.equals("east") || a.equals("west")) && (b.equals("north") || b.equals("south"));
        return swap ? b + "_" + a : a + "_" + b;
    }

    private static String turnedSide(String side, int turns) {
        for (int i = 0; i < 4; i++) {
            if (NAMES[i].equals(side)) {
                return NAMES[(i + turns) % 4];
            }
        }
        return side;
    }
}
