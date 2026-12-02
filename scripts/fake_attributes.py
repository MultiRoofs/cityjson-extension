"""Fill MultiRoofs building and roof-surface attributes in CityJSON 2.0 and CityJSONSeq."""

import argparse
import json
import math
import random
import tempfile
from pathlib import Path


EXTENSION_PATH = Path(__file__).resolve().parents[1] / "multiroofs.ext.json"
EXTENSION_URL = (
    "https://raw.githubusercontent.com/MultiRoofs/cityjson-extension/refs/heads/main/"
    "multiroofs.ext.json"
)
LOAD_BEARING_CAPACITY = "+building-load-bearing-capacity"
GROUND_ELEVATION = "+ground-elevation"
GROUND_ELEVATION_ALIASES = ("ground-elevation", "rf_h_ground")

# Sampling defaults for numeric bounds the extension schema leaves unspecified.
NUMERIC_RANGES = {
    "building-height": (3, 50),
    "building-max-height": (10, 60),
    "building-volume": (100, 20_000),
    "building-year-construction": (1850, 2025),
    "building-foundation": (2, 17),
    "roof-total-area": (30, 2_000),
    "roof-surface-area": (1, 500),
    "roof-height": (3, 50),
    "roof-compactness": (1, 10),
    "roof-elevation": (3, 80),
    "roof-gradient": (0, 90),
    "roof-irradiance": (650, 1_300),
    "roof-sun-hours": (0, 12),
    "roof-view-quality": (0, 180),
    "ground-elevation": (-5, 40),
}


def fake_value(name, schema, rng):
    if "enum" in schema:
        choices = [value for value in schema["enum"] if value is not None]
        return rng.choice(choices) if choices else None

    kind = schema["type"]
    if isinstance(kind, list):
        kind = next((option for option in kind if option != "null"), "null")

    if kind == "object":
        return {
            key: fake_value(key, definition, rng)
            for key, definition in schema["properties"].items()
        }
    if kind in ("number", "integer"):
        metric = name.removeprefix("+").removeprefix("mr_")
        default_low, default_high = NUMERIC_RANGES.get(metric, (0, 100))
        width = default_high - default_low
        low = schema.get("minimum", default_low)
        high = schema.get("maximum", default_high)
        if low > high and "minimum" not in schema:
            low = high - width
        if low > high and "maximum" not in schema:
            high = low + width
        if kind == "integer":
            low, high = math.ceil(low), math.floor(high)
        if low > high:
            raise ValueError(f"No valid {kind} values within the schema bounds for {name}")
        if kind == "integer":
            return rng.randint(low, high)
        value = round(rng.uniform(low, high), 3)
        return min(high, max(low, value))
    if kind == "boolean":
        return rng.choice((True, False))
    if kind == "string":
        if name == "+building-energy-label":
            return rng.choice("ABCDEFG")
        return f"Synthetic {name.lstrip('+')}"
    if kind == "null":
        return None
    raise ValueError(f"Unsupported schema type {kind!r} for {name}")


def fill_attributes(attributes, definitions, rng, *, skip=()):
    for name, definition in definitions.items():
        if definition == {} or name in skip:
            continue
        value = attributes.get(name)
        if value is None:
            if "type" not in definition and "enum" not in definition:
                continue  # schema type undecided; leave the attribute absent
            attributes[name] = fake_value(name, definition, rng)
        elif isinstance(value, dict) and "properties" in definition:
            fill_attributes(value, definition["properties"], rng)


def enrich_objects(record, schemas, roof_definitions, rng):
    city_objects = record["CityObjects"]
    if roof_definitions:
        # Use the input ground elevation before building attributes are synthesized.
        for city_object in city_objects.values():
            enrich_roof_surfaces(city_object, city_objects, roof_definitions, rng)

    for city_object in city_objects.values():
        definitions = schemas.get(city_object["type"])
        if not definitions:
            continue
        if city_object.get("attributes") is None:
            city_object["attributes"] = {}
        attributes = city_object["attributes"]
        if GROUND_ELEVATION in definitions and attributes.get(GROUND_ELEVATION) is None:
            ground = numeric_attribute(attributes, *GROUND_ELEVATION_ALIASES)
            if ground is not None:
                attributes[GROUND_ELEVATION] = ground
        fill_attributes(attributes, definitions, rng, skip=(LOAD_BEARING_CAPACITY,))
        capacity = definitions.get(LOAD_BEARING_CAPACITY)
        if capacity and attributes.get(LOAD_BEARING_CAPACITY) is None:
            year = attributes["+building-year-construction"]
            building_type = attributes["+building-type"]
            capacity_rng = random.Random(f"{year}|{building_type}")
            attributes[LOAD_BEARING_CAPACITY] = capacity_rng.randint(
                math.ceil(capacity["minimum"]), math.floor(capacity["maximum"])
            )


