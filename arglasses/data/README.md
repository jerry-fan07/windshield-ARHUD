# Structured records

`data/<slug>.yaml` is a YAML list of records. Designs cite records by `id`, and the scorer and calc read them.

```yaml
- id: vendor-model              # lowercase, hyphenated, unique across data/
  category: display_glasses     # display_glasses | headset | microdisplay | optical_engine | waveguide | combiner |
                                # camera | depth | eye_tracking | compute | accelerator | battery | audio | sensor |
                                # connected_tool | software | dataset | model | standard | statistic | other
  name: Human-readable name
  vendor: Vendor
  price_usd: 499                # null if not sold to individuals; give the cheapest buyable configuration
  price_src: https://...        # where the price was seen
  seen: 2026-12-04              # date the record was checked
  availability: shipping        # shipping | preorder | dev-kit | enterprise-only | discontinued | announced | unknown
  specs:                        # numbers carry units in the key name; each spec has a value and a source
    fov_diag_deg: {v: 50, src: "https://...", tag: null}        # tag: null | UNVERIFIED | CONFLICT | ASSUMED
    res_h_px: {v: 1920, src: "https://..."}
  notes: free text, including camera/API access limits and the catch
```

Common spec keys (use these spellings so the calc can read them): `fov_diag_deg`, `fov_h_deg`, `fov_v_deg`, `res_h_px`,
`res_v_px`, `ppd`, `luminance_eye_nits`, `luminance_panel_nits`, `transmittance`, `virtual_image_m`, `eyebox_h_mm`,
`eyebox_v_mm`, `mass_g`, `power_w`, `battery_wh`, `runtime_h`, `camera_mp`, `camera_hfov_deg`, `camera_af` (bool),
`camera_min_focus_mm`, `camera_fps`, `shutter` (global|rolling), `tops_int8`, `ram_gb`, `ip_rating`, `z87` (bool),
`latency_ms`, `mic_count`, `operating_temp_c`.
