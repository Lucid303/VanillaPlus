package com.vanillaplus;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.Block;

/**
 * Looks up vanilla blocks by id instead of through the Blocks.XXX constants, so a renamed constant in a new
 * Minecraft version can't break the build.
 */
public final class Vanilla {
    private Vanilla() {}

    public static Block block(String path) {
        return BuiltInRegistries.BLOCK.getValue(Identifier.withDefaultNamespace(path));
    }
}
