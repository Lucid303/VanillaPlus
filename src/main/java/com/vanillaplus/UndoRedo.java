package com.vanillaplus;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.exceptions.CommandSyntaxException;

import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.level.block.BreakBlockEvent;

/** /undo [count] and /redo [count]: reverts or re-applies blocks a player placed or broke by hand (no block entities). */
public class UndoRedo {
    private record Change(ResourceKey<Level> dimension, BlockPos pos, BlockState before, BlockState after) {}

    private static final int LIMIT = 500;
    private final Map<UUID, Deque<Change>> undoStacks = new HashMap<>();
    private final Map<UUID, Deque<Change>> redoStacks = new HashMap<>();

    private void record(Player player, Change change) {
        if (change.before().hasBlockEntity() || change.after().hasBlockEntity()) return;
        Deque<Change> undo = undoStacks.computeIfAbsent(player.getUUID(), k -> new ArrayDeque<>());
        undo.push(change);
        while (undo.size() > LIMIT) undo.removeLast();
        redoStacks.computeIfAbsent(player.getUUID(), k -> new ArrayDeque<>()).clear();
    }

    @SubscribeEvent
    public void onBreak(BreakBlockEvent event) {
        Player player = event.getPlayer();
        if (player.level().isClientSide()) return;
        record(player, new Change(player.level().dimension(), event.getPos().immutable(), event.getState(),
                Vanilla.block("air").defaultBlockState()));
    }

    @SubscribeEvent
    public void onPlace(BlockEvent.EntityPlaceEvent event) {
        if (!(event.getEntity() instanceof Player player) || player.level().isClientSide()) return;
        record(player, new Change(player.level().dimension(), event.getPos().immutable(),
                event.getBlockSnapshot().getState(), event.getPlacedBlock()));
    }

    @SubscribeEvent
    public void onCommands(RegisterCommandsEvent event) {
        for (boolean redo : new boolean[] {false, true}) {
            event.getDispatcher().register(Commands.literal(redo ? "redo" : "undo")
                    .executes(context -> apply(context.getSource(), 1, redo))
                    .then(Commands.argument("count", IntegerArgumentType.integer(1, 100))
                            .executes(context -> apply(context.getSource(), IntegerArgumentType.getInteger(context, "count"), redo))));
        }
    }

    private int apply(CommandSourceStack source, int count, boolean redo) throws CommandSyntaxException {
        ServerPlayer player = source.getPlayerOrException();
        Deque<Change> from = (redo ? redoStacks : undoStacks).computeIfAbsent(player.getUUID(), k -> new ArrayDeque<>());
        Deque<Change> to = (redo ? undoStacks : redoStacks).computeIfAbsent(player.getUUID(), k -> new ArrayDeque<>());
        int done = 0;
        while (done < count && !from.isEmpty()) {
            Change change = from.pop();
            ServerLevel level = source.getServer().getLevel(change.dimension());
            if (level == null) continue;
            level.setBlock(change.pos(), redo ? change.after() : change.before(), Block.UPDATE_ALL);
            to.push(change);
            done++;
        }
        int finished = done;
        source.sendSuccess(() -> Component.literal((redo ? "Redid " : "Undid ") + finished + " change(s)"), false);
        return done;
    }
}
