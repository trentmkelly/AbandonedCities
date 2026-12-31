package io.github.trentmkelly.abandonedcities.preview;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/** The shapes and textures of blocks, read from the models in an installed Minecraft client. */
public final class Blocks {

    /** Faces in the order down, up, north, south, west, east. */
    private static final List<String> FACES = List.of("down", "up", "north", "south", "west", "east");
    private static final int[] TURN_X = {3, 2, 0, 1, 4, 5};
    private static final int[] TURN_Y = {0, 1, 5, 4, 2, 3};
    private static final int[] NOTHING = new int[256];

    /**
     * @param boxes  corners in block units
     * @param faces  for each box, a 16 by 16 texture for each of its faces
     * @param cross  two crossed upright planes instead of boxes, as plants have
     */
    public record Model(String name, double[][] boxes, int[][][] faces, boolean cross, double opacity) {
    }

    /** What a state is unless it says otherwise. Everything not listed is false, or the first there is. */
    private static final Map<String, String> DEFAULTS = Map.ofEntries(Map.entry("facing", "north"), Map.entry("half", "bottom,lower"),
            Map.entry("shape", "straight,north_south"), Map.entry("type", "bottom,single"), Map.entry("axis", "y"), Map.entry("hinge", "left"),
            Map.entry("part", "foot"), Map.entry("up", "true"), Map.entry("layers", "1"), Map.entry("face", "wall"), Map.entry("attachment", "floor"),
            Map.entry("rotation", "0"), Map.entry("candles", "1"), Map.entry("thickness", "tip"), Map.entry("vertical_direction", "up"));

    public final List<Model> models = new ArrayList<>();
    public final short water;
    final TreeSet<String> missing = new TreeSet<>();
    private final Map<String, Short> ids = new HashMap<>();
    private final Map<String, int[]> textures = new HashMap<>();
    private final ZipFile client;

    public Blocks(ZipFile client) {
        this.client = client;
        models.add(null);
        water = id("water");
        ids.put("air", (short) 0);
    }

    public synchronized short id(String block) {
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
        Map<String, String> state = new TreeMap<>();
        if (bracket >= 0) {
            for (String pair : block.substring(bracket + 1, block.length() - 1).split(",")) {
                state.put(pair.substring(0, pair.indexOf('=')), pair.substring(pair.indexOf('=') + 1));
            }
        }
        if (name.equals("water") || name.equals("lava")) {
            return new Model(name, new double[][]{{0, 0, 0, 1, 0.88, 1}}, new int[][][]{all(flat(name.equals("water") ? 0xff2f4f9f : 0xffd9660f))}, false,
                    name.equals("water") ? 0.55 : 1);
        }
        List<double[]> boxes = new ArrayList<>();
        List<int[][]> faces = new ArrayList<>();
        boolean cross = false;
        JsonObject states = json("blockstates/" + name);
        for (JsonObject part : states == null ? List.<JsonObject>of() : parts(states, state)) {
            cross |= read(part, name, boxes, faces);
        }
        if (boxes.isEmpty() && name.endsWith("shulker_box")) {
            boxes.add(new double[]{0, 0, 0, 1, 1, 1});
            faces.add(all(texture("block/" + name)));
        }
        if (boxes.isEmpty() && name.contains("chest")) {
            boxes.add(new double[]{0.06, 0, 0.06, 0.94, 0.88, 0.94});
            faces.add(all(texture("block/barrel_side")));
        }
        if (name.equals("bell")) {
            boxes.add(new double[]{0.28, 0.25, 0.28, 0.72, 0.8, 0.72});
            faces.add(all(texture("block/gold_block")));
        } else if (name.equals("decorated_pot") || boxes.isEmpty() && name.equals("heavy_core")) {
            boxes.add(name.equals("heavy_core") ? new double[]{0.25, 0, 0.25, 0.75, 0.5, 0.75} : new double[]{0.06, 0, 0.06, 0.94, 1, 0.94});
            faces.add(all(texture(name.equals("heavy_core") ? "block/netherite_block" : "block/terracotta")));
        }
        if (boxes.isEmpty() && name.endsWith("_wall_banner")) {
            double[][] places = {{0.1, 0, 0.9, 0.9, 0.9, 1}, {0, 0, 0.1, 0.1, 0.9, 0.9}, {0.1, 0, 0, 0.9, 0.9, 0.1}, {0.9, 0, 0.1, 1, 0.9, 0.9}};
            boxes.add(places[List.of("north", "east", "south", "west").indexOf(state.getOrDefault("facing", "north"))]);
            faces.add(all(texture("block/" + name.replace("_wall_banner", "_wool"))));
        } else if (boxes.isEmpty() && name.endsWith("_banner")) {
            boxes.add(new double[]{0.1, 0.1, 0.45, 0.9, 1, 0.55});
            faces.add(all(texture("block/" + name.replace("_banner", "_wool"))));
        } else if (boxes.isEmpty() && (name.endsWith("_head") || name.endsWith("_skull"))) {
            boxes.add(new double[]{0.25, 0, 0.25, 0.75, 0.5, 0.75});
            faces.add(all(texture("block/bone_block_side")));
        }
        if (boxes.isEmpty()) {
            missing.add(name);
            boxes.add(new double[]{0, 0, 0, 1, 1, 1});
            faces.add(all(flat(0xffff00ff)));
        }
        return new Model(name, boxes.toArray(double[][]::new), faces.toArray(int[][][]::new), cross, name.contains("stained_glass") ? 0.5 : 1);
    }

