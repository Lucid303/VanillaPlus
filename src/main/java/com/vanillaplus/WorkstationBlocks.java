package com.vanillaplus;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.CartographyTableMenu;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.CraftingMenu;
import net.minecraft.world.inventory.GrindstoneMenu;
import net.minecraft.world.inventory.LoomMenu;
import net.minecraft.world.inventory.SmithingMenu;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BlastFurnaceBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CartographyTableBlock;
import net.minecraft.world.level.block.CraftingTableBlock;
import net.minecraft.world.level.block.FurnaceBlock;
import net.minecraft.world.level.block.GrindstoneBlock;
import net.minecraft.world.level.block.LoomBlock;
import net.minecraft.world.level.block.ScaffoldingBlock;
import net.minecraft.world.level.block.SmithingTableBlock;
import net.minecraft.world.level.block.SmokerBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Block classes for the per-wood and per-stone workstations. The vanilla menus only stay open while the player is next to a
 * block of their own vanilla type, so each menu is wrapped to accept our block instead.
 */
public final class WorkstationBlocks {
    private WorkstationBlocks() {}

    public static class Crafting extends CraftingTableBlock {
        public Crafting(Properties p) { super(p); }
        @Override protected MenuProvider getMenuProvider(BlockState state, Level level, BlockPos pos) {
            return new SimpleMenuProvider((id, inv, pl) -> {
                ContainerLevelAccess access = ContainerLevelAccess.create(level, pos);
                return new CraftingMenu(id, inv, access) {
                    @Override public boolean stillValid(Player player) { return AbstractContainerMenu.stillValid(access, player, Crafting.this); }
                };
            }, Component.translatable("container.crafting"));
        }
    }

    public static class Smithing extends SmithingTableBlock {
        public Smithing(Properties p) { super(p); }
        @Override protected MenuProvider getMenuProvider(BlockState state, Level level, BlockPos pos) {
            return new SimpleMenuProvider((id, inv, pl) -> {
                ContainerLevelAccess access = ContainerLevelAccess.create(level, pos);
                return new SmithingMenu(id, inv, access) {
                    @Override public boolean stillValid(Player player) { return AbstractContainerMenu.stillValid(access, player, Smithing.this); }
                };
            }, Component.translatable("container.upgrade"));
        }
    }

    public static class Cartography extends CartographyTableBlock {
        public Cartography(Properties p) { super(p); }
        @Override protected MenuProvider getMenuProvider(BlockState state, Level level, BlockPos pos) {
            return new SimpleMenuProvider((id, inv, pl) -> {
                ContainerLevelAccess access = ContainerLevelAccess.create(level, pos);
                return new CartographyTableMenu(id, inv, access) {
                    @Override public boolean stillValid(Player player) { return AbstractContainerMenu.stillValid(access, player, Cartography.this); }
                };
            }, Component.translatable("container.cartography_table"));
        }
    }

    public static class Loom extends LoomBlock {
        public Loom(Properties p) { super(p); }
        @Override protected MenuProvider getMenuProvider(BlockState state, Level level, BlockPos pos) {
            return new SimpleMenuProvider((id, inv, pl) -> {
                ContainerLevelAccess access = ContainerLevelAccess.create(level, pos);
                return new LoomMenu(id, inv, access) {
                    @Override public boolean stillValid(Player player) { return AbstractContainerMenu.stillValid(access, player, Loom.this); }
                };
            }, Component.translatable("container.loom"));
        }
    }

    public static class Grind extends GrindstoneBlock {
        public Grind(Properties p) { super(p); }
        @Override protected MenuProvider getMenuProvider(BlockState state, Level level, BlockPos pos) {
            return new SimpleMenuProvider((id, inv, pl) -> {
                ContainerLevelAccess access = ContainerLevelAccess.create(level, pos);
                return new GrindstoneMenu(id, inv, access) {
                    @Override public boolean stillValid(Player player) { return AbstractContainerMenu.stillValid(access, player, Grind.this); }
                };
            }, Component.translatable("container.grindstone_title"));
        }
    }

    public static class Scaffold extends ScaffoldingBlock {
        public Scaffold(Properties p) { super(p); }
    }

    public static class WoodSmoker extends SmokerBlock {
        public WoodSmoker(Properties p) { super(p); }
    }

    public static class StoneFurnace extends FurnaceBlock {
        public StoneFurnace(Properties p) { super(p); }
    }

    public static class StoneBlast extends BlastFurnaceBlock {
        public StoneBlast(Properties p) { super(p); }
    }
}
