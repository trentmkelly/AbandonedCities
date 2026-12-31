package io.github.trentmkelly.abandonedcities.preview;

import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Street;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;

import javax.imageio.ImageIO;
import java.awt.Graphics2D;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.util.Comparator;
import java.util.List;

/** Draws the maps players find in a city, with their icons: the whole city, one district, and the subway. */
public final class RenderCityMaps {

    private static final int ZOOM = 4;

    private RenderCityMaps() {
    }

    public static void main(String[] args) throws IOException {
        long seed = Long.parseLong(args[1]);
        File icons = new File(args[2]);
        int count = Integer.parseInt(args[3]);
        Planner planner = new Planner(seed, new FakeTerrain(seed), WorldOptions.DEFAULT, Catalog.builtIn());
        List<City> cities = planner.citiesIn(-12000, -12000, 12000, 12000).stream()
                .sorted(Comparator.comparingInt(City::radius).reversed()).toList();
        int size = CityMap.SIZE * ZOOM;
        BufferedImage picture = new BufferedImage((size + 8) * 3, (size + 8) * count, BufferedImage.TYPE_INT_RGB);
        Graphics2D graphics = picture.createGraphics();
        for (int i = 0; i < count; i++) {
            // From the largest city to the smallest
            City city = cities.get(i * (cities.size() - 1) / Math.max(1, count - 1));
            CityMap map = CityMap.of(planner, city);
            for (CityMap.Style style : List.of(CityMap.Style.CITY, CityMap.Style.DISTRICT, CityMap.Style.SUBWAY)) {
                if (style == CityMap.Style.SUBWAY && !map.hasSubway()) {
                    continue;
                }
                CityMap.Sheet sheet = map.sheet(style, city.x(), city.z(), null);
                long start = System.nanoTime();
                BufferedImage image = image(map, sheet, icons);
                System.out.printf("%s (radius %d) %s: scale %d, %d places, %d ms%n", city.name(), city.radius(), style, sheet.scale(),
                        map.placesOn(sheet).size(), (System.nanoTime() - start) / 1_000_000);
                graphics.drawImage(image, style.ordinal() * (size + 8), i * (size + 8), null);
            }
        }
        File file = new File(args[0]);
        file.getParentFile().mkdirs();
        ImageIO.write(picture, "png", file);
    }

    private static BufferedImage image(CityMap map, CityMap.Sheet sheet, File icons) throws IOException {
        BufferedImage image = new BufferedImage(CityMap.SIZE * ZOOM, CityMap.SIZE * ZOOM, BufferedImage.TYPE_INT_RGB);
        CityMap.Ink[] pixels = map.draw(sheet);
        for (int y = 0; y < image.getHeight(); y++) {
            for (int x = 0; x < image.getWidth(); x++) {
                image.setRGB(x, y, pixels[x / ZOOM + y / ZOOM * CityMap.SIZE].rgb);
            }
        }
        Graphics2D graphics = image.createGraphics();
        List<CityMap.Place> places = map.placesOn(sheet);
        List<Street.Vec> spots = map.iconsOn(sheet);
        for (int i = 0; i < places.size(); i++) {
            File file = new File(icons, places.get(i).id() + ".png");
            int x = (int) ((spots.get(i).x() - sheet.centreX() + sheet.width() / 2.0) * ZOOM / (1 << sheet.scale()));
            int y = (int) ((spots.get(i).z() - sheet.centreZ() + sheet.width() / 2.0) * ZOOM / (1 << sheet.scale()));
            if (file.exists()) {
                graphics.drawImage(ImageIO.read(file), x - 4 * ZOOM, y - 4 * ZOOM, 8 * ZOOM, 8 * ZOOM, null);
            }
        }
        return image;
    }
}