    // ---- Block states

    private static List<JsonObject> parts(JsonObject states, Map<String, String> state) {
        List<JsonObject> result = new ArrayList<>();
        if (states.has("multipart")) {
            for (JsonElement element : states.getAsJsonArray("multipart")) {
                JsonObject part = element.getAsJsonObject();
                if (!part.has("when") || holds(part.getAsJsonObject("when"), state)) {
                    result.add(first(part.get("apply")));
                }
            }
            return result;
        }
        int bestScore = Integer.MIN_VALUE;
        JsonObject best = null;
        for (Map.Entry<String, JsonElement> variant : states.getAsJsonObject("variants").entrySet()) {
            int score = 0;
            for (String pair : variant.getKey().isEmpty() ? new String[0] : variant.getKey().split(",")) {
                String key = pair.substring(0, pair.indexOf('='));
                String value = pair.substring(pair.indexOf('=') + 1);
                String wanted = state.get(key);
                score += wanted != null ? wanted.equals(value) ? 100 : -1000 : isDefault(key, value) ? 1 : 0;
            }
            if (score > bestScore) {
                bestScore = score;
                best = first(variant.getValue());
            }
        }
        return best == null ? List.of() : List.of(best);
    }

    private static boolean isDefault(String key, String value) {
        return Arrays.asList(DEFAULTS.getOrDefault(key, "false,none,0").split(",")).contains(value);
    }

    private static boolean holds(JsonObject when, Map<String, String> state) {
        for (Map.Entry<String, JsonElement> condition : when.entrySet()) {
            String key = condition.getKey();
            if (key.equals("OR") || key.equals("AND")) {
                boolean any = false;
                boolean all = true;
                for (JsonElement option : condition.getValue().getAsJsonArray()) {
                    boolean holds = holds(option.getAsJsonObject(), state);
                    any |= holds;
                    all &= holds;
                }
                if (key.equals("OR") ? !any : !all) {
                    return false;
                }
                continue;
            }
            List<String> wanted = Arrays.asList(condition.getValue().getAsString().split("\\|"));
            String value = state.get(key);
            if (value != null ? !wanted.contains(value) : wanted.stream().noneMatch(option -> isDefault(key, option))) {
                return false;
            }
        }
        return true;
    }

    private static JsonObject first(JsonElement apply) {
        return (apply.isJsonArray() ? apply.getAsJsonArray().get(0) : apply).getAsJsonObject();
    }

    // ---- Models

