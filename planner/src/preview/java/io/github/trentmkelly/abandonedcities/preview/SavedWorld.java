package io.github.trentmkelly.abandonedcities.preview;

import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.io.File;
import java.io.IOException;
import java.io.RandomAccessFile;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.zip.InflaterInputStream;

/** Reads blocks back out of a saved Minecraft world, to look at what the game really generated. */
final class SavedWorld {

    interface BlockSink {
        void set(int x, int y, int z, String block);
    }

    private final File regions;

    SavedWorld(File regions) {
        this.regions = regions;
    }

    /** Does nothing for chunks that were never saved. */
    void read(int cx, int cz, BlockSink sink) {
        try {
            Map<String, Object> chunk = load(cx, cz);
            if (chunk == null || !(chunk.get("sections") instanceof List<?> sections)) {
                return;
            }
            for (Object section : sections) {
                section(cx, cz, compound(section), sink);
            }
        } catch (IOException e) {
            throw new IllegalStateException("Cannot read chunk " + cx + ", " + cz, e);
        }
    }

    private Map<String, Object> load(int cx, int cz) throws IOException {
        File file = new File(regions, "r." + (cx >> 5) + "." + (cz >> 5) + ".mca");
        if (!file.exists()) {
            return null;
        }
        try (RandomAccessFile in = new RandomAccessFile(file, "r")) {
            if (in.length() < 8192) {
                return null;
            }
            in.seek(((cx & 31) + (cz & 31) * 32) * 4L);
            int location = in.readInt();
            if (location == 0) {
                return null;
            }
            in.seek((location >>> 8) * 4096L);
            byte[] data = new byte[in.readInt() - 1];
            if (in.readByte() != 2) {
                throw new IOException("Only zlib chunks are supported");
            }
            in.readFully(data);
            DataInputStream nbt = new DataInputStream(new InflaterInputStream(new ByteArrayInputStream(data)));
            nbt.readByte();
            nbt.readUTF();
            return compound(tag(nbt, 10));
        }
    }

    private static void section(int cx, int cz, Map<String, Object> section, BlockSink sink) {
        if (!(section.get("block_states") instanceof Map<?, ?> states)) {
            return;
        }
        List<?> palette = (List<?>) states.get("palette");
        List<String> names = new ArrayList<>();
        for (Object entry : palette) {
            names.add(name(entry));
        }
        int bottom = ((Number) section.get("Y")).intValue() * 16;
        long[] data = (long[]) states.get("data");
        int bits = Math.max(4, 32 - Integer.numberOfLeadingZeros(names.size() - 1));
        int perLong = 64 / bits;
        for (int i = 0; i < 4096; i++) {
            int index = data == null ? 0 : (int) (data[i / perLong] >>> i % perLong * bits & (1L << bits) - 1);
            String block = names.get(index);
            if (!block.equals("air")) {
                sink.set(cx * 16 + (i & 15), bottom + (i >> 8), cz * 16 + (i >> 4 & 15), block);
            }
        }
    }

    private static String name(Object entry) {
        // Blocks without properties may be stored as a plain name
        if (entry instanceof String name) {
            return name.replace("minecraft:", "");
        }
        Map<String, Object> state = compound(entry);
        // In lists of mixed types, each odd one out is wrapped in a nameless tag
        if (state.containsKey("")) {
            return name(state.get(""));
        }
        String name = ((String) state.get("id")).replace("minecraft:", "");
        if (name.equals("cave_air") || name.equals("void_air")) {
            return "air";
        }
        Object properties = state.get("properties");
        if (properties instanceof Map<?, ?> values && !values.isEmpty()) {
            List<String> parts = new ArrayList<>();
            new TreeMap<>(values).forEach((key, value) -> {
                if (!"false".equals(value)) {
                    parts.add(key + "=" + value);
                }
            });
            return name + parts.toString().replace(", ", ",");
        }
        return name;
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> compound(Object tag) {
        return (Map<String, Object>) tag;
    }

    private static Object tag(DataInputStream in, int type) throws IOException {
        switch (type) {
            case 1:
                return in.readByte();
            case 2:
                return in.readShort();
            case 3:
                return in.readInt();
            case 4:
                return in.readLong();
            case 5:
                return in.readFloat();
            case 6:
                return in.readDouble();
            case 7:
                return in.readNBytes(in.readInt());
            case 8:
                return in.readUTF();
            case 9: {
                int child = in.readByte();
                int size = in.readInt();
                List<Object> list = new ArrayList<>();
                for (int i = 0; i < size; i++) {
                    list.add(tag(in, child));
                }
                return list;
            }
            case 10: {
                Map<String, Object> map = new HashMap<>();
                for (int child = in.readByte(); child != 0; child = in.readByte()) {
                    String name = in.readUTF();
                    map.put(name, tag(in, child));
                }
                return map;
            }
            case 11: {
                int[] ints = new int[in.readInt()];
                for (int i = 0; i < ints.length; i++) {
                    ints[i] = in.readInt();
                }
                return ints;
            }
            case 12: {
                long[] longs = new long[in.readInt()];
                for (int i = 0; i < longs.length; i++) {
                    longs[i] = in.readLong();
                }
                return longs;
            }
            default:
                throw new IOException("Unknown tag type " + type);
        }
    }
}
