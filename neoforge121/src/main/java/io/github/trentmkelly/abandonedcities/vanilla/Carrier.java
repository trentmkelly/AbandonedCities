package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.game.Reader;
import io.github.trentmkelly.abandonedcities.game.Text;
import net.minecraft.server.level.ServerPlayer;

final class Carrier extends Body implements Reader {

    final ServerPlayer player;

    Carrier(ServerPlayer player) {
        super(player);
        this.player = player;
    }

    @Override
    public int clock() {
        return player.tickCount + player.getId();
    }

    @Override
    public float pitch() {
        return player.getXRot();
    }

    @Override
    public boolean isOffHandFree() {
        return player.getOffhandItem().isEmpty();
    }

    @Override
    public void tell(Text text) {
        player.displayClientMessage(Texts.of(text), true);
    }
}
