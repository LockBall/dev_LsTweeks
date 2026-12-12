# Retail update tooling cleanup
Keep API references, caches and update tools outside the installable `LsTweeks/` folder. The current cache lives under ignored `internal_dev/tests_tools/.wow-api-source/`.

- [x] **1.** Consolidate the reusable updater in `dev_foundation`. Keep project paths and checkpoint settings in development configuration. [Ownership and regression checks](../update_reviews/update_workflow.md#4-maintain-the-tools).
- [ ] **2.** Define upstream annotation repositories and branches once for both discovery and synchronization.
- [ ] **3.** Separate promotion checks, file changes, rollback and cleanup. Bind acceptance to the reviewed Blizzard commit, annotation inputs and generator wrapper. Test rejection when only the annotations change.
- [ ] **4.** Replace parsing console wording and line positions with structured results. Start with the foundation checker's existing `-AsJson` option.
- [ ] **5.** Share receipt, path and interface validation rules. Recheck the actual files and commits at promotion.
- [ ] **6.** Keep the [update workflow](../update_reviews/update_workflow.md) as the procedure. Replace repeated instructions elsewhere with short links.
- [ ] **7.** Decide how many generated reports to retain. Preserve permanent patch reviews and unresolved evidence.
