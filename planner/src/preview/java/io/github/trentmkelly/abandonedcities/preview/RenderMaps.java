package io.github.trentmkelly.abandonedcities.preview;

import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityLayout;
import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.Highway;
import io.github.trentmkelly.abandonedcities.planner.Identity;
import io.github.trentmkelly.abandonedcities.planner.LandmarkType;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Road;
import io.github.trentmkelly.abandonedcities.planner.Street;
import io.github.trentmkelly.abandonedcities.planner.Subway;
import io.github.trentmkelly.abandonedcities.planner.Terrain;
import io.github.trentmkelly.abandonedcities.planner.Town;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;

import javax.imageio.ImageIO;
import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.Rectangle;
import java.awt.RenderingHints;
import java.awt.geom.Ellipse2D;
import java.awt.geom.Line2D;
import java.awt.geom.Path2D;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.TreeMap;
import java.util.stream.Collectors;

/** Draws what the planner decided: one map of the region, and one sheet for each of its largest cities. */
public final class RenderMaps {

    private static final int MAP = 1400;
    private static final int SHEET = 1000;
    private static final int PANEL = 400;
    private static final Color INK = new Color(0x22252b);

    private final Terrain terrain;
    private final Planner planner;

    private RenderMaps(Terrain terrain, Planner planner) {
        this.terrain = terrain;
        this.planner = planner;
    }

    public static void main(String[] args) throws IOException {
        File folder = new File(args[0]);
        long seed = Long.parseLong(args[1]);
        int half = Integer.parseInt(args[2]) / 2;
        WorldOptions options = WorldOptions.withSpacing(Integer.parseInt(args[3]));
        int sheets = Integer.parseInt(args[4]);

        Terrain terrain = new FakeTerrain(seed);
        Planner planner = new Planner(seed, terrain, options, Catalog.builtIn());
        RenderMaps maps = new RenderMaps(terrain, planner);
        folder.mkdirs();

        long start = System.nanoTime();
        List<City> cities = planner.citiesIn(-half, -half, half, half);
        List<Highway> highways = planner.highwaysNear(-half, -half, half, half);
        System.out.printf("Seed %d: %d cities and %d highways planned in %d ms%n", seed, cities.size(), highways.size(),
                (System.nanoTime() - start) / 1_000_000);
        ImageIO.write(maps.region(half, cities, highways), "png", new File(folder, "seed" + seed + "-region.png"));

        for (City city : cities.stream().sorted(Comparator.comparingInt(City::radius).reversed()).limit(sheets).toList()) {
            start = System.nanoTime();
            CityPlan plan = planner.plan(city);
            long rough = System.nanoTime();
            CityLayout layout = planner.layout(city);
            System.out.printf("  %s (%s, radius %d) planned in %d ms, laid out in %d ms: %d streets, %d lots, %d stations%n",
                    city.name(), city.identity().purpose().name(), city.radius(), (rough - start) / 1_000_000,
                    (System.nanoTime() - rough) / 1_000_000, layout.streets().size(), layout.lots().lots().size(),
                    layout.subway().stations().size());
            String file = "seed" + seed + "-" + city.name().toLowerCase(Locale.ROOT).replace(' ', '_') + ".png";
            ImageIO.write(maps.sheet(plan), "png", new File(folder, file));
            ImageIO.write(maps.streets(layout), "png", new File(folder, file.replace(".png", "-streets.png")));
        }
        ImageIO.write(maps.towns(planner.townsIn(-half, -half, half, half)), "png", new File(folder, "seed" + seed + "-towns.png"));
    }

