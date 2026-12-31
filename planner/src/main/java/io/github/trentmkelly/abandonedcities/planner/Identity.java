package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayList;
import java.util.List;

/**
 * A city's character, chosen once before anything is laid out. Each choice can depend on the site and on the
 * choices before it, so the parts belong together instead of being an even mix of everything.
 */
public record Identity(String name, Trait purpose, Trait material, Trait tradition, Trait fortune, Trait ending,
                       Trait quirk) {

    private static final Trait ORDINARY = new Trait("ordinary", "Ordinary", 1, null, null, null, null, null);

    static Identity choose(Rand rand, Catalog catalog, SiteSurvey site) {
        List<String> chosen = new ArrayList<>();
        Trait purpose = pick(rand, catalog.purposes(), site, chosen);
        Trait material = pick(rand, catalog.materials(), site, chosen);
        Trait tradition = pick(rand, catalog.traditions(), site, chosen);
        Trait fortune = pick(rand, catalog.fortunes(), site, chosen);
        Trait ending = pick(rand, catalog.endings(), site, chosen);
        Trait quirk = pick(rand, catalog.quirks(), site, chosen);
        String name = name(rand, catalog.nameParts(), purpose.names());
        return new Identity(name, purpose, material, tradition, fortune, ending, quirk);
    }

    /**
     * What a town is like. It was built and usually ended together with the closest city, as far as its own land allows.
     *
     * @param near      the closest city, or null
     * @param roadside  whether it lies beside a highway
     */
    static Identity forTown(Rand rand, Catalog catalog, SiteSurvey site, Identity near, boolean roadside) {
        List<String> chosen = new ArrayList<>(List.of(roadside ? "roadside" : "remote"));
        Trait trade = pick(rand, catalog.trades(), site, chosen);
        boolean sameEnd = rand.chance(0.8);
        Trait material = near != null && site.fits(near.material.requires()) ? near.material : pick(rand, catalog.materials(), site, chosen);
        Trait tradition = near != null ? near.tradition : pick(rand, catalog.traditions(), site, chosen);
        Trait fortune = near != null ? near.fortune : pick(rand, catalog.fortunes(), site, chosen);
        Trait ending = near != null && sameEnd && site.fits(near.ending.requires()) ? near.ending : pick(rand, catalog.endings(), site, chosen);
        String name = name(rand, catalog.nameParts(), trade.names().isEmpty() ? catalog.nameParts().townPatterns() : trade.names());
        return new Identity(name, trade, material, tradition, fortune, ending, ORDINARY);
    }

    /** The same place, if it had ended in another way. */
    Identity endedBy(Trait other) {
        return new Identity(name, purpose, material, tradition, fortune, other, quirk);
    }

    /** True if any part of the identity has this id. */
    public boolean has(String id) {
        return ids().contains(id);
    }

    List<String> ids() {
        return List.of(purpose.id(), material.id(), tradition.id(), fortune.id(), ending.id(), quirk.id());
    }

    private static Trait pick(Rand rand, List<Trait> options, SiteSurvey site, List<String> chosen) {
        double[] weights = new double[options.size()];
        double total = 0;
        for (int i = 0; i < weights.length; i++) {
            Trait option = options.get(i);
            weights[i] = site.fits(option.requires()) ? Trait.weightFor(option.weight(), option.favours(), chosen) : 0;
            total += weights[i];
        }
        if (total <= 0) {
            throw new IllegalStateException("No option fits " + site + " after " + chosen);
        }
        double roll = rand.nextDouble() * total;
        Trait result = null;
        for (int i = 0; i < weights.length; i++) {
            if (weights[i] > 0) {
                result = options.get(i);
                roll -= weights[i];
                if (roll < 0) {
                    break;
                }
            }
        }
        chosen.add(result.id());
        return result;
    }

    static String name(Rand rand, Catalog.NameParts parts, List<String> patterns) {
        String start = parts.starts().get(rand.nextInt(parts.starts().size()));
        String end = parts.ends().get(rand.nextInt(parts.ends().size()));
        String pattern = patterns.isEmpty() ? "{n}" : patterns.get(rand.nextInt(patterns.size()));
        // "Hall" + "low" should not become "Halllow"
        if (start.charAt(start.length() - 1) == end.charAt(0)) {
            end = end.substring(1);
        }
        return pattern.replace("{n}", start + end);
    }
}
