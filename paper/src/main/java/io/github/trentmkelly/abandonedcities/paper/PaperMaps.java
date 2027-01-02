package io.github.trentmkelly.abandonedcities.paper;

import io.github.trentmkelly.abandonedcities.map.CityMaps;
import io.github.trentmkelly.abandonedcities.map.OpenSheet;
import io.github.trentmkelly.abandonedcities.map.PrintedMaps;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.vanilla.CityItems;
import io.github.trentmkelly.abandonedcities.vanilla.PrintedMap;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.NbtOps;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;
import org.bukkit.entity.Player;
import org.bukkit.map.MapCanvas;
import org.bukkit.map.MapCursor;
import org.bukkit.map.MapCursorCollection;
import org.bukkit.map.MapRenderer;
import org.bukkit.map.MapView;

import javax.imageio.ImageIO;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.Map;
import java.util.Objects;
import java.util.concurrent.ConcurrentHashMap;

/** Vanilla filled maps carry the same sheet as the mod inside custom_data. */
final class PaperMaps {
    private static final String SHEET = "abandonedcities_sheet";
    private static final Map<String, byte[]> ICONS = new ConcurrentHashMap<>();
    private static final int SIZE = 8;
    private static final int TICKS_PER_LOOK = CityMaps.TICKS_PER_LOOK;

    private PaperMaps() {
    }

    static String kind(ItemStack stack) {
        var data = stack.get(DataComponents.CUSTOM_DATA);
        return data == null || !data.contains("abandonedcities") ? "" : data.copyTag().getStringOr("abandonedcities", "");
    }

    static OpenSheet sheet(ItemStack stack) {
        var data = stack.get(DataComponents.CUSTOM_DATA);
        if (data == null || !data.contains(SHEET)) {
            return null;
        }
        return CityItems.SHEET.parse(NbtOps.INSTANCE, data.copyTag().get(SHEET)).result().orElse(null);
    }

    static void sheet(ItemStack stack, OpenSheet open) {
        CustomData.update(DataComponents.CUSTOM_DATA, stack,
                tag -> tag.put(SHEET, CityItems.SHEET.encodeStart(NbtOps.INSTANCE, open).getOrThrow()));
    }

    static boolean turn(ServerPlayer player, InteractionHand hand) {
        var stack = player.getItemInHand(hand);
        if (!stack.is(Items.FILLED_MAP) || !kind(stack).equals("city_map")) {
            return false;
        }
        PrintedMap.turn(stack, player);
        return true;
    }

    static void tick(ServerPlayer player) {
        if ((player.tickCount + player.getId()) % TICKS_PER_LOOK != 0) {
            return;
        }
        var inventory = player.getInventory();
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            var stack = inventory.getItem(i);
            if (!stack.is(Items.FILLED_MAP)) {
                continue;
            }
            boolean held = stack == player.getMainHandItem() || stack == player.getOffhandItem();
            if (!held && stack.has(DataComponents.MAP_ID)) {
                continue;
            }
            String kind = kind(stack);
            if (!kind.equals("city_map") && !kind.equals("region_map")) {
                continue;
            }
            PrintedMap.carry(stack, kind.equals("region_map"), player, held);
            var data = MapItem.getSavedData(stack, player.level());
            if (data == null || data.dimension != player.level().dimension()) {
                continue;
            }
            // The vanilla map loader clamps zoom to 4. The stored sheet keeps the actual scale.
            OpenSheet open = sheet(stack);
            if (open != null) {
                data.scale = (byte) open.sheet().scale();
                if (data.dimension == Level.NETHER && data.mapView.getRenderers().stream().noneMatch(Compass.class::isInstance)) {
                    data.mapView.setTrackingPosition(false);
                    data.mapView.addRenderer(new Compass(open.sheet()));
                }
            }
        }
    }

    /** Nether player icons otherwise spin. Keep the vanilla renderer for the paper underneath. */
    private static final class Compass extends MapRenderer {
        private final CityMap.Sheet sheet;

        private Compass(CityMap.Sheet sheet) {
            super(true);
            this.sheet = sheet;
        }

        @Override
        public void render(MapView map, MapCanvas canvas, Player player) {
            var cursors = new MapCursorCollection();
            canvas.setCursors(cursors);
            if (player.getWorld() == map.getWorld()) {
                var pos = player.getLocation();
                double unit = (1 << sheet.scale()) / 2.0;
                long x = Math.round((pos.getX() - sheet.centreX()) / unit);
                long z = Math.round((pos.getZ() - sheet.centreZ()) / unit);
                boolean inside = sheet.shows(pos.getX(), pos.getZ());
                cursors.addCursor(new MapCursor((byte) Math.clamp(x, -128, 127), (byte) Math.clamp(z, -128, 127),
                        (byte) (Math.round(pos.getYaw() / 22.5F) & 15),
                        inside ? MapCursor.Type.PLAYER : MapCursor.Type.PLAYER_OFF_MAP, true));
            }
        }
    }

    /** There are no registered custom map decorations on a vanilla client, so the symbols are printed in ink. */
    static void drawSymbols(byte[] pixels, CityMap map, CityMap.Sheet sheet) {
        var places = map.placesOn(sheet);
        var spots = map.iconsOn(sheet);
        for (int i = 0; i < places.size(); i++) {
            byte[] icon = ICONS.computeIfAbsent(places.get(i).id(), PaperMaps::icon);
            int x = 64 - SIZE / 2 + (int) Math.round((spots.get(i).x() - sheet.centreX()) / (1 << sheet.scale()));
            int z = 64 - SIZE / 2 + (int) Math.round((spots.get(i).z() - sheet.centreZ()) / (1 << sheet.scale()));
            for (int j = 0; j < icon.length; j++) {
                int px = x + j % SIZE;
                int pz = z + j / SIZE;
                if (icon[j] != 0 && px >= 0 && px < 128 && pz >= 0 && pz < 128) {
                    pixels[pz * 128 + px] = icon[j];
                }
            }
        }
    }

    private static byte[] icon(String name) {
        var path = "/assets/abandonedcities/textures/map/decorations/" + name + ".png";
        try (var input = PaperMaps.class.getResourceAsStream(path)) {
            var image = ImageIO.read(Objects.requireNonNull(input, path));
            byte[] pixels = new byte[SIZE * SIZE];
            for (int i = 0; i < pixels.length; i++) {
                int rgb = image.getRGB(i % SIZE * image.getWidth() / SIZE, i / SIZE * image.getHeight() / SIZE);
                if ((rgb >>> 24) >= 128) {
                    pixels[i] = PrintedMaps.closest(rgb);
                }
            }
            return pixels;
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
