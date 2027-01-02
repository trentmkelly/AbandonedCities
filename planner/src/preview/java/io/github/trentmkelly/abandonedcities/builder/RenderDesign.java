package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.Trait;
import io.github.trentmkelly.abandonedcities.preview.Blocks;
import io.github.trentmkelly.abandonedcities.preview.Tracer;

import javax.imageio.ImageIO;
import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.concurrent.ConcurrentHashMap;
import java.util.zip.ZipFile;

/** Takes pictures of one design on an empty street, new or ruined. */
public final class RenderDesign {

    private static final String DEEP = "deep/";
    private static final String HIDDEN = "hidden/";
    private static final String END = "end/";
    private static final int BOTTOM = -60;
    private static final int TOP = 130;
    /** Shows nothing but the design, to look at what lies below the ground. */
    private static final boolean BARE = Boolean.getBoolean("bare");

    private final Realm realm;
    /** On the bed of the sea, but shown without the water. */
    private final boolean deep;
    /** On an island in the End. */
    private final boolean end;
    private final Design design;
    private final Skin skin;
    /** Null shows the building as it was drawn. */
    private final Designed ruin;
    private final Blocks blocks;

    private RenderDesign(Realm realm, boolean deep, boolean end, Design design, Skin skin, Designed ruin, Blocks blocks) {
        this.realm = realm;
        this.deep = deep;
        this.end = end;
        this.design = design;
        this.skin = skin;
        this.ruin = ruin;
        this.blocks = blocks;
    }

    /**
     * Arguments: client jar, design file, image to write, material of the city, number of the wall blocks to use, id of
     * the city's ending (with a {@link Mood#damage} behind it, as in {@code fire6}), {@code intact} for a city without damage or {@code new} for the plain drawing, columns, width and height of each picture, then the pictures as
     * {@code title:x,y,z,yaw,pitch,cut}. Positions are those of the drawing; layers from {@code cut} upwards are left out.
     */
    public static void main(String[] args) throws IOException {
        Path file = Path.of(args[1]);
        Design design;
        try (Reader reader = Files.newBufferedReader(file, StandardCharsets.UTF_8)) {
            design = Design.read(file.getFileName().toString().replace(".json", ""), reader);
        }
        Realm realm = Palette.all(Realm.NETHER).containsKey(args[3]) ? Realm.NETHER : Realm.OVERWORLD;
        boolean deep = Palette.in(DEEP).containsKey(args[3]);
        boolean hidden = Palette.in(HIDDEN).containsKey(args[3]);
        boolean end = Palette.in(END).containsKey(args[3]);
        Palette palette = (end ? Palette.in(END) : deep ? Palette.in(DEEP) : hidden ? Palette.in(HIDDEN) : Palette.all(realm)).get(args[3]);
        Skin skin = new Skin(palette, Skin.walls(palette, Integer.parseInt(args[4])));
        Designed ruin = null;
        if (!args[5].equals("new")) {
            boolean intact = args[5].equals("intact");
            String id = args[5].replaceAll("\\d", "");
            int damage = intact ? Mood.WHOLE : id.equals(args[5]) ? Mood.RUINED : Integer.parseInt(args[5].substring(id.length()));
            Trait ending = Catalog.of(realm).endings().stream().filter(each -> intact || each.id().equals(id)).findFirst().orElseThrow();
            ruin = new Designed(3, design, skin, new Decay(3, ending, Palette.worn(realm), damage), palette, 0, 0, 1, 0, 0);
        }
        int columns = Integer.parseInt(args[6]);
        int width = Integer.parseInt(args[7]);
        int height = Integer.parseInt(args[8]);
        String[] shots = Arrays.copyOfRange(args, 9, args.length);
        BufferedImage sheet = new BufferedImage(width * columns, height * Math.ceilDiv(shots.length, columns), BufferedImage.TYPE_INT_RGB);
        Graphics2D g = sheet.createGraphics();
        g.setFont(new Font(Font.SANS_SERIF, Font.BOLD, 15));
        try (ZipFile client = new ZipFile(args[0])) {
            RenderDesign render = new RenderDesign(realm, deep, end, design, skin, ruin, new Blocks(client));
            for (int i = 0; i < shots.length; i++) {
                String title = shots[i].substring(0, shots[i].indexOf(':'));
                double[] v = Arrays.stream(shots[i].substring(title.length() + 1).split(",")).mapToDouble(Double::parseDouble).toArray();
                int x = i % columns * width;
                int y = i / columns * height;
                g.drawImage(render.photograph(width, height, v), x, y, null);
                g.setColor(new Color(0, 0, 0, 150));
                g.fillRect(x, y, g.getFontMetrics().stringWidth(title) + 14, 22);
                g.setColor(Color.WHITE);
                g.drawString(title, x + 7, y + 16);
            }
        }
        ImageIO.write(sheet, "png", new File(args[2]));
    }