    /** The street maps of the first few towns, side by side. */
    private BufferedImage towns(List<Town> towns) {
        int columns = 5;
        int width = 440;
        List<Town> shown = towns.stream().limit(columns * 3).toList();
        BufferedImage sheet = new BufferedImage(width * columns, width * Math.max(1, Math.ceilDiv(shown.size(), columns)), BufferedImage.TYPE_INT_RGB);
        Graphics2D g = graphics(sheet);
        for (int i = 0; i < shown.size(); i++) {
            Town town = shown.get(i);
            CityLayout layout = planner.layout(town);
            BufferedImage streets = streets(layout);
            Graphics2D on = graphics(streets);
            on.setColor(new Color(0x3b3d42));
            on.setStroke(new BasicStroke(7));
            Road road = planner.roadTo(town);
            for (int n = 1; road != null && n < road.points().size(); n++) {
                Road.Point a = road.points().get(n - 1);
                Road.Point b = road.points().get(n);
                on.draw(new Line2D.Double(a.x() - layout.plan().minX(), a.z() - layout.plan().minZ(), b.x() - layout.plan().minX(), b.z() - layout.plan().minZ()));
            }
            on.dispose();
            int x = i % columns * width;
            int y = i / columns * width;
            g.drawImage(streets, x + (width - streets.getWidth()) / 2, y + (width - streets.getHeight()) / 2, null);
            g.setFont(new Font(Font.SANS_SERIF, Font.BOLD, 14));
            label(g, town.name() + ", " + town.place().identity().purpose().name().toLowerCase(Locale.ROOT), x + 10, y + 20);
            label(g, layout.plan().landmarks().stream().map(each -> each.type().name()).collect(Collectors.joining(", ")), x + 10, y + 38);
        }
        g.dispose();
        return sheet;
    }

    private BufferedImage region(int half, List<City> cities, List<Highway> highways) {
        BufferedImage image = new BufferedImage(MAP, MAP, BufferedImage.TYPE_INT_RGB);
        double scale = MAP / (half * 2.0);
        land(image, -half, -half, scale, 0);
        Graphics2D g = graphics(image);

        for (Town town : planner.townsIn(-half, -half, half, half)) {
            Road road = planner.roadTo(town);
            if (road != null) {
                road(g, road, -half, -half, scale, 1.3f, new Color(0x6b5a45));
            }
        }
        for (Highway highway : highways) {
            road(g, highway.road(), -half, -half, scale, 5f, INK);
        }
        for (Highway highway : highways) {
            road(g, highway.road(), -half, -half, scale, 2.6f, new Color(0xf2c14e));
        }
        g.setFont(new Font(Font.SANS_SERIF, Font.PLAIN, 10));
        for (Town town : planner.townsIn(-half, -half, half, half)) {
            double x = (town.x() + half) * scale;
            double z = (town.z() + half) * scale;
            dot(g, x, z, 3, new Color(0xf5efe0));
            label(g, town.name(), x + 5, z + 4);
        }
        for (City city : cities) {
            double x = (city.x() + half) * scale;
            double z = (city.z() + half) * scale;
            dot(g, x, z, Math.max(5, city.radius() * scale * 0.5), Color.decode(city.identity().material().colour()));
            g.setFont(new Font(Font.SANS_SERIF, Font.BOLD, 15));
            double edge = city.radius() * scale * 0.5 + 6;
            label(g, city.name(), x + edge, z);
            g.setFont(new Font(Font.SANS_SERIF, Font.PLAIN, 11));
            label(g, city.identity().purpose().name() + ", " + city.identity().ending().name().toLowerCase(Locale.ROOT),
                    x + edge, z + 13);
        }
        g.dispose();
        return image;
    }

    private BufferedImage sheet(CityPlan plan) {
        City city = plan.city();
        BufferedImage image = new BufferedImage(SHEET + PANEL, SHEET, BufferedImage.TYPE_INT_RGB);
        int half = city.radius() * CityPlan.REACH_PERCENT / 100;
        int minX = city.x() - half;
        int minZ = city.z() - half;
        double scale = SHEET / (half * 2.0);
        land(image, minX, minZ, scale, PANEL);

        for (int px = 0; px < SHEET; px++) {
            for (int pz = 0; pz < SHEET; pz++) {
                int x = minX + (int) (px / scale);
                int z = minZ + (int) (pz / scale);
                CityPlan.District district = plan.districtAt(x, z);
                if (district != CityPlan.District.NONE) {
                    Color colour = shade(colour(district), 1.12 - plan.densityAt(x, z) * 0.62);
                    image.setRGB(px, pz, mix(image.getRGB(px, pz), colour.getRGB(), 0.82));
                }
            }
        }

        Graphics2D g = graphics(image);
        g.setClip(0, 0, SHEET, SHEET);
        for (Highway highway : planner.highwaysOf(city)) {
            road(g, highway.road(), minX, minZ, scale, 8f, INK);
            road(g, highway.road(), minX, minZ, scale, 4.5f, new Color(0xf2c14e));
        }
        g.setFont(new Font(Font.SANS_SERIF, Font.BOLD, 12));
        for (CityPlan.Landmark landmark : plan.landmarks()) {
            double size = Math.max(9, landmark.type().size() * scale);
            double x = (landmark.x() - minX) * scale;
            double z = (landmark.z() - minZ) * scale;
            g.setColor(colour(landmark.type().tier()));
            g.fillRect((int) (x - size / 2), (int) (z - size / 2), (int) size, (int) size);
            g.setColor(INK);
            g.setStroke(new BasicStroke(1.5f));
            g.drawRect((int) (x - size / 2), (int) (z - size / 2), (int) size, (int) size);
        }
        List<Rectangle> taken = new ArrayList<>();
        for (CityPlan.Landmark landmark : plan.landmarks()) {
            double size = Math.max(9, landmark.type().size() * scale);
            String text = landmark.type().name();
            double x = (landmark.x() - minX) * scale + size / 2 + 4;
            int width = g.getFontMetrics().stringWidth(text);
            if (x + width > SHEET - 4) {
                x -= size + 8 + width;
            }
            Rectangle box = new Rectangle((int) x, (int) ((landmark.z() - minZ) * scale) - 8, width, 14);
            while (taken.stream().anyMatch(box::intersects)) {
                box.y += 5;
            }
            taken.add(box);
            label(g, text, x, box.y + 12);
        }
        g.setClip(null);
        panel(g, plan);
        g.dispose();
        return image;
    }

