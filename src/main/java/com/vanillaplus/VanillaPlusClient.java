package com.vanillaplus;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderGuiEvent;

/** Client-only extras: a small HUD that shows the time / facing direction while you carry a clock / compass. */
@EventBusSubscriber(modid = VanillaPlus.MODID, value = Dist.CLIENT)
public class VanillaPlusClient {
    private static final String[] DIRECTIONS = {"S", "SW", "W", "NW", "N", "NE", "E", "SE"};

    private static boolean has(LocalPlayer player, net.minecraft.world.item.Item item) {
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            ItemStack stack = player.getInventory().getItem(i);
            if (stack.is(item)) return true;
        }
        return false;
    }

    @SubscribeEvent
    public static void onRenderGui(RenderGuiEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || mc.level == null || !ClientConfig.HUD_ENABLED.get()) return;
        boolean clock = has(player, Items.CLOCK), compass = has(player, Items.COMPASS);
        if (!clock && !compass) return;

        StringBuilder text = new StringBuilder();
        if (clock) {
            long ticks = mc.level.getOverworldClockTime();
            int hours = (int) ((ticks / 1000L + 6L) % 24L);
            int minutes = (int) ((ticks % 1000L) * 60L / 1000L);
            text.append(String.format("%02d:%02d", hours, minutes));
        }
        if (compass) {
            if (text.length() > 0) text.append("  ");
            int index = Mth.floor((player.getYRot() % 360.0F + 360.0F) % 360.0F / 45.0F + 0.5F) & 7;
            text.append(DIRECTIONS[index]);
        }
        int rgb;
        try { rgb = Integer.parseInt(ClientConfig.HUD_COLOR.get().replace("#", ""), 16) & 0xFFFFFF; } catch (NumberFormatException e) { rgb = 0xFFFFFF; }
        int alpha = Math.max(1, ClientConfig.HUD_OPACITY.get() * 255 / 100);
        Font font = mc.font;
        GuiGraphicsExtractor graphics = event.getGuiGraphics();
        int width = font.width(text.toString());
        graphics.fill(3, 3, 7 + width, 14, (alpha / 2) << 24);
        graphics.text(font, text.toString(), 5, 5, (alpha << 24) | rgb);
    }

    /** While looking through a spyglass, show the name and health of the mob in the crosshair. */
    @SubscribeEvent
    public static void onRenderSpyglass(RenderGuiEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || mc.level == null || !player.isScoping()) return;
        Vec3 eye = player.getEyePosition();
        Vec3 look = player.getLookAngle();
        Vec3 end = eye.add(look.scale(128.0D));
        AABB box = player.getBoundingBox().expandTowards(look.scale(128.0D)).inflate(1.0D);
        EntityHitResult hit = ProjectileUtil.getEntityHitResult(player, eye, end, box,
                entity -> !entity.isSpectator() && entity.isPickable() && entity instanceof LivingEntity, 128.0D * 128.0D);
        if (hit == null || !(hit.getEntity() instanceof LivingEntity target)) return;
        String line = target.getName().getString() + "  " + Math.round(target.getHealth()) + " / " + Math.round(target.getMaxHealth());
        Font font = mc.font;
        GuiGraphicsExtractor graphics = event.getGuiGraphics();
        int x = (mc.getWindow().getGuiScaledWidth() - font.width(line)) / 2;
        int y = mc.getWindow().getGuiScaledHeight() / 2 + 14;
        graphics.fill(x - 3, y - 2, x + font.width(line) + 3, y + 10, 0x80000000);
        graphics.text(font, line, x, y, 0xFFFFFFFF);
    }
}
