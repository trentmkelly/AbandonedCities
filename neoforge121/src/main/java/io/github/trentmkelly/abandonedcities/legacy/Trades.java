package io.github.trentmkelly.abandonedcities.legacy;

import com.google.gson.Gson;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.BasicItemListing;
import net.neoforged.neoforge.event.village.VillagerTradesEvent;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;

/** 1.21.1 uses a trade event instead of loading offers from data packs. */
@EventBusSubscriber(modid = AbandonedCities.MOD_ID)
public final class Trades {
    private record Stack(String id, Integer count) {
        ItemStack make() {
            var item = BuiltInRegistries.ITEM.getOptional(ResourceLocation.parse(id)).orElseThrow();
            return new ItemStack(item, count == null ? 1 : count);
        }
    }

    private record Trade(String profession, int level, Stack wants, Stack gives,
                         int max_uses, int xp, float reputation_discount) {}

    private static final Trade[] OFFERS = readOffers();

    private static Trade[] readOffers() {
        try (var stream = Trades.class.getResourceAsStream("/abandonedcities-trades.json")) {
            if (stream == null) throw new IllegalStateException("Missing Abandoned Cities trades");
            return new Gson().fromJson(new InputStreamReader(stream, StandardCharsets.UTF_8), Trade[].class);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    @SubscribeEvent
    public static void register(VillagerTradesEvent event) {
        var profession = BuiltInRegistries.VILLAGER_PROFESSION.getKey(event.getType());
        for (var offer : OFFERS) {
            if (ResourceLocation.withDefaultNamespace(offer.profession).equals(profession)) {
                event.getTrades().get(offer.level).add(new BasicItemListing(offer.wants.make(), offer.gives.make(),
                        offer.max_uses, offer.xp, offer.reputation_discount));
            }
        }
    }
}
