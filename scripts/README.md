# Scripts

## `fake_attributes.py`

Fills missing and null MultiRoofs attributes on buildings and standard `RoofSurface`
objects in CityJSON 2.0 and CityJSONSeq files. The generator reads the attribute
definitions from [`multiroofs.ext.json`](../multiroofs.ext.json) and registers the
extension. The format of the output matches the format of the input.

Existing `mr_` roof values are retained. The generator uses existing surface
measurements where available and synthesizes the remaining values. For roof height,
it subtracts ground elevation from the surface's 70th-percentile elevation when both
are available. A building part can inherit ground elevation from its parent.

Missing building load-bearing capacity is a synthetic integer from 2 to 17. The
same construction year and building type always produce the same value for testing.

```console
$ uv run python scripts/fake_attributes.py INPUT OUTPUT [--seed SEED]

$ uv run python scripts/fake_attributes.py ../examples/output_roofer_mr.city.jsonl ./output_roofer_mr_2.city.jsonl
```

- `INPUT` — a CityJSON or CityJSONSeq file, detected by its contents.
- `OUTPUT` — output path, using the input's format; must differ from the input path.
- `--seed` — optional seed for reproducible fake values.
