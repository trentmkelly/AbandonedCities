package io.github.trentmkelly.abandonedcities.map;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Style;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;

/** One sheet of the map of the city whose centre is at this position. For regional maps, that is the middle of the sheet. */
public record OpenSheet(int cityX, int cityZ, Sheet sheet) {

    private static final Codec<Style> STYLE = Codec.intRange(0, Style.values().length - 1)
            .xmap(i -> Style.values()[i], Style::ordinal);

    public static final Codec<OpenSheet> CODEC = RecordCodecBuilder.create(instance -> instance.group(
            Codec.INT.fieldOf("city_x").forGetter(OpenSheet::cityX),
            Codec.INT.fieldOf("city_z").forGetter(OpenSheet::cityZ),
            STYLE.fieldOf("style").forGetter(open -> open.sheet.style()),
            Codec.INT.fieldOf("x").forGetter(open -> open.sheet.centreX()),
            Codec.INT.fieldOf("z").forGetter(open -> open.sheet.centreZ()),
            Codec.intRange(0, CityMap.WIDEST).fieldOf("scale").forGetter(open -> open.sheet.scale())
    ).apply(instance, (cityX, cityZ, style, x, z, scale) -> new OpenSheet(cityX, cityZ, new Sheet(style, x, z, scale))));

    static final StreamCodec<RegistryFriendlyByteBuf, OpenSheet> STREAM_CODEC = ByteBufCodecs.fromCodecWithRegistries(CODEC);

    OpenSheet turnedTo(Sheet other) {
        return new OpenSheet(cityX, cityZ, other);
    }
}
