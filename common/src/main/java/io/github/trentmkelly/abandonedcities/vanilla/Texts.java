package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.game.Text;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;

final class Texts {

    private Texts() {
    }

    static MutableComponent of(Text text) {
        MutableComponent result = text.key() == null ? Component.literal(text.english())
                : Component.translatableWithFallback(text.key(), text.english(), text.arguments().stream().map(one -> one instanceof Text inner ? of(inner) : one).toArray());
        if (text.colour() >= 0) {
            result.withStyle(style -> style.withColor(text.colour()));
        }
        if (!text.shadow()) {
            result.withStyle(style -> style.withoutShadow());
        }
        text.more().forEach(next -> result.append(of(next)));
        return result;
    }

    /** For the description of an item, which would be in italics otherwise. */
    static Component upright(Text text) {
        return of(text).withStyle(style -> style.withItalic(false));
    }
}