    /** One pixel per block: every street, lot and building, with shadows to show how tall they are. */
    private BufferedImage streets(CityLayout layout) {
        CityPlan plan = layout.plan();
        LotMap lots = layout.lots();
        int size = plan.width();
        BufferedImage image = new BufferedImage(size, size, BufferedImage.TYPE_INT_RGB);
        land(image, plan.minX(), plan.minZ(), 1, 0);
        Color wall = Color.decode(plan.city().identity().material().colour());
        for (int px = 0; px < size; px++) {
            for (int pz = 0; pz < size; pz++) {
                int x = plan.minX() + px;
                int z = plan.minZ() + pz;
                Street.Kind road = lots.roadAt(x, z);
                Lot lot = lots.lotAt(x, z);
                Color colour = null;
                if (road != null) {
                    colour = switch (road) {
                        case CANAL -> new Color(0x4d86a8);
                        case LANE -> new Color(0x8b8378);
                        case HIGHWAY, GRAND_AVENUE -> new Color(0x4f5257);
                        default -> new Color(0x63666b);
                    };
                } else if (lots.isPavement(x, z)) {
                    colour = new Color(0xa9a69e);
                } else if (lot != null && lots.isBuilt(x, z)) {
                    boolean edge = !lots.isBuilt(x + 1, z) || !lots.isBuilt(x - 1, z) || !lots.isBuilt(x, z + 1)
                            || !lots.isBuilt(x, z - 1) || lots.lotAt(x + 1, z) != lot || lots.lotAt(x, z + 1) != lot;
                    Color roof = switch (lot.use()) {
                        case OFFICES -> new Color(mix(wall.getRGB(), 0x8fa3b8, 0.55));
                        case WAREHOUSE -> new Color(mix(wall.getRGB(), 0x7c8286, 0.6));
                        case SHOP -> new Color(mix(wall.getRGB(), 0xd8a24a, 0.35));
                        case LANDMARK -> colour(plan.landmarks().get(lot.landmark()).type().tier());
                        default -> wall;
                    };
                    colour = shade(roof, edge ? 0.55 : 0.82 + Math.min(0.5, lot.storeys() * 0.028));
                } else if (lot != null) {
                    colour = lot.use() == Lot.Use.PARK ? new Color(0x5f9150) : lot.use() == Lot.Use.FIELD ? shade(new Color(0xc9b458), 0.8 + lot.area() % 7 * 0.05)
                            : new Color(mix(image.getRGB(px, pz), 0xb5ab8e, lot.use() == Lot.Use.HOUSE ? 0.15 : 0.55));
                }
                if (colour != null) {
                    // Look towards the sun for anything tall enough to block it
                    for (int d = 2; d < 60; d += 2) {
                        Lot other = lots.lotAt(x - d, z - d);
                        if (other != null && other != lot && lots.isBuilt(x - d, z - d)
                                && other.storeys() - (lot != null && lots.isBuilt(x, z) ? lot.storeys() : 0) > d * 0.7) {
                            colour = shade(colour, 0.66);
                            break;
                        }
                    }
                    image.setRGB(px, pz, colour.getRGB());
                }
            }
        }

        Graphics2D g = graphics(image);
        for (Subway.Line line : layout.subway().lines()) {
            g.setStroke(new BasicStroke(5, BasicStroke.CAP_ROUND, BasicStroke.JOIN_ROUND, 1, new float[]{12, 9}, 0));
            Color colour = Color.decode(line.colour());
            g.setColor(new Color(colour.getRed(), colour.getGreen(), colour.getBlue(), 190));
            Path2D path = new Path2D.Double();
            for (Street.Vec point : line.track()) {
                if (path.getCurrentPoint() == null) {
                    path.moveTo(point.x() - plan.minX(), point.z() - plan.minZ());
                } else {
                    path.lineTo(point.x() - plan.minX(), point.z() - plan.minZ());
                }
            }
            g.draw(path);
        }
        g.setFont(new Font(Font.SANS_SERIF, Font.BOLD, 17));
        for (int i = 0; i < layout.subway().stations().size(); i++) {
            Subway.Station station = layout.subway().stations().get(i);
            double x = station.x() - plan.minX();
            double z = station.z() - plan.minZ();
            dot(g, x, z, layout.subway().isInterchange(i) ? 11 : 7, Color.WHITE);
            label(g, station.name(), x + 13, z + 6);
        }
        g.dispose();
        return image;
    }

