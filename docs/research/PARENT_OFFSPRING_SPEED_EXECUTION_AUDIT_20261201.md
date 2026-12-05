# PR148 execution-only child standardization repair (2026-12-01)

Run 46641216215 (job 142620550172) passed the original synthetic continuity test, source acquisition, and reached the child standardization loop after source replay, identity joins and pooled reference preparation. It stopped because pandas DataFrameGroupBy.rank is a method, not the column named rank (AttributeError: function has no attribute transform). No new continuity effect estimate or aggregate artifact was emitted.

Replace g.rank with explicit g["rank"] column selection in standard_child. Add a 20-child synthetic fixture for the actual standardization path. Keep source hashes, age/year windows, all selection/matching gates, class adjustment, support, trait definitions and permutations unchanged. This is an execution repair, not a biological result or effect-dependent change. No main merge.
