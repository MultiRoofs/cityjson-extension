# Scripts

## `fake_attributes.py`

Adds synthetic MultiRoofs building attributes to CityJSON 2.0 and CityJSONSeq files.
Missing and null attributes are filled with fake values sampled from the definitions in
[`multiroofs.ext.json`](../multiroofs.ext.json), and the file is registered as using the
extension. The format of the output matches the format of the input.

```console
$ uv run python scripts/fake_attributes.py INPUT OUTPUT [--seed SEED]

$ uv run python scripts/fake_attributes.py ../examples/output_roofer_mr.city.jsonl ./output_roofer_mr_2.city.jsonl
```

- `INPUT` — a CityJSON or CityJSONSeq file, detected by its contents.
- `OUTPUT` — output path, using the input's format; must differ from the input path.
- `--seed` — optional seed for reproducible fake values.