    private void panel(Graphics2D g, CityPlan plan) {
        City city = plan.city();
        Identity identity = city.identity();
        g.setColor(new Color(0xf5efe0));
        g.fillRect(SHEET, 0, PANEL, SHEET);
        int x = SHEET + 24;
        int y = 52;
        g.setColor(INK);
        g.setFont(new Font(Font.SERIF, Font.BOLD, 32));
        g.drawString(city.name(), x, y);
        g.setFont(new Font(Font.SANS_SERIF, Font.PLAIN, 14));
        g.drawString("About " + city.radius() * 2 + " blocks across, at " + city.x() + ", " + city.z(), x, y += 26);
        y += 14;
        String[][] rows = {{"Purpose", identity.purpose().name()}, {"Material", identity.material().name()},
                {"Buildings", identity.tradition().name()}, {"Fortunes", identity.fortune().name()},
                {"Known for", identity.quirk().name()}, {"Ending", identity.ending().name()}};
        for (String[] row : rows) {
            y += 24;
            g.setFont(new Font(Font.SANS_SERIF, Font.PLAIN, 14));
            g.setColor(new Color(0x7a7466));
            g.drawString(row[0], x, y);
            g.setColor(INK);
            g.setFont(new Font(Font.SANS_SERIF, Font.BOLD, 14));
            g.drawString(row[1], x + 86, y);
        }
        g.setColor(Color.decode(identity.material().colour()));
        g.fillRect(x + 300, 124, 40, 14);
        y += 20;
        g.setFont(new Font(Font.SANS_SERIF, Font.PLAIN, 14));
        for (CityPlan.District district : CityPlan.District.values()) {
            if (district != CityPlan.District.NONE) {
                y = key(g, x, y, colour(district), title(district.name()));
            }
        }
        y += 14;
        for (LandmarkType.Tier tier : LandmarkType.Tier.values()) {
            y = key(g, x, y, colour(tier), title(tier.name()) + " landmark");
            for (String line : plan.landmarks().stream().filter(l -> l.type().tier() == tier)
                    .collect(Collectors.groupingBy(l -> l.type().name(), TreeMap::new,
                            Collectors.counting()))
                    .entrySet().stream().map(e -> e.getKey() + (e.getValue() > 1 ? " x" + e.getValue() : "")).toList()) {
                g.drawString(line, x + 26, y += 19);
            }
        }
    }

    private static int key(Graphics2D g, int x, int y, Color colour, String text) {
        y += 22;
        g.setColor(colour);
        g.fillRect(x, y - 12, 16, 14);
        g.setColor(INK);
        g.setStroke(new BasicStroke(1));
        g.drawRect(x, y - 12, 16, 14);
        g.drawString(text, x + 26, y);
        return y;
    }