    /** Adds the boxes of one model. Returns true if it is a plant made of crossed planes. */
    private boolean read(JsonObject part, String name, List<double[]> boxes, List<int[][]> faces) {
        Map<String, String> names = new HashMap<>();
        JsonArray elements = null;
        boolean cross = false;
        String path = part.get("model").getAsString();
        while (path != null) {
            path = path.replace("minecraft:", "");
            cross |= path.endsWith("cross") && !path.contains("pot") || path.endsWith("cross_emissive");
            JsonObject model = json("models/" + path);
            if (model == null) {
                break;
            }
            if (model.has("textures")) {
                model.getAsJsonObject("textures").entrySet().forEach(entry -> names.putIfAbsent(entry.getKey(), entry.getValue().isJsonObject()
                        ? entry.getValue().getAsJsonObject().get("sprite").getAsString() : entry.getValue().getAsString()));
            }
            if (elements == null && model.has("elements")) {
                elements = model.getAsJsonArray("elements");
            }
            path = model.has("parent") ? model.get("parent").getAsString() : null;
        }
        if (elements == null) {
            return false;
        }
        int turnsX = part.has("x") ? part.get("x").getAsInt() / 90 : 0;
        int turnsY = part.has("y") ? part.get("y").getAsInt() / 90 : 0;
        for (JsonElement each : elements) {
            JsonObject element = each.getAsJsonObject();
            double[] box = new double[6];
            for (int i = 0; i < 3; i++) {
                box[i] = element.getAsJsonArray("from").get(i).getAsDouble() / 16;
                box[i + 3] = element.getAsJsonArray("to").get(i).getAsDouble() / 16;
            }
            int[][] sides = all(NOTHING);
            double[][] places = new double[6][];
            for (Map.Entry<String, JsonElement> face : element.getAsJsonObject("faces").entrySet()) {
                JsonObject look = face.getValue().getAsJsonObject();
                String texture = look.get("texture").getAsString();
                for (int depth = 0; texture != null && (texture.startsWith("#") || names.containsKey(texture)) && depth < 8; depth++) {
                    texture = names.get(texture.replace("#", ""));
                }
                int[] pixels = texture == null ? NOTHING : texture(texture.replace("minecraft:", ""));
                int side = FACES.indexOf(face.getKey());
                sides[side] = look.has("tintindex") ? tint(pixels, leafColour(name)) : pixels;
                if (look.has("uv")) {
                    places[side] = new double[4];
                    for (int i = 0; i < 4; i++) {
                        places[side][i] = look.getAsJsonArray("uv").get(i).getAsDouble();
                    }
                }
            }
            for (int i = 0; i < turnsX; i++) {
                box = sorted(box[0], box[2], 1 - box[1], box[3], box[5], 1 - box[4]);
                sides = turned(sides, TURN_X, new int[6][]);
                places = turned(places, TURN_X, new double[6][]);
            }
            for (int i = 0; i < turnsY; i++) {
                box = sorted(1 - box[2], box[1], box[0], 1 - box[5], box[4], box[3]);
                sides = turned(sides, TURN_Y, new int[6][]);
                places = turned(places, TURN_Y, new double[6][]);
            }
            for (int side = 0; side < 6; side++) {
                if (places[side] != null) {
                    sides[side] = laid(sides[side], places[side], box, side);
                }
            }
            for (int i = 0; i < 3; i++) {
                if (box[i + 3] - box[i] < 0.02) {
                    box[i] -= 0.01;
                    box[i + 3] += 0.01;
                }
            }
            boxes.add(box);
            faces.add(sides);
            if (cross) {
                Arrays.fill(sides, sides[2] != NOTHING ? sides[2] : sides[4]);
                return true;
            }
        }
        return false;
    }

    private static double[] sorted(double x0, double y0, double z0, double x1, double y1, double z1) {
        return new double[]{Math.min(x0, x1), Math.min(y0, y1), Math.min(z0, z1), Math.max(x0, x1), Math.max(y0, y1), Math.max(z0, z1)};
    }

    private static <T> T[] turned(T[] sides, int[] to, T[] result) {
        for (int i = 0; i < 6; i++) {
            result[to[i]] = sides[i];
        }
        return result;
    }

    /** Moves the part of a texture that a face uses to where the face is, because the tracer looks up pixels by position. */
    private static int[] laid(int[] texture, double[] uv, double[] box, int side) {
        double fromU = side >= 4 ? box[2] : box[0];
        double toU = side >= 4 ? box[5] : box[3];
        double fromV = side < 2 ? box[2] : 1 - box[4];
        double toV = side < 2 ? box[5] : 1 - box[1];
        int[] result = new int[256];
        for (int i = 0; i < 256; i++) {
            double u = Math.max(0, Math.min(1, ((i % 16 + 0.5) / 16 - fromU) / Math.max(0.01, toU - fromU)));
            double v = Math.max(0, Math.min(1, ((i / 16 + 0.5) / 16 - fromV) / Math.max(0.01, toV - fromV)));
            int x = Math.max(0, Math.min(15, (int) Math.floor(uv[0] + (uv[2] - uv[0]) * Math.min(u, 0.999))));
            int y = Math.max(0, Math.min(15, (int) Math.floor(uv[1] + (uv[3] - uv[1]) * Math.min(v, 0.999))));
            result[i] = texture[x + y * 16];
        }
        return result;
    }

    private static int leafColour(String name) {
        return name.contains("redstone") ? 0xb01010 : name.contains("spruce") || name.contains("birch") ? 0x688f57 : name.contains("leaves") || name.contains("vine") ? 0x6fa648 : 0x7fb257;
    }

    // ---- Textures

    private static int[][] all(int[] texture) {
        int[][] result = new int[6][];
        Arrays.fill(result, texture);
        return result;
    }

    private static int[] flat(int colour) {
        int[] pixels = new int[256];
        Arrays.fill(pixels, colour);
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

    private int[] texture(String name) {
        return textures.computeIfAbsent(name, this::load);
    }

    private int[] load(String name) {
        ZipEntry entry = client.getEntry("assets/minecraft/textures/" + name + ".png");
        if (entry == null) {
            missing.add(name);
            return flat(0xffff00ff);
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

    private JsonObject json(String path) {
        ZipEntry entry = client.getEntry("assets/minecraft/" + path + ".json");
        if (entry == null) {
            return null;
        }
        try (InputStreamReader in = new InputStreamReader(client.getInputStream(entry), StandardCharsets.UTF_8)) {
            return JsonParser.parseReader(in).getAsJsonObject();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
