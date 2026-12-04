# Designs

One folder per track. Each has:

- `design.md`: the design narrative. What it is, why, the block diagram, the build steps, the catches, and what to measure first.
- `params.yaml`: every number the calc and simulator read. A value is `{v: ..., src: ...}`. A bare value counts as
  ASSUMED. Prefer citing the data record field: `src: data/cots-display-glasses.yaml#even-g2.fov_diag_deg`. The linter
  (`python3 -m calc.sources`) checks that the record exists and its value matches within 2%, so the chain from design
  to source is machine-checked. Other forms: a URL, `MEASURED: <log path in the repo>`, `derived: <how>` (half
  credit), `research/<note>.md` (half credit), `UNVERIFIED: ...` (half), `ASSUMED: <what would replace it>` (none).
  A source that fails the linter grades 0.
- `bom.csv`: `item,ref_id,qty,unit_usd,source,seen,owned,head_worn,notes`. `source` may be a URL or
  `data/<file>.yaml#<id>.price_usd` (checked within 5%). Use market prices even for owned items
  (`owned=true`). The scorer sums every line.

## params.yaml schema

```yaml
name: "LoFi-A clip-on"          # short design name
revision: 3                     # bump on every change
display:   {model, optics, binocular, res_h_px, res_v_px, fov_h_deg, fov_v_deg | fov_diag_deg,
            luminance_eye_nits, transmittance, dimming_min_transmittance (optional), virtual_image_m}
camera:    {model, res_h_px, hfov_deg, af, min_focus_mm, exposure_ms, fps, shutter}
tracking:  {mode: head_locked | world_3dof | world_6dof, pose_err_deg, calib_err_deg, motion_to_photon_ms,
            prediction_residual}
latency:   {fast: {<component>: ms, ...}, vlm: {<component>: ms, ...}}   # summed
mass:      {head: {<part>: g, ...}}                                     # summed head-borne mass
power:     {battery_wh, conversion_eff, hot_swap, items: {<consumer>: W, ...}}
audio:     {mic, asr_noise_dba}
connected_tools: [{name, kinds: [torque_ftlb | torque_inlb | pipette_volume | mass_g | ph | tension_lb | temp_c ...],
                  ref_id}]
safety:    {z87, cleanable, ip_code, retained}
ai:
  offline_capable: bool
  channels:   # which perception channels exist, and their quality (see assistant/sim/perception.py)
    text: {frames}            barcode: {}            tool: {p}
    voice: {compliance}       step: {recall, fp_per_min, path: fast|vlm}
    well: {sigma_mm, frames}  zone: {recall, fp_per_min}
    count: {min_px, fp}       detail: {min_px, fp}
  policy: {k_confirm, trust_sequence, ask_min_severity, cue_min_severity, well_alerts}
```
