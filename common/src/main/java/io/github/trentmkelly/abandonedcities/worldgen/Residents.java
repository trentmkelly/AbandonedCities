package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.planner.Rand;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.DoubleTag;
import net.minecraft.nbt.FloatTag;
import net.minecraft.nbt.IntArrayTag;
import net.minecraft.nbt.ListTag;

/** Describes creatures the way the game saves them, since nothing can be spawned while a chunk is still being made. */
final class Residents {

    /** How far guards stray from their post, in blocks. */
    private static final int BEAT = 14;
    private static final int GOLEM_BEAT = 40;
    private static final String[] CATS = {"tabby", "black", "red", "siamese", "british_shorthair", "calico", "persian", "ragdoll", "white", "jellie"};

    private Residents() {
    }

    /**
     * @param besideX  where inside its block it stands, usually 0.5 for the middle; the same for {@code besideZ}
     * @param people  the kind of villager that belongs into this land, such as {@code minecraft:taiga}
     * @param job     what a villager does, or {@code none}
     */
    static CompoundTag describe(BlockPos pos, double besideX, double besideZ, String kind, String job, String people, Rand rand) {
        CompoundTag mob = new CompoundTag();
        mob.putString("id", "minecraft:" + kind);
        ListTag at = new ListTag();
        at.add(DoubleTag.valueOf(pos.getX() + besideX));
        at.add(DoubleTag.valueOf(pos.getY()));
        at.add(DoubleTag.valueOf(pos.getZ() + besideZ));
        mob.put("Pos", at);
        ListTag facing = new ListTag();
        facing.add(FloatTag.valueOf((float) rand.between(0, 360)));
        facing.add(FloatTag.valueOf(0));
        mob.put("Rotation", facing);
        mob.putBoolean("PersistenceRequired", true);
        switch (kind) {
            case "villager" -> {
                CompoundTag data = new CompoundTag();
                data.putString("type", people);
                data.putString("profession", "minecraft:" + job);
                data.putInt("level", 1);
                mob.put("VillagerData", data);
                mob.putBoolean("VillagerDataFinalized", true);
                // Somebody without any experience forgets their job before they have found their workplace
                mob.putInt("Xp", job.equals("none") ? 0 : 1);
            }
            case "pillager" -> {
                hold(mob, "crossbow");
                stay(mob, pos, BEAT);
            }
            case "vindicator" -> {
                hold(mob, "iron_axe");
                stay(mob, pos, BEAT);
            }
            case "iron_golem" -> stay(mob, pos, GOLEM_BEAT);
            case "cat" -> mob.putString("variant", "minecraft:" + CATS[rand.nextInt(CATS.length)]);
            case "parrot" -> mob.putInt("Variant", rand.nextInt(5));
            default -> {
            }
        }
        return mob;
    }

    private static void hold(CompoundTag mob, String item) {
        CompoundTag stack = new CompoundTag();
        stack.putString("id", "minecraft:" + item);
        stack.putInt("count", 1);
        CompoundTag equipment = new CompoundTag();
        equipment.put("mainhand", stack);
        mob.put("equipment", equipment);
    }

    private static void stay(CompoundTag mob, BlockPos pos, int radius) {
        mob.put("home_pos", new IntArrayTag(new int[]{pos.getX(), pos.getY(), pos.getZ()}));
        mob.putInt("home_radius", radius);
    }
}
