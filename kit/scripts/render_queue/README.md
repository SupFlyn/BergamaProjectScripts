# Render queue (render laptop KernelOS-PC)
One runner renders job after job without Claude. Installed in `Bergama\Blender_Octane\render_queue\`; jobs, pictures, logs in `Bergama\output\render_queue\` (`STATUS.html` = the row of boxes, `STATUS.txt` = the same as text).

## Rules (Aras, 1 Jan 2027, 23:05 to 23:07 UTC)
- The queue NEVER waits for feedback. Pictures 1, 2, 3, 4, 5 run one after another, day and night.
- Only the SAME picture needs his feedback before it renders again. It is improved by exactly that feedback and goes to the back.
- Renders of the changed buildings always stay last (Aras, 2 Jan 2027, 06:54 UTC); every other new job comes right before them, whenever it is added. The queue does this by itself: a picture name with `n6` or `begum` counts as one; `"last": true` or `false` in the job overrides the name. If such a building is not ready, the others go on.
- Prepare scenes while the queue renders; never stop it for that. No thread starts Octane beside it, and no thread writes CARD_TURN.txt.

## Add a job
`python bergama_render_queue_v1.py add job1.json job2.json` (order = order in the queue), `status`, `remove <picture>` (waiting jobs only).
```json
{"picture": "begum_deck", "title": "Community building, deck",
 "rendered_before": true,
 "feedback": {"id": "cmsg_...", "text": "Aras's exact words"},
 "after": ["water_shared"],
 "only_if": [{"file": "D:/Bergama/cached/water_pair/result/pro_water.json", "key": "use", "is": true, "newer_than": "water_shared"}],
 "needs": ["C:/.../scene.npz"],
 "ways": [
  [{"run": ["{blender}", "--background", "--python", "{scripts}/bergama_octane_outdoor_v1.py", "--", "begum_deck", "test", "720p", "full", "ooc", "1of2"], "octane": true, "minutes": 20, "proof": "{B}/Assets/output/bergama_octane/house/begum_deck_test*1of2.txt"},
   {"run": ["{python}", "{scripts}/bergama_join_halves_v1.py", "begum_deck", "test", "720p", "full", "ooc"], "minutes": 5}],
  [{"run": ["the plain version = fallback, only if the first way fails"]}]],
 "results": ["{B}/Assets/output/bergama_octane/house/begum_deck_joined*.png"]}
```
| field | meaning |
|---|---|
| `picture` | one fixed plain name per view for ever, no version in it; the queue counts versions |
| `rendered_before`, `feedback` | true needs the id + exact words of Aras; the same feedback is accepted once. His order to render again (new water in every render) counts as feedback |
| `kind: "calculation"` | no picture (water); may run again without feedback |
| `after`, `only_if`, `needs` | the job waits for another job / a json value (`newer_than` = a job, or a laptop time `2027-01-02 02:20`; `older_than` = a laptop time, for a safety net job that runs only if the file was not renewed) / a file; jobs behind it go on meanwhile |
| `octane: true` | the queue starts a fresh Octane server for the step and ends it; leave it out if the step starts its own |
| `minutes`, `proof`, `ends_when`, `env` | time limit; new file the step must leave; file that means finished (for a Blender that stays open); environment values |
| `try_later: [2, 4]` | in a step: these end codes mean "not now"; the job keeps its place and is tried again after 10 min, no try is counted |
| `card: false` | needs no graphics card |
| `results` | every pattern must fit both ways; new, not black, or the job counts as failed; pictures are copied to `pictures\<date>_<picture>_v<n>.png`, nothing is overwritten |
| `scripts` | folder to copy into the job (default `Blender_Octane\blender\scripts`); the job runs its own copy. Scene files are NOT copied: give a new version a new file name |

A step must end with code 0. A failed job goes to the back once, then to `failed\`. Limits: 7,600 MB card memory (`card_mb`), 10 GB free disk (`needs_gb`). `PAUSE.txt` in the queue folder: off after the running job.