def numeric_attribute(attributes, *names):
    for name in names:
        value = attributes.get(name)
        if type(value) in (int, float) and math.isfinite(value):
            return value
    return None


def ground_elevation(city_object, city_objects):
    """Find the ground elevation on a building object or one of its parents."""
    pending = [city_object]
    visited = set()
    while pending:
        current = pending.pop()
        attributes = current.get("attributes") or {}
        elevation = numeric_attribute(attributes, GROUND_ELEVATION, *GROUND_ELEVATION_ALIASES)
        if elevation is not None:
            return elevation
        for parent_id in current.get("parents", []):
            if parent_id in city_objects and parent_id not in visited:
                visited.add(parent_id)
                pending.append(city_objects[parent_id])
    return None


def enrich_roof_surfaces(city_object, city_objects, definitions, rng):
    ground = ground_elevation(city_object, city_objects)
    for geometry in city_object.get("geometry", []):
        for surface in geometry.get("semantics", {}).get("surfaces", []):
            if surface["type"] != "RoofSurface":
                continue
            for name, definition in definitions.items():
                if surface.get(name) is not None:
                    continue
                legacy_name = name.removeprefix("mr_")
                value = numeric_attribute(surface, legacy_name, f"+{legacy_name}")
                if name == "mr_roof-gradient" and value is None:
                    value = numeric_attribute(surface, "rf_slope")
                if name == "mr_roof-height" and ground is not None:
                    elevation = numeric_attribute(
                        surface,
                        "mr_roof-elevation",
                        "+roof-elevation",
                        "rf_h_roof_70p",
                        "roof-elevation",
                    )
                    if elevation is not None:
                        value = elevation - ground
                surface[name] = fake_value(name, definition, rng) if value is None else value


def read_records(source):
    lines = enumerate(source, start=1)
    first_line = next((line for _, line in lines if line.strip()), None)
    if first_line is None:
        return

    # CityJSONSeq starts with a complete JSON object on one line.
    try:
        header = json.loads(first_line)
    except json.JSONDecodeError:
        source.seek(0)
        yield json.load(source)
        return

    yield header
    for line_number, line in lines:
        if not line.strip():
            continue
        try:
            yield json.loads(line)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid JSON on input line {line_number}: {error.msg}") from error


def write_enriched(source, destination, extension, rng):
    records = read_records(source)
    header = next(records, None)
    if not isinstance(header, dict) or header.get("type") != "CityJSON":
        raise ValueError("Expected a CityJSON document or a sequence with a CityJSON header")
    version = extension["versionCityJSON"]
    if header.get("version") != version:
        raise ValueError(f"Expected CityJSON {version}, got {header.get('version')!r}")

    header.setdefault("extensions", {})[extension["name"]] = {
        "url": extension.get("url", EXTENSION_URL),
        "version": extension["version"],
    }
    schemas = extension["extraAttributes"]
    roof_definitions = extension.get("$defs", {}).get("RoofSurface", {}).get("properties", {})
    enrich_objects(header, schemas, roof_definitions, rng)
    json.dump(header, destination, separators=(",", ":"))
    destination.write("\n")

    for feature in records:
        if not isinstance(feature, dict) or feature.get("type") != "CityJSONFeature":
            raise ValueError("Expected CityJSONFeature records after the sequence header")
        enrich_objects(feature, schemas, roof_definitions, rng)
        json.dump(feature, destination, separators=(",", ":"))
        destination.write("\n")


def main():
    parser = argparse.ArgumentParser(
        description=(
            f"{__doc__} Attribute definitions are read from {EXTENSION_PATH.name} "
            "at the repository root. Missing and null attributes with nonempty "
            "definitions are filled."
        )
    )
    parser.add_argument("input", type=Path, help="CityJSON or CityJSONSeq file, detected by contents")
    parser.add_argument("output", type=Path, help="Output path, using the input's format")
    parser.add_argument("--seed", type=int, help="Seed for reproducible fake values")
    args = parser.parse_args()

    temporary_path = None
    try:
        if args.input.resolve() == args.output.resolve():
            raise ValueError("Use an output path different from the input path")
        with EXTENSION_PATH.open(encoding="utf-8") as schema_file:
            extension = json.load(schema_file)
        rng = random.Random(args.seed)
        with args.input.open(encoding="utf-8-sig") as source, tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=args.output.parent, delete=False
        ) as destination:
            temporary_path = Path(destination.name)
            write_enriched(source, destination, extension, rng)
        temporary_path.replace(args.output)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.exit(1, f"{parser.prog}: {type(error).__name__}: {error}\n")
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
