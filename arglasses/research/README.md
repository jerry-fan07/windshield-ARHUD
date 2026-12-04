# Research notes

One Markdown file per topic: `research/<slug>.md`. Structured records that designs can cite go in `data/<slug>.yaml`
(see `../data/README.md`).

Each note has, in order:

1. **Header**: topic, date researched, researcher role, cycle number.
2. **Summary**: ≤ 150 words with the conclusions that change a design.
3. **Findings**: tables with the number, its unit, the source URL and the date seen. Tag a value `UNVERIFIED` if it is
   only from a secondary source (review blog, reseller listing). Tag it `CONFLICT` if two sources disagree, and give both.
4. **Implications**: separate bullets for LoFi (≤ $1k) and HiFi (≤ $10k).
5. **Open questions**: each one written so a later cycle can answer it (what to search or measure).
6. **Sources**: a numbered list of URLs.

Rules: do not invent numbers or products. Prefer the vendor's datasheet or spec page, then standards bodies and papers, then
press. Record "not published" when a vendor does not publish a figure. Today's date matters. Products launch and are
discontinued every month, so state availability as of the date seen.
