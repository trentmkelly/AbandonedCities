package io.github.trentmkelly.abandonedcities.mend;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import net.minecraft.resources.Identifier;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

/** Which cities of the End players have begun to mend, and which chunks do not show it yet. */
final class MendState extends SavedData {

    /** A chunk that still looks as if some of the mended parts were broken: one bit for each. */
    record Wait(int x, int z, int missing) {

        static final Codec<Wait> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.INT.fieldOf("x").forGetter(Wait::x), Codec.INT.fieldOf("z").forGetter(Wait::z),
                Codec.INT.fieldOf("missing").forGetter(Wait::missing)).apply(i, Wait::new));
    }

    /** One city. */
    static final class Mended {

        static final Codec<Mended> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.INT.fieldOf("x").forGetter(city -> city.x), Codec.INT.fieldOf("z").forGetter(city -> city.z),
                Codec.INT.fieldOf("parts").forGetter(city -> city.parts), Wait.CODEC.listOf().optionalFieldOf("waiting", List.of()).forGetter(city -> city.waiting)).apply(i, Mended::new));

        final int x;
        final int z;
        /** One bit for each part that somebody mended. */
        int parts;
        /** From the middle outwards. */
        final List<Wait> waiting;

        Mended(int x, int z, int parts, List<Wait> waiting) {
            this.x = x;
            this.z = z;
            this.parts = parts;
            this.waiting = new ArrayList<>(waiting);
        }
    }

    private static final Codec<MendState> CODEC = RecordCodecBuilder.create(i -> i.group(Mended.CODEC.listOf().optionalFieldOf("cities", List.of()).forGetter(state -> state.cities))
            .apply(i, MendState::new));
    static final SavedDataType<MendState> TYPE = new SavedDataType<>(Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "mended"), MendState::new, CODEC, DataFixTypes.LEVEL);

    final List<Mended> cities;
    /** What is going on in each city right now. Not saved: whatever is not finished begins again. */
    private final Map<Mended, Works> works = new IdentityHashMap<>();

    private MendState() {
        this(List.of());
    }

    private MendState(List<Mended> cities) {
        this.cities = new ArrayList<>(cities);
    }

    Works works(Mended city) {
        return works.computeIfAbsent(city, key -> new Works());
    }
}
