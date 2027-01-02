package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Mob;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/** Creatures can be told to stay close to a place, but this version does not save that with them. */
public final class Posts {

    /** The place and the distance. */
    static final String KEY = AbandonedCities.MOD_ID + ":post";

    private Posts() {
    }

    public static void resume(EntityJoinLevelEvent event) {
        if (!event.getLevel().isClientSide() && event.getEntity() instanceof Mob mob && mob.getPersistentData().contains(KEY)) {
            int[] post = mob.getPersistentData().getIntArray(KEY);
            if (post.length == 4) {
                mob.restrictTo(new BlockPos(post[0], post[1], post[2]), post[3]);
            }
        }
    }
}
