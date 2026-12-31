package io.github.trentmkelly.abandonedcities.preview;

import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.RegionMap;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;

/** Draws regional maps of several worlds next to each other, the last of them of the Nether. */
public final class RenderRegionMaps {

    private static final int ZOOM = 4;

    private RenderRegionMaps() {
    }

    public static void main(String[] args) throws IOException {
        long seed = Long.parseLong(args[1]);
        int count = Integer.parseInt(args[2]);
        int size = CityMap.SIZE * ZOOM;
        BufferedImage picture = new BufferedImage((size + 8) * count, size, BufferedImage.TYPE_INT_RGB);
        for (int i = 0; i < count; i++) {
            Catalog catalog = Catalog.of(i == count - 1 ? Realm.NETHER : Realm.OVERWORLD);
            Planner planner = new Planner(seed + i, new FakeTerrain(seed + i), WorldOptions.withSpacing(catalog.realm() == Realm.NETHER ? 2400 : 4000), catalog);
            RegionMap map = RegionMap.of(planner, RegionMap.sheet(planner, 0, 0));
            long start = System.nanoTime();
            CityMap.Ink[] pixels = map.draw();
            System.out.printf("Seed %d, scale %d, %d ms: %s%n", seed + i, map.sheet().scale(), (System.nanoTime() - start) / 1_000_000,
                    map.cities().stream().map(City::name).toList());
            for (int y = 0; y < size; y++) {
                for (int x = 0; x < size; x++) {
                    picture.setRGB(i * (size + 8) + x, y, pixels[x / ZOOM + y / ZOOM * CityMap.SIZE].rgb);
                }
            }
        }
        File file = new File(args[0]);
        file.getParentFile().mkdirs();
        ImageIO.write(picture, "png", file);
    }
}
