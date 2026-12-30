package io.github.trentmkelly.abandonedcities.preview;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeSet;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/** Rough shapes for block names, with textures read from an installed Minecraft client. Good enough to judge a building by. */
final class Blocks {

    /** Boxes in block units. {@code cross} means two crossed upright planes instead, as plants have. */
    record Model(String name, double[][] boxes, boolean cross, int[] top, int[] side, double opacity) {
    }

    private static final List<String> PLANTS = List.of("short_grass", "tall_grass", "fern", "large_fern", "dead_bush", "bush", "cobweb",
            "dandelion", "poppy", "cornflower", "azure_bluet", "oxeye_daisy", "allium", "lily_of_the_valley", "seagrass", "tall_seagrass",
            "kelp", "kelp_plant", "sugar_cane", "sweet_berry_bush", "firefly_bush", "wildflowers", "short_dry_grass", "tall_dry_grass",
            "brown_mushroom", "red_mushroom", "lilac", "rose_bush", "peony", "bamboo");

    final List<Model> models = new ArrayList<>();
    final TreeSet<String> missing = new TreeSet<>();
    private final Map<String, Short> ids = new HashMap<>();
    private final Map<String, int[]> textures = new HashMap<>();
    private final ZipFile client;

    Blocks(ZipFile client) {
        this.client = client;
        models.add(null);
        ids.put("air", (short) 0);
    }

    synchronized short id(String block) {
        Short id = ids.get(block);
        if (id == null) {
            id = (short) models.size();
            models.add(model(block));
            ids.put(block, id);
        }
        return id;
    }

