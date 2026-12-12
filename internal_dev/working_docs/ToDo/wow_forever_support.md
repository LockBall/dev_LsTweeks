# Future WoW Forever support
Deferred until development for WoW Forever begins. Current support remains Retail only.

## 1. Ranked group buffs
- **a** Review rank-aware display when adding Forever support. Reopen earlier only if Retail changes the relevant API, LsTweeks adds group-buff filtering, or a wrong-rank issue is reported.
- **b** In 12.1.7 Blizzard enabled the Cooldown Viewer for both standard and Camelot and changed the group-buff tooltip to use `GroupBuffItem.displaySpellID`. Verify the current API when work begins.
- **c** For group-buff items, keep `spellID` as the saved key, use the supplied name and icon, and use `displaySpellID` for spell details. The current `CooldownViewerCooldown` record lacks this field. Preserve linked-rank matching and verify cooldown timing separately.
- **d** Test learning a higher rank, casting a lower rank where possible, and reloading. Check that saved preferences persist and distinguish the configured tooltip rank from the active buff rank.
