package io.github.trentmkelly.abandonedcities.game;

/** The sounds of the game that the mod uses. */
public enum Sound {

    END_PORTAL_SPAWN("block.end_portal.spawn"), END_PORTAL_FRAME_FILL("block.end_portal_frame.fill"), ENDERMAN_TELEPORT("entity.enderman.teleport"),
    BEACON_ACTIVATE("block.beacon.activate"), BEACON_AMBIENT("block.beacon.ambient"), BELL_RESONATE("block.bell.resonate"),
    AMETHYST_RESONATE("block.amethyst_block.resonate"), EXPLODE("entity.generic.explode"),
    IRON_DOOR_OPEN("block.iron_door.open"), IRON_DOOR_CLOSE("block.iron_door.close"),
    COPPER_TRAPDOOR_OPEN("block.copper_trapdoor.open"), COPPER_TRAPDOOR_CLOSE("block.copper_trapdoor.close"),
    COPPER_BULB_ON("block.copper_bulb.turn_on"), COPPER_BULB_OFF("block.copper_bulb.turn_off");

    public final String id;

    Sound(String id) {
        this.id = id;
    }
}