    /** Shaded relief, tinted by climate. */
    private void land(BufferedImage image, int minX, int minZ, double scale, int panel) {
        int sea = terrain.seaLevel();
        for (int px = 0; px < image.getWidth() - panel; px++) {
            for (int pz = 0; pz < image.getHeight(); pz++) {
                int x = minX + (int) (px / scale);
                int z = minZ + (int) (pz / scale);
                double h = terrain.height(x, z);
                Color colour;
                if (h < sea) {
                    colour = shade(new Color(0x5b8fb0), Math.max(0.55, 1 - (sea - h) / 70));
                } else {
                    double warm = terrain.temperature(x, z);
                    double wet = terrain.moisture(x, z);
                    int cold = mix(0xdfe5e6, 0xa9bfa6, clamp(warm / 0.3));
                    int mild = mix(cold, 0x93ad72, clamp((warm - 0.25) / 0.2));
                    int hot = mix(0xdcc68f, 0x6d9a52, clamp((wet - 0.3) / 0.35));
                    int base = mix(mild, hot, clamp((warm - 0.52) / 0.12));
                    base = mix(base, 0xa39c92, clamp((h - 105) / 45));
                    int step = (int) Math.max(6, 1 / scale);
                    double slope = (h - terrain.height(x + step, z + step)) / step;
                    colour = shade(new Color(base), clamp(1 - slope * 0.9, 0.55, 1.25));
                }
                image.setRGB(px, pz, colour.getRGB());
            }
        }
    }

    private static void road(Graphics2D g, Road road, int minX, int minZ, double scale, float width, Color colour) {
        List<Road.Point> points = road.points();
        for (int i = 1; i < points.size(); i++) {
            Road.Point a = points.get(i - 1);
            Road.Point b = points.get(i);
            boolean tunnel = b.kind() == Road.Kind.TUNNEL;
            boolean raised = b.kind() == Road.Kind.BRIDGE || b.kind() == Road.Kind.VIADUCT;
            g.setColor(colour.equals(INK) ? INK : tunnel ? new Color(0x8c5fa8) : raised ? new Color(0xe4572e) : colour);
            g.setStroke(new BasicStroke(width, BasicStroke.CAP_ROUND, BasicStroke.JOIN_ROUND));
            g.draw(new Line2D.Double((a.x() - minX) * scale, (a.z() - minZ) * scale, (b.x() - minX) * scale, (b.z() - minZ) * scale));
        }
    }

    private static void dot(Graphics2D g, double x, double z, double radius, Color colour) {
        Ellipse2D dot = new Ellipse2D.Double(x - radius, z - radius, radius * 2, radius * 2);
        g.setColor(colour);
        g.fill(dot);
        g.setColor(INK);
        g.setStroke(new BasicStroke(1.5f));
        g.draw(dot);
    }

    private static void label(Graphics2D g, String text, double x, double y) {
        g.setColor(new Color(255, 255, 255, 200));
        for (int dx = -1; dx <= 1; dx++) {
            for (int dy = -1; dy <= 1; dy++) {
                g.drawString(text, (float) x + dx, (float) y + dy);
            }
        }
        g.setColor(INK);
        g.drawString(text, (float) x, (float) y);
    }

    private static Graphics2D graphics(BufferedImage image) {
        Graphics2D g = image.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
        return g;
    }

    private static Color colour(CityPlan.District district) {
        return switch (district) {
            case OLD_CORE -> new Color(0xc98a5e);
            case DOWNTOWN -> new Color(0x8f86c9);
            case INNER -> new Color(0xd9b8a0);
            case INDUSTRIAL -> new Color(0x9aa3a8);
            case SUBURB -> new Color(0xe6dcb4);
            case MAIN_STREET -> new Color(0xd8a24a);
            case FARMLAND -> new Color(0xc9b458);
            case NONE -> Color.WHITE;
        };
    }

    private static Color colour(LandmarkType.Tier tier) {
        return switch (tier) {
            case CIVIC -> new Color(0x3d7dca);
            case TRADE -> new Color(0x2f9e6e);
            case WONDER -> new Color(0xd6336c);
        };
    }

    private static String title(String constant) {
        return constant.charAt(0) + constant.substring(1).toLowerCase(Locale.ROOT).replace('_', ' ');
    }

    private static Color shade(Color colour, double by) {
        return new Color((int) clamp(colour.getRed() * by, 0, 255), (int) clamp(colour.getGreen() * by, 0, 255),
                (int) clamp(colour.getBlue() * by, 0, 255));
    }

    private static int mix(int a, int b, double t) {
        int result = 0;
        for (int shift = 0; shift <= 16; shift += 8) {
            int ca = a >> shift & 255;
            int cb = b >> shift & 255;
            result |= (int) (ca + (cb - ca) * t) << shift;
        }
        return result;
    }

    private static double clamp(double value) {
        return clamp(value, 0, 1);
    }

    private static double clamp(double value, double min, double max) {
        return Math.max(min, Math.min(max, value));
    }
}
