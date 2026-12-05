"""Site SOP authoring: let a site load its own procedures and labels without touching the scored set.

    python3 -m assistant.authoring validate <procedure.yaml> [...] [--strict]
    python3 -m assistant.authoring enroll-labels <labels.csv | ocr_dir | labels.yaml> [-o labels.yaml] [--csv out.csv]
    python3 -m assistant.authoring draft <sop.txt> [-o draft.yaml] [--labels labels.yaml] [--doc --revision --date]
                                         [--llm --config authoring.yaml]

Modules: validate (checks with line numbers), labels (site label lists), sop (SOP text and value parsing),
draft (SOP text -> draft procedure YAML), llm (the optional Claude call behind a default-deny egress gate),
cue (value cue text with units and 'per <doc> rev <revision> <section>' in place of field keys).

Site files live under sites/<site>/ (sites/README.md). assistant.procedure.load_all() reads only
assistant/procedures/*.yaml, and nothing in a scored block reads sites/, so nothing here changes a score.
"""
