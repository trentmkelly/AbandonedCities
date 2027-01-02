package io.github.trentmkelly.abandonedcities.paper;

import com.destroystokyo.paper.event.entity.EndermanAttackPlayerEvent;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.CityCommand;
import io.github.trentmkelly.abandonedcities.game.CityBiome;
import io.github.trentmkelly.abandonedcities.vanilla.Cities;
import io.github.trentmkelly.abandonedcities.vanilla.ServerWorld;
import io.github.trentmkelly.abandonedcities.worldgen.Config;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;
import io.papermc.paper.command.brigadier.Commands;
import io.papermc.paper.plugin.lifecycle.event.types.LifecycleEvents;
import net.minecraft.tags.StructureTags;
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

public final class CitiesPlugin extends JavaPlugin implements Listener {
    @Override
    public void onEnable() {
        AbandonedCities.init();
        // Writes the file if there is none yet, so that it can be changed before there is a world
        Config.of(Rule.RUINED_CITIES);
        getServer().getPluginManager().registerEvents(this, this);
        getServer().getPluginManager().registerEvents(new CityItemsListener(), this);
        getLifecycleManager().registerEventHandler(LifecycleEvents.COMMANDS, event -> event.registrar().register(
                Commands.literal(AbandonedCities.MOD_ID)
                        .requires(source -> source.getSender().hasPermission("abandonedcities.locate"))
                        .executes(ctx -> {
                            var location = ctx.getSource().getLocation();
                            var target = ctx.getSource().getSender();
                            var cities = Cities.of(((CraftWorld) location.getWorld()).getHandle());
                            if (cities == null) {
                                target.sendMessage("There are no cities in this dimension");
                                return 0;
                            }
                            CityCommand.search(cities, location.getBlockX(), location.getBlockZ(), answer -> getServer().getScheduler().runTask(this, answer), target::sendMessage);
                            return 1;
                        }).build(), "Find nearby cities, towns and outposts"));
        getServer().getScheduler().runTaskTimer(this, () -> {
            for (var world : getServer().getWorlds()) {
                if (world.getGenerator() instanceof CityGenerator) {
                    var level = ((CraftWorld) world).getHandle();
                    AbandonedCities.tick(ServerWorld.of(level));
                    level.players().forEach(PaperMaps::tick);
                }
            }
        }, 1, 1);
    }

    /** The server saves its worlds only after this, when nothing of the plugin can be loaded any more. So what is ours has to be saved now. */
    @Override
    public void onDisable() {
        for (var world : getServer().getWorlds()) {
            if (world.getGenerator() instanceof CityGenerator) {
                ((CraftWorld) world).getHandle().getDataStorage().saveAndJoin();
            }
        }
    }

    @Override
    public ChunkGenerator getDefaultWorldGenerator(String worldName, String id) {
        return new CityGenerator();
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
            CityWorld cities = Cities.of(world.getHandle());
            getLogger().info(world.getName() + ": " + (cities == null ? "cities disabled" : cities.realm()));
        }
    }

    @EventHandler(ignoreCancelled = true)
    public void structure(AsyncStructureSpawnEvent event) {
        var world = (CraftWorld) event.getWorld();
        if (!(world.getGenerator() instanceof CityGenerator)) {
            return;
        }
        var cities = Cities.of(world.getHandle());
        if (cities != null) {
            var structure = CraftStructure.bukkitToMinecraftHolder(event.getStructure());
            var step = structure.value().step();
            if (cities.excludes(event.getChunkX(), event.getChunkZ(),
                    step == GenerationStep.Decoration.SURFACE_STRUCTURES, step == GenerationStep.Decoration.STRONGHOLDS,
                    structure.is(StructureTags.VILLAGE), structure.is(BuiltinStructures.END_CITY))) {
                event.setCancelled(true);
            }
        }
    }

    @EventHandler(ignoreCancelled = true)
    public void stare(EndermanAttackPlayerEvent event) {
        var mob = ((CraftEnderman) event.getEntity()).getHandle();
        if (mob.level().getBiome(mob.blockPosition()).is(Cities.key(CityBiome.MENDED))) {
            event.setCancelled(true);
        }
    }
}
