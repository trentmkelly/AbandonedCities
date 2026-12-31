package io.github.trentmkelly.abandonedcities.sun;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import net.minecraft.resources.Identifier;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

import java.util.ArrayList;
import java.util.List;

/** What players changed about the suns of a world, and which chunks do not show it yet. */
final class SunState extends SavedData {

    /** A chunk of a district that is to be lit again, at any time after now. */
    record Wait(int cityX, int cityZ, int district, int chunkX, int chunkZ) {

        static final Codec<Wait> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.INT.fieldOf("city_x").forGetter(Wait::cityX), Codec.INT.fieldOf("city_z").forGetter(Wait::cityZ),
                Codec.INT.fieldOf("district").forGetter(Wait::district), Codec.INT.fieldOf("x").forGetter(Wait::chunkX), Codec.INT.fieldOf("z").forGetter(Wait::chunkZ)).apply(i, Wait::new));
    }

    /** A sun that somebody gave one crystal too many. */
    record Surge(int cityX, int cityZ, int ticksLeft) {

        static final Codec<Surge> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.INT.fieldOf("city_x").forGetter(Surge::cityX), Codec.INT.fieldOf("city_z").forGetter(Surge::cityZ),
                Codec.INT.fieldOf("ticks_left").forGetter(Surge::ticksLeft)).apply(i, Surge::new));
    }

    private static final Codec<SunState> CODEC = RecordCodecBuilder.create(i -> i.group(Wait.CODEC.listOf().optionalFieldOf("waiting", List.of()).forGetter(state -> state.waiting),
            Surge.CODEC.listOf().optionalFieldOf("surges", List.of()).forGetter(state -> state.surges)).apply(i, SunState::new));
    static final SavedDataType<SunState> TYPE = new SavedDataType<>(Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "suns"), SunState::new, CODEC, DataFixTypes.LEVEL);

    /** In the order in which the light reaches them. */
    final List<Wait> waiting;
    final List<Surge> surges;

    private SunState() {
        this(List.of(), List.of());
    }

    private SunState(List<Wait> waiting, List<Surge> surges) {
        this.waiting = new ArrayList<>(waiting);
        this.surges = new ArrayList<>(surges);
    }
}