    private Model model(String block) {
        int bracket = block.indexOf('[');
        String name = bracket < 0 ? block : block.substring(0, bracket);
        String state = bracket < 0 ? "" : block.substring(bracket);
        double[][] boxes = {{0, 0, 0, 1, 1, 1}};
        boolean cross = false;
        double opacity = 1;
        String base = name;
        if (name.endsWith("_slab")) {
            base = name.substring(0, name.length() - 5);
            double y = state.contains("type=top") ? 0.5 : 0;
            boxes = new double[][]{{0, y, 0, 1, y + 0.5, 1}};
        } else if (name.endsWith("_stairs")) {
            base = name.substring(0, name.length() - 7);
            double[] upper = state.contains("north") ? new double[]{0, 0.5, 0, 1, 1, 0.5} : state.contains("south") ? new double[]{0, 0.5, 0.5, 1, 1, 1}
                    : state.contains("east") ? new double[]{0.5, 0.5, 0, 1, 1, 1} : new double[]{0, 0.5, 0, 0.5, 1, 1};
            boxes = new double[][]{{0, 0, 0, 1, 0.5, 1}, upper};
        } else if (name.endsWith("_wall") || name.endsWith("_fence")) {
            base = name.substring(0, name.lastIndexOf('_'));
            boxes = new double[][]{{0.3, 0, 0.3, 0.7, 1, 0.7}};
        } else if (name.endsWith("_carpet")) {
            base = name.equals("moss_carpet") ? "moss_block" : name.replace("_carpet", "_wool");
            boxes = new double[][]{{0, 0, 0, 1, 0.07, 1}};
        } else if (name.equals("glass_pane")) {
            base = "glass";
            boxes = new double[][]{state.contains("east") ? new double[]{0, 0, 0.44, 1, 1, 0.56} : new double[]{0.44, 0, 0, 0.56, 1, 1}};
        } else if (name.equals("snow")) {
            boxes = new double[][]{{0, 0, 0, 1, Math.max(1, state.replaceAll("\\D", "").isEmpty() ? 1 : Integer.parseInt(state.replaceAll("\\D", ""))) / 8.0, 1}};
        } else if (name.equals("rail") || name.equals("leaf_litter")) {
            boxes = new double[][]{{0, 0, 0, 1, 0.06, 1}};
        } else if (name.equals("ladder") || name.equals("vine")) {
            boxes = new double[][]{state.contains("north") == name.equals("vine") && !state.contains("south") && !state.contains("east") && !state.contains("west")
                    ? new double[]{0, 0, 0, 1, 1, 0.06} : state.contains("south") ? new double[]{0, 0, 0.94, 1, 1, 1}
                    : state.contains("east") ? new double[]{0.94, 0, 0, 1, 1, 1} : new double[]{0, 0, 0, 0.06, 1, 1}};
        } else if (List.of("iron_bars", "iron_chain", "lightning_rod", "lantern", "flower_pot").contains(name)) {
            boxes = new double[][]{{0.38, 0, 0.38, 0.62, name.equals("lantern") || name.equals("flower_pot") ? 0.6 : 1, 0.62}};
        } else if (name.equals("iron_trapdoor")) {
            boxes = new double[][]{{0, 0, 0, 1, 0.18, 1}};
        } else if (name.endsWith("_sapling") || name.endsWith("_tulip") || PLANTS.contains(name)) {
            cross = true;
        } else if (name.equals("water")) {
            opacity = 0.55;
        }
        if (name.endsWith("stained_glass")) {
            opacity = 0.5;
        }
        if (name.equals("snow") && state.contains("layers=8")) {
            boxes = new double[][]{{0, 0, 0, 1, 1, 1}};
        }
        base = base.replace("waxed_", "").replace("_wood", "_log");
        int[] side = find(base + "_side", base, base + "_front", base + "s", base + "_planks", base + "_block", base + "_still", base + "_top");
        int[] top = find(base + "_top", base, base + "s", base + "_planks", base + "_block", base + "_side", base + "_still");
        switch (base) {
            case "smooth_sandstone" -> side = top = find("sandstone_top");
            case "smooth_red_sandstone" -> side = top = find("red_sandstone_top");
            case "smooth_quartz" -> side = top = find("quartz_block_bottom");
            case "snow_block" -> side = top = find("snow");
            case "chest" -> side = top = find("barrel_side");
            case "grass_block" -> top = tint(top, 0x7fb257);
            case "vine", "short_grass", "tall_grass", "large_fern", "fern", "bush", "oak_leaves", "jungle_leaves", "acacia_leaves", "dark_oak_leaves" ->
                    side = top = tint(side, 0x6fa648);
            case "spruce_leaves", "birch_leaves" -> side = top = tint(side, 0x688f57);
            case "water" -> side = top = flat(0xff2f4f9f);
            default -> {
            }
        }
        if (side == null || top == null) {
            missing.add(name);
            side = top = flat(0xffff00ff);
        }
        return new Model(name, boxes, cross, top, side, opacity);
    }

    private static int[] flat(int colour) {
        int[] pixels = new int[256];
        java.util.Arrays.fill(pixels, colour);
        return pixels;
    }

    private static int[] tint(int[] pixels, int colour) {
        int[] result = pixels.clone();
        for (int i = 0; i < result.length; i++) {
            int p = result[i];
            int r = (p >> 16 & 255) * (colour >> 16 & 255) / 255;
            int g = (p >> 8 & 255) * (colour >> 8 & 255) / 255;
            int b = (p & 255) * (colour & 255) / 255;
            result[i] = p & 0xff000000 | r << 16 | g << 8 | b;
        }
        return result;
    }

    private int[] find(String... names) {
        for (String name : names) {
            int[] pixels = textures.computeIfAbsent(name, this::load);
            if (pixels.length > 0) {
                return pixels;
            }
        }
        return null;
    }

    private int[] load(String name) {
        ZipEntry entry = client.getEntry("assets/minecraft/textures/block/" + name + ".png");
        if (entry == null) {
            return new int[0];
        }
        try (InputStream in = client.getInputStream(entry)) {
            BufferedImage image = ImageIO.read(in);
            int[] pixels = new int[256];
            for (int i = 0; i < 256; i++) {
                pixels[i] = image.getRGB(i % 16 * image.getWidth() / 16, i / 16 * image.getWidth() / 16);
            }
            return pixels;
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
