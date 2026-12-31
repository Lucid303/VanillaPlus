package com.vanillaplus;

import net.neoforged.neoforge.common.ModConfigSpec;

/** Client settings (HUD). Editable in the mod's config screen. */
public class ClientConfig {
    public static final ModConfigSpec.Builder BUILDER = new ModConfigSpec.Builder();
    public static final ModConfigSpec.BooleanValue HUD_ENABLED = BUILDER
            .comment("Show the clock / compass HUD while a clock or compass is in your inventory").define("hudEnabled", true);
    public static final ModConfigSpec.ConfigValue<String> HUD_COLOR = BUILDER
            .comment("HUD text colour as a hex RGB value, e.g. FFFFFF").define("hudColor", "FFFFFF");
    public static final ModConfigSpec.IntValue HUD_OPACITY = BUILDER
            .comment("HUD opacity in percent (10-100)").defineInRange("hudOpacity", 100, 10, 100);
    public static final ModConfigSpec SPEC = BUILDER.build();
}
