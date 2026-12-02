
# Attributes computed from the 3D geometries

## Per Building

|                                | **who?** |  **units**       | **name**          | **extra info**                    |
|:------------------------------ |:---------|:-----------------|:------------------|:----------------------------------|
| **Building height**            | tudelft  | m                | building-height   | (roof-elevation - ground-elevation) |
| **Ground elevation**           | tudelft  | m                | ground-elevation  | surely useful to know the height of the building (coordinates are wrt CRS, not the ground) |
| **Roof elevation**             | tudelft  | m                | roof-elevation    | 70th-percentile roof elevation |
| **Roof total area**            | tudelft  | m^2              | roof-total-area   | total of all RoofSurfaces |
| **Roof compactness**           | tudelft  | (no units)       | roof-compactness  | (rooftop-total-area / rooftop-perimeter) |
| **Building mass**              | tudelft  | m^3              | building-volume   | volume |
| **Roof sun hours**             | tudelft  | hours            | roof-sun-hours    | Full day, 21st March |
| **Roof solar irradiance**      | tudelft  | kWh/m2           | roof-irradiance   | Calculated for entire year |
| **Roof view quality**          | tudelft  | degree           | roof-view-quality | Measures number of unobstructed views from center of roof (SVF thus) |

## Per RoofSurface

These properties are stored directly on the semantic surface in `geometry[].semantics.surfaces[]`.

| Attribute | **who?** | **units** | **name** | **extra info** |
|:----------|:---------|:----------|:---------|:---------------|
| **Roof surface area** | tudelft | m² | mr_roof-surface-area | Area of a single roof surface |
| **Roof height** | tudelft | m | mr_roof-height | 70th-percentile roof surface elevation minus ground elevation |
| **Roof compactness** | tudelft | m | mr_roof-compactness | Roof surface area divided by its perimeter |
| **Roof gradient** | tudelft | degree | mr_roof-gradient | Slope of the roof surface |
| **Roof sun hours** | tudelft | hours | mr_roof-sun-hours | Full day on 21 March |
| **Roof solar irradiance** | tudelft | kWh/m² | mr_roof-irradiance | Calculated for the entire year |
| **Roof azimuth** | tudelft | degree | roof-azimuth | Clockwise from North |
