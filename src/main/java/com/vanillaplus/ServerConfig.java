package com.vanillaplus;

import net.neoforged.neoforge.common.ModConfigSpec;

/** World settings, editable in the mod's config screen or config/the world's serverconfig folder. */
public class ServerConfig {
    public static final ModConfigSpec.Builder BUILDER = new ModConfigSpec.Builder();
    public static final ModConfigSpec.BooleanValue DISABLE_MOB_GRIEFING = BUILDER
            .comment("Stop every mob (creepers, endermen, ghasts, the Ender Dragon and so on) from destroying or changing blocks, without cheats")
            .define("disableMobGriefing", false);
    public static final ModConfigSpec SPEC = BUILDER.build();
}
