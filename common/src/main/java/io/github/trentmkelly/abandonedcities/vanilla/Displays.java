package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.game.Being;
import io.github.trentmkelly.abandonedcities.game.Phantoms;
import it.unimi.dsi.fastutil.ints.IntArrayList;
import it.unimi.dsi.fastutil.ints.IntList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.protocol.game.ClientboundEntityPositionSyncPacket;
import net.minecraft.network.protocol.game.ClientboundRemoveEntitiesPacket;
import net.minecraft.network.protocol.game.ClientboundSetEntityDataPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.level.storage.TagValueInput;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** Block displays that were never added to the world. Only those who watch hear of them. */
final class Displays implements Phantoms {

    private final List<? extends Being> watching;
    private final List<Path> paths;
    private final List<Display> blocks = new ArrayList<>();

    Displays(ServerLevel level, List<? extends Being> watching, List<Path> paths, int ticks) {
        this.watching = watching;
        this.paths = paths;
        for (Path path : paths) {
            Display.BlockDisplay display = new Display.BlockDisplay(EntityTypes.BLOCK_DISPLAY, level);
            CompoundTag tag = new CompoundTag();
            tag.put("block_state", NbtUtils.writeBlockState(VanillaBlock.state(path.block())));
            tag.putInt("teleport_duration", ticks);
            tag.putFloat("view_range", 4);
            CompoundTag light = new CompoundTag();
            light.putInt("sky", 15);
            light.putInt("block", 12);
            tag.put("brightness", light);
            display.load(TagValueInput.create(ProblemReporter.DISCARDING, level.registryAccess(), tag));
            display.setPos(path.fromX(), path.fromY(), path.fromZ());
            blocks.add(display);
            ServerWorld.send(watching, new ClientboundAddEntityPacket(display.getId(), display.getUUID(), display.getX(), display.getY(), display.getZ(), 0, 0,
                    EntityTypes.BLOCK_DISPLAY, 0, Vec3.ZERO, 0));
            ServerWorld.send(watching, new ClientboundSetEntityDataPacket(display.getId(), display.getEntityData().getNonDefaultValues()));
        }
    }

    @Override
    public void go() {
        for (int i = 0; i < blocks.size(); i++) {
            blocks.get(i).setPos(paths.get(i).x(), paths.get(i).y(), paths.get(i).z());
            ServerWorld.send(watching, ClientboundEntityPositionSyncPacket.of(blocks.get(i)));
        }
    }

    @Override
    public void vanish() {
        IntList all = new IntArrayList();
        blocks.forEach(display -> all.add(display.getId()));
        ServerWorld.send(watching, new ClientboundRemoveEntitiesPacket(all));
    }
}