    private BufferedImage photograph(int width, int height, double[] v) {
        int cut = v.length > 5 ? (int) v[5] : TOP;
        ConcurrentHashMap<Long, Tracer.Chunk> chunks = new ConcurrentHashMap<>();
        Tracer tracer = new Tracer(blocks, BOTTOM, TOP, (cx, cz) -> chunks.computeIfAbsent((long) cx << 32 ^ cz & 0xffffffffL, key -> chunk(cx, cz, cut)), end ? Tracer.Sky.END : Tracer.Sky.DAY, null);
        return tracer.photograph(width, height, v[0], v[1], v[2], v[3], v[4]);
    }

    private Tracer.Chunk chunk(int cx, int cz, int cut) {
        short[] cells = new short[256 * (TOP - BOTTOM)];
        for (int i = 0; i < cells.length; i++) {
            int x = cx * 16 + i % 16;
            int z = cz * 16 + i / 16 % 16;
            int y = i / 256 + BOTTOM;
            cells[i] = y >= cut ? 0 : blocks.id(blockAt(x, y, z));
        }
        return (x, y, z) -> y < BOTTOM || y >= TOP ? 0 : cells[(x & 15) + (z & 15) * 16 + (y - BOTTOM) * 256];
    }

    private String blockAt(int x, int y, int z) {
        boolean plot = x >= 0 && z >= 0 && x < design.size && z < design.size;
        String drawn = !plot ? null : ruin != null ? ruin.blockAt(x, y, z) : design.at(x, y, z, 0);
        if (drawn != null) {
            String block = ruin != null ? drawn : skin.block(drawn);
            if (block.startsWith(Design.SOCKET)) {
                return "waxed_chiseled_copper";
            }
            return block.startsWith(Building.LOOT) ? "chest" : block.startsWith(Design.LIFE) || block.equals("water") && deep ? "air" : block;
        }
        if (BARE) {
            return "air";
        }
        if (end) {
            return island(x, y, z);
        }
        if (design.type.equals("hanging")) {
            // Its bridge leads south, and there is nothing below
            return y >= design.top ? "stone" : y == 0 && z >= design.size && Math.abs(x - design.entrance) < 2 ? "polished_tuff" : "air";
        }
        if (design.type.equals("ceiling")) {
            // Hangs from the rock
            return y >= design.top ? "netherrack" : "air";
        }
        if (y > 0) {
            return "air";
        }
        if (design.sea > 0 && (z < design.sea || design.sea >= design.size)) {
            return y < Math.min(design.bottom, -12) ? "sand" : "water";
        }
        if (design.cliff > 0 && z < design.cliff) {
            return y > -design.drop ? "air" : y == -design.drop ? "gravel" : "stone";
        }
        if (deep) {
            return y == 0 ? "prismarine_bricks" : "prismarine";
        }
        int street = z - design.size;
        return y < 0 ? realm == Realm.NETHER ? "netherrack" : "dirt" : street >= 0 && street < 3 ? skin.block("paving") : street >= 3 && street < 10 ? skin.block("road") : skin.block("grass");
    }

    /** The land around a building in the End: a rim, a harbour or the underside of an island. */
    private String island(int x, int y, int z) {
        if (design.type.equals("hanging")) {
            double off = Math.hypot(x - design.size / 2.0, z - design.size / 2.0);
            return y >= design.top + Math.max(0, off - design.size * 0.45) * 0.4 && y < design.top + 14 && off < design.size * 1.6 ? "end_stone" : "air";
        }
        int edge = design.type.equals("rim") ? design.size / 2 : design.type.equals("dock") ? design.size - 5 : -99;
        int land = z - edge + Math.floorMod(x * 7 + y * 3, 3) - 1;
        if (y > 0 || edge != -99 && land < -y / 3) {
            return "air";
        }
        int street = z - design.size;
        return y == 0 && street >= 0 && street < 6 ? street == 0 || street == 5 ? skin.block("paving_2") : skin.block("paving") : "end_stone";
    }
}
