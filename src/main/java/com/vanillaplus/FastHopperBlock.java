package com.vanillaplus;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.HopperBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.entity.HopperBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** A hopper that moves items faster: it runs the vanilla hopper tick several times per game tick. */
public class FastHopperBlock extends HopperBlock {
    private final int speed;

    public FastHopperBlock(Properties properties, int speed) {
        super(properties);
        this.speed = speed;
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (level.isClientSide()) return null;
        BlockEntityType<HopperBlockEntity> hopperType = (BlockEntityType<HopperBlockEntity>)
                BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.withDefaultNamespace("hopper"));
        return createTickerHelper(type, hopperType, (lvl, pos, st, hopper) -> {
            for (int i = 0; i < speed; i++) {
                HopperBlockEntity.pushItemsTick(lvl, pos, st, hopper);
            }
        });
    }
}
