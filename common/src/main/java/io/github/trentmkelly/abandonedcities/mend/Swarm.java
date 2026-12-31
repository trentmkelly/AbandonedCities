package io.github.trentmkelly.abandonedcities.mend;

import io.github.trentmkelly.abandonedcities.builder.BrokenSite.Flight;
import io.github.trentmkelly.abandonedcities.worldgen.BlockName;
import it.unimi.dsi.fastutil.ints.IntArrayList;
import it.unimi.dsi.fastutil.ints.IntList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.protocol.game.ClientboundEntityPositionSyncPacket;
import net.minecraft.network.protocol.game.ClientboundRemoveEntitiesPacket;
import net.minecraft.network.protocol.game.ClientboundSetEntityDataPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.level.storage.TagValueInput;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** Blocks on their way home. Only those who are near ever hear of them; the world itself does not know them. */
final class Swarm {

    /** Ticks they take. */
    static final int TIME = 44;
    /** Clients have to know a thing before they can be told that it moves. */
    private static final int DELAY = 2;
    private static final double NEAR = 224;

    private final List<ServerPlayer> watching;
    private final List<Display> blocks;
    private final List<Flight> flights;
    private int age;

    private Swarm(List<ServerPlayer> watching, List<Display> blocks, List<Flight> flights) {
        this.watching = watching;
        this.blocks = blocks;
        this.flights = flights;
    }

    /** Null if there is nothing to see, or nobody who could. */
    static Swarm launch(ServerLevel level, List<Flight> flights) {
        if (flights.isEmpty()) {
            return null;
        }
        Flight first = flights.getFirst();
        List<ServerPlayer> watching = level.players().stream().filter(player -> player.position().distanceTo(new Vec3(first.x(), first.y(), first.z())) < NEAR).toList();
        if (watching.isEmpty()) {
            return null;
        }
        List<Display> blocks = new ArrayList<>();
        for (Flight flight : flights) {
            Display.BlockDisplay display = new Display.BlockDisplay(EntityTypes.BLOCK_DISPLAY, level);
            CompoundTag tag = new CompoundTag();
            tag.put("block_state", NbtUtils.writeBlockState(BlockName.of(flight.block()).state()));
            tag.putInt("teleport_duration", TIME - DELAY);
            tag.putFloat("view_range", 4);
            CompoundTag light = new CompoundTag();
            light.putInt("sky", 15);
            light.putInt("block", 12);
            tag.put("brightness", light);
            display.load(TagValueInput.create(ProblemReporter.DISCARDING, level.registryAccess(), tag));
            display.setPos(flight.fromX(), flight.fromY(), flight.fromZ());
            blocks.add(display);
            ClientboundAddEntityPacket hello = new ClientboundAddEntityPacket(display.getId(), display.getUUID(), display.getX(), display.getY(), display.getZ(), 0, 0,
                    EntityTypes.BLOCK_DISPLAY, 0, Vec3.ZERO, 0);
            ClientboundSetEntityDataPacket looks = new ClientboundSetEntityDataPacket(display.getId(), display.getEntityData().getNonDefaultValues());
            for (ServerPlayer player : watching) {
                player.connection.send(hello);
                player.connection.send(looks);
            }
        }
        return new Swarm(watching, blocks, flights);
    }

    void tick() {
        if (++age == DELAY) {
            for (int i = 0; i < blocks.size(); i++) {
                Display display = blocks.get(i);
                Flight flight = flights.get(i);
                display.setPos(flight.x(), flight.y(), flight.z());
                ClientboundEntityPositionSyncPacket home = ClientboundEntityPositionSyncPacket.of(display);
                watching.forEach(player -> player.connection.send(home));
            }
        }
    }

    void land() {
        IntList all = new IntArrayList();
        blocks.forEach(display -> all.add(display.getId()));
        watching.forEach(player -> player.connection.send(new ClientboundRemoveEntitiesPacket(all)));
    }
}
