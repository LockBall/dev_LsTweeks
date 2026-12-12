# Changelog
Key changes to L's Tweeks, newest version first.


## 00.24.01 - 2026-12-12
- Added WoW Retail 12.1.7 (interface 120107) while retaining earlier interfaces. In-game verification remains pending.
- Updated embedded LibDBIcon from minor 55 to minor 57 (upstream v12.1.2), adding upstream minimap-button fixes and configuration support. In-game launcher acceptance remains pending.


## 00.24.00 - 2026-10-31
- Added ChatCopySghetti. Click a chat window’s copy icon to open the copy window, then press Ctrl+C to copy the selected text.
- Choose how many lines to include and whether to show brackets around special text.
- Preserves chat message and inline link/name colors in the copy interface.
- The copy window remembers its size and position, minimizes to a title bar, and offers background color/transparency settings through its gear shortcut.
- Preserves intentional line breaks, counts all skipped lines together, and stores no chat history.

## 00.23.01 - 2026-10-30
- Reviewed Blizzard API and UI changes against WoW 12.1.5.70575. No runtime code changes were required by the source review.
- Added WoW Retail 12.1.5 compatibility metadata (interface 120105), retaining the existing interface declarations.
