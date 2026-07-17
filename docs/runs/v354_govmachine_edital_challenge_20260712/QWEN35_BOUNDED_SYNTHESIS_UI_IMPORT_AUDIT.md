# Qwen 3.5 bounded-synthesis UI import audit

Recorded: 2026-07-14 (America/Sao_Paulo), after UI import and before clicking
**Start practice**.

The visible **Practice → Import a checked tool sequence** form was used for all
16 records. No API endpoint or database write was invoked directly.

## UI receipts

- held-out challenges: IDs 21–28, each reporting 7 context turns and 3 tools;
- approved practice examples: IDs 153–160, each reporting 8 turns and 3 tools.

All eight challenges were saved before any practice example. The UI described
each as evaluation-only. Every example was saved with the UI's **Save for
practice** action and records `approved_by=user`.

## Database verification

- total approved training examples: 24 (16 prior + 8 new);
- total locked GDP tasks: 28 (20 prior + 8 new);
- adapters/jobs before practice: 1/1;
- main DB SHA-256:
  `0d061d7e008d80104b1161f5eaddb1221bbb95f065fe92a21a3e8a99c358b634`;
- live WAL SHA-256:
  `7536ae7a31d53b80bd64cae57267a58931f540471a27051f59e6b6a07065d764`.

Canonical JSON comparison confirms that stored examples 153–160 exactly match
the frozen `training` array and stored challenges 21–28 exactly match the
frozen `challenges` array. All tasks are locked. The next permitted state change
is one visible **Start practice** click followed by the normal automatic gate.
