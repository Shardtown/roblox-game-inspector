# Smoke and interaction matrix
Select applicable rows; mark not applicable with reason, not as passing. For each choose build, account, device, locale, scenario and expected outcome.
| Area | Scenarios |
|---|---|
| Startup | fresh profile; existing and migrated profile; slow data fetch; language fallback; character respawn; join/leave |
| First loop | complete; fail; repeat; out-of-order actions; retry; skip; pause; reconnect |
| UI | narrow phone; tablet; desktop; gamepad; safe areas; scaled text; RTL; open/close during animation; gamepad focus |
| Inventory | capacity; reservation; claim twice; invalid ID; equipped/locked items; concurrent transfer |
| Economy | zero balance; exact balance; MAX; cap; negative/huge/NaN inputs; paid/free provenance; replay |
| Purchases | fake receipts; duplicate and delayed receipt; pending, canceled; retry; shutdown; region restrictions; ownership; retired SKU |
| Saves | fault injection; delayed, stale, rejected writes; multiple sessions; lock expiry; shutdown; budget exhaustion |
| Camera/audio/lighting | normal, reduced effects, low graphics, skip, death, disconnect, overlap; restoration after each |
| Multiplayer | two then configured max players; full server; one exits/rejoins; simultaneous shared actions; late join; two server clocks |
| Events | local vs global; schedule; duplicate start; crash; late join; missed reward; cancellation; restore; claimed once |
| Performance | low-spec actual device; high object counts; mass animations; long loop; memory trend; same-config baseline and after |
| Localization | first loop and error paths; long strings; truncation; number formatting; fallback; RTL where applicable |
| Release | public version vs draft; no test flags; authorized assets; client logs; independent playtest; recovery/rollback |
