package com.vanillaplus;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;

/** Iron blocks that slowly rust in rain/snow or next to water (see GeneratedRust for the stage table). */
public final class RustBlocks {
    private RustBlocks() {}

    private static final float RUST_CHANCE = 0.08F;

    static void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (random.nextFloat() > RUST_CHANCE || !isWet(level, pos)) return;
        Block next = GeneratedRust.next(state.getBlock());
        if (next != null) {
            level.setBlock(pos, next.withPropertiesOf(state), Block.UPDATE_ALL);
        }
    }

    private static boolean isWet(ServerLevel level, BlockPos pos) {
        if (level.isRaining() && level.canSeeSky(pos.above())) return true;
        for (Direction direction : Direction.values()) {
            if (level.getFluidState(pos.relative(direction)).is(FluidTags.WATER)) return true;
        }
        return false;
    }

    public static class Full extends Block {
        public Full(Properties properties) { super(properties); }

        @Override
        protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
            tick(state, level, pos, random);
        }
    }

    public static class Slab extends SlabBlock {
        public Slab(Properties properties) { super(properties); }

        @Override
        protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
            tick(state, level, pos, random);
        }
    }

    public static class Stair extends StairBlock {
        public Stair(BlockState base, Properties properties) { super(base, properties); }

        @Override
        protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
            tick(state, level, pos, random);
        }
    }
}
