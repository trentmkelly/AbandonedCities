package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayList;
import java.util.List;

/**
 * A city's character, chosen once before anything is laid out. Each choice can depend on the site and on the
 * choices before it, so the parts belong together instead of being an even mix of everything.
 */
public record Identity(String name, Trait purpose, Trait material, Trait tradition, Trait fortune, Trait ending,
                       Trait quirk) {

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
