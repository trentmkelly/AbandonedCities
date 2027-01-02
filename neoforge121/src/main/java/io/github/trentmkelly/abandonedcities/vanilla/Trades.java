package io.github.trentmkelly.abandonedcities.vanilla;

import com.google.gson.Gson;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.common.BasicItemListing;
import net.neoforged.neoforge.event.village.VillagerTradesEvent;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.Objects;

/** What villagers sell cannot come from a data pack in this version, so the build puts all of it into one file, see resources.gradle. */
public final class Trades {

    private record Stack(String id, Integer count) {

        ItemStack make() {
            return new ItemStack(BuiltInRegistries.ITEM.getOptional(ResourceLocation.parse(id)).orElseThrow(() -> new IllegalStateException("No item called " + id)), count == null ? 1 : count);
        }
    }

    private record Offer(String profession, int level, Stack wants, Stack gives, int max_uses, int xp, float reputation_discount) {
    }

    private static final Offer[] OFFERS = read();

    private Trades() {
    }

    private static Offer[] read() {
        try (InputStreamReader reader = new InputStreamReader(Objects.requireNonNull(Trades.class.getResourceAsStream("/abandonedcities/trades.json")), StandardCharsets.UTF_8)) {
            return new Gson().fromJson(reader, Offer[].class);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    public static void offer(VillagerTradesEvent event) {
        ResourceLocation profession = BuiltInRegistries.VILLAGER_PROFESSION.getKey(event.getType());
        for (Offer offer : OFFERS) {
            if (ResourceLocation.withDefaultNamespace(offer.profession).equals(profession)) {
                event.getTrades().get(offer.level).add(new BasicItemListing(offer.wants.make(), offer.gives.make(), offer.max_uses, offer.xp, offer.reputation_discount));
            }
        }
    }
}
