package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.game.Lettering;
import io.github.trentmkelly.abandonedcities.game.Resident;
import net.minecraft.core.QuartPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.DoubleTag;
import net.minecraft.nbt.FloatTag;
import net.minecraft.nbt.IntArrayTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.world.entity.npc.villager.VillagerType;
import net.minecraft.world.level.chunk.ChunkAccess;

import java.util.function.DoubleFunction;

/** Describes creatures the way the game saves them, since nothing can be spawned while a chunk is still being made. */
final class Tags {

    private Tags() {
    }

    static CompoundTag of(Resident resident, ChunkAccess chunk) {
        CompoundTag mob = new CompoundTag();
        mob.putString("id", "minecraft:" + resident.kind());
        mob.put("Pos", doubles(resident.x(), resident.y(), resident.z()));
        mob.put("Rotation", floats(resident.facing(), 0));
        mob.putBoolean("PersistenceRequired", true);
        if (resident.holds() != null) {
            CompoundTag stack = new CompoundTag();
            stack.putString("id", "minecraft:" + resident.holds());
            stack.putInt("count", 1);
            CompoundTag equipment = new CompoundTag();
            equipment.put("mainhand", stack);
            mob.put("equipment", equipment);
        }
        if (resident.post() != null) {
            mob.put("home_pos", new IntArrayTag(resident.post()));
            mob.putInt("home_radius", resident.beat());
        }
        switch (resident.kind()) {
            case "villager" -> {
                CompoundTag data = new CompoundTag();
                data.putString("type", VillagerType.byBiome(chunk.getBiome(quart(resident.x()), quart(resident.y()), quart(resident.z()))).identifier().toString());
                data.putString("profession", "minecraft:" + resident.job());
                data.putInt("level", 1);
                mob.put("VillagerData", data);
                mob.putBoolean("VillagerDataFinalized", true);
                // Somebody without any experience forgets their job before they have found their workplace
                mob.putInt("Xp", resident.job().equals("none") ? 0 : 1);
            }
            case "cat" -> mob.putString("variant", "minecraft:" + resident.variant());
            case "parrot" -> mob.putInt("Variant", Integer.parseInt(resident.variant()));
            default -> {
            }
        }
        return mob;
    }

    private static int quart(double at) {
        return QuartPos.fromBlock((int) Math.floor(at));
    }

    /** A text display. */
    static CompoundTag of(Lettering lettering) {
        CompoundTag display = new CompoundTag();
        display.putString("id", "minecraft:text_display");
        display.put("Pos", doubles(lettering.x(), lettering.y(), lettering.z()));
        display.put("Rotation", floats(lettering.facing(), 0));
        CompoundTag content = new CompoundTag();
        content.putString("text", lettering.text());
        content.putString("color", "#%06x".formatted(lettering.colour()));
        content.putBoolean("bold", true);
        display.put("text", content);
        display.putInt("line_width", 1000);
        display.putInt("background", 0);
        display.putFloat("view_range", 2);
        CompoundTag shape = new CompoundTag();
        shape.put("translation", floats(0, 0, 0));
        shape.put("left_rotation", floats(0, 0, 0, 1));
        shape.put("scale", floats(lettering.scale(), lettering.scale(), lettering.scale()));
        shape.put("right_rotation", floats(0, 0, 0, 1));
        display.put("transformation", shape);
        return display;
    }

    private static ListTag doubles(double... values) {
        return list(DoubleTag::valueOf, values);
    }

    private static ListTag floats(double... values) {
        return list(value -> FloatTag.valueOf((float) value), values);
    }

    private static ListTag list(DoubleFunction<Tag> kind, double... values) {
        ListTag list = new ListTag();
        for (double value : values) {
            list.add(kind.apply(value));
        }
        return list;
    }
}
