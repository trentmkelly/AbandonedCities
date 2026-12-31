package io.github.trentmkelly.abandonedcities.paper;

import com.destroystokyo.paper.event.entity.EndermanAttackPlayerEvent;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.CityCommand;
import io.github.trentmkelly.abandonedcities.mend.Mending;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.sun.Suns;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.SavedOptions;
import io.papermc.paper.command.brigadier.Commands;
import io.papermc.paper.plugin.lifecycle.event.types.LifecycleEvents;
import net.minecraft.tags.StructureTags;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.structure.BuiltinStructures;
import org.bukkit.craftbukkit.CraftWorld;
import org.bukkit.craftbukkit.entity.CraftEnderman;
import org.bukkit.craftbukkit.generator.structure.CraftStructure;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.server.ServerLoadEvent;
import org.bukkit.event.world.AsyncStructureSpawnEvent;
import org.bukkit.event.world.WorldInitEvent;
import org.bukkit.generator.ChunkGenerator;
import org.bukkit.plugin.java.JavaPlugin;

import java.util.ArrayList;

public final class CitiesPlugin extends JavaPlugin implements Listener {
    private SavedOptions.Settings settings;

    @Override
    public void onEnable() {
        settings = SavedOptions.defaults();
        AbandonedCities.init();
        getServer().getPluginManager().registerEvents(this, this);
        getServer().getPluginManager().registerEvents(new CityItemsListener(), this);
        getLifecycleManager().registerEventHandler(LifecycleEvents.COMMANDS, event -> event.registrar().register(
                Commands.literal(AbandonedCities.MOD_ID)
                        .requires(source -> source.getSender().hasPermission("abandonedcities.locate"))
                        .executes(ctx -> {
                            var location = ctx.getSource().getLocation();
                            var target = ctx.getSource().getSender();
                            var cities = CityWorld.of(((CraftWorld) location.getWorld()).getHandle());
                            if (cities == null) {
                                target.sendMessage("There are no cities in this dimension");
                                return 0;
                            }
                            getServer().getScheduler().runTaskAsynchronously(this, () -> {
                                var results = new ArrayList<String>();
                                CityCommand.describe(cities, location.getBlockX(), location.getBlockZ(), results::add);
                                getServer().getScheduler().runTask(this, () -> results.forEach(target::sendMessage));
                            });
                            return 1;
                        }).build(), "Find nearby cities, towns and outposts"));
        getServer().getScheduler().runTaskTimer(this, () -> {
            for (var world : getServer().getWorlds()) {
                if (world.getGenerator() instanceof CityGenerator) {
                    var level = ((CraftWorld) world).getHandle();
                    Suns.tick(level);
                    Mending.tick(level);
                    level.players().forEach(((PaperPlatform) Platform.INSTANCE)::tick);
                }
            }
        }, 1, 1);
    }

    @Override
    public ChunkGenerator getDefaultWorldGenerator(String worldName, String id) {
        return new CityGenerator(settings);
    }

    @EventHandler
    public void checkSetup(ServerLoadEvent event) {
        if (getServer().getWorlds().stream().noneMatch(world -> world.getGenerator() instanceof CityGenerator)) {
            getLogger().warning("No world uses AbandonedCities. Set the generator under world-generators in config/paper-global.yml and restart.");
        }
    }

    @EventHandler
    public void prepare(WorldInitEvent event) {
        var world = (CraftWorld) event.getWorld();
        if (world.getGenerator() instanceof CityGenerator) {
            CityWorld cities = CityWorld.of(world.getHandle());
            getLogger().info(world.getName() + ": " + (cities == null ? "cities disabled" : cities.realm()));
        }
    }

    @EventHandler(ignoreCancelled = true)
    public void structure(AsyncStructureSpawnEvent event) {
        var world = (CraftWorld) event.getWorld();
        if (!(world.getGenerator() instanceof CityGenerator)) {
            return;
        }
        var cities = CityWorld.of(world.getHandle());
        if (cities != null) {
            var structure = CraftStructure.bukkitToMinecraftHolder(event.getStructure());
            var step = structure.value().step();
            if (cities.excludes(new ChunkPos(event.getChunkX(), event.getChunkZ()),
                    step == GenerationStep.Decoration.SURFACE_STRUCTURES, step == GenerationStep.Decoration.STRONGHOLDS,
                    structure.is(StructureTags.VILLAGE), structure.is(BuiltinStructures.END_CITY))) {
                event.setCancelled(true);
            }
        }
    }

    @EventHandler(ignoreCancelled = true)
    public void stare(EndermanAttackPlayerEvent event) {
        var mob = ((CraftEnderman) event.getEntity()).getHandle();
        if (mob.level().getBiome(mob.blockPosition()).is(CityWorld.MENDED_CITY)) {
            event.setCancelled(true);
        }
    }
}
