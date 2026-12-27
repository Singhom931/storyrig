# Action performance format

StoryRig actions are authored performances, not one-word motion labels. The
performance model adds named acting beats, rig-channel curves, contact windows
and one-shot events around the existing animation primitives.

## Data model

- `tracks` reuse StoryRig's validated `AnimationTrack` channel vocabulary.
- `phases` identify anticipation, execution, contact, follow-through,
  recovery and hold beats. Phases are ordered and may leave intentional gaps.
- `contacts` describe time-bounded relationships between named rig sockets,
  such as a planted foot, hand grip or prop contact.
- `markers` expose deterministic events for sound, effects, prop state or
  downstream choreography.
- `loop` controls time wrapping. Sampling does not mutate the performance.

The format deliberately references sockets by name rather than embedding
renderer-specific coordinates. A later choreography layer can resolve those
sockets against the actor rig and scene targets.

## Sampling and performance cost

Sampling is pure and deterministic. Each track uses binary search to locate
its keyframe interval, then evaluates a smoothstep interpolation. Work per
sample is proportional to the number of tracks times logarithmic keyframe
lookup, plus the small phase/contact/marker collections. No model inference,
asset generation, image decoding or renderer startup occurs in the sampling
path.

The current implementation intentionally leaves the existing `MotionClip`
format and linear sampler unchanged. Existing projects remain compatible;
performances are an additive authoring layer.

## Example

```json
{
  "id": "wave",
  "name": "Friendly wave",
  "duration_seconds": 1.8,
  "tracks": [
    {
      "channel": "joint.right_arm",
      "keyframes": [
        {"time_seconds": 0, "value": 0},
        {"time_seconds": 0.25, "value": 25},
        {"time_seconds": 0.65, "value": 90},
        {"time_seconds": 1.35, "value": 70},
        {"time_seconds": 1.8, "value": 0}
      ]
    }
  ],
  "phases": [
    {"id": "anticipation", "kind": "anticipation", "start_seconds": 0, "end_seconds": 0.25, "label": "Prepare the arm"},
    {"id": "execution", "kind": "execution", "start_seconds": 0.25, "end_seconds": 1.35, "label": "Wave"},
    {"id": "recovery", "kind": "recovery", "start_seconds": 1.35, "end_seconds": 1.8, "label": "Return to rest"}
  ]
}
```

## Next integration steps

1. Build a curated library of walk, run, stop, turn, wave, point, sit,
   stand, reach, pickup and reaction performances.
2. Resolve contact windows into rig IK/socket constraints and report contact
   drift during visual QA.
3. Blend performances with existing timeline transitions and preserve authored
   overrides when AI regeneration updates surrounding beats.
4. Add paired performance groups for handshakes, handoffs, hugs and blocking.

This first layer is data and sampling only; it does not claim to solve IK
contacts or generate finished animation automatically.
