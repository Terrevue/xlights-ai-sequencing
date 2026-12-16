# Stage 2: prop model

Draft for review. Not implemented as specified.

Stage 2 computes, for one reference viewing position, everything the theory needs to know about each prop. It replaces Appendix A of the playbook, where a person describes the display by hand.

## Inputs

| Input | Source | Notes |
| --- | --- | --- |
| Layout | `xlights_rgbeffects.xml` | Models, their positions, pixel counts, string types, and model groups |
| Controller brightness limits | One number per controller, 0 to 1 | Set in the controller (for example WLED), not in the layout. Default 1 |
| One real distance | Entered by the user | Any two points in the layout and the real distance between them, such as house wall to street |
| Reference position | Entered by the user | Where most viewers are, as a point in layout coordinates |
| Fixture output | Entered once per fixture type that is not a standard pixel | Rated lumens, or watts where lumens are unknown. Needed for every flood and wash light |
| Lit surface | Entered once per wash fixture | The wall or area it lights, as a rectangle in layout coordinates |
| Eye height | From the defaults file, 4 ft (guess, a seated driver) | Used for elevation |
| Families | `code/review_families.py` | Optional. Without it, each model group is a family |

The exact attribute names in the layout file must be confirmed against a real layout before coding. The private `yardmap` module that `code/review_lights.py` imports already reads this file and returns per-pixel positions. Stage 2 must bring a layout reader into the repository, either that module with anything private removed or a replacement. Until it does, the public review scripts run for no one else.

## Output: `props.json`

One entry per prop, one per group, and one per family.

```json
{
  "theory_revision": 6,
  "reference": {"position_ft": [0.0, 4.0, 62.0], "scale_ft_per_unit": 0.083},
  "props": [
    {
      "name": "Megatree",
      "kind": "prop",
      "family": "megatree",
      "pixels": 1800,
      "full_color": true,
      "center_ft": [12.0, 9.0, 0.0],
      "extent_ft": 16.0,
      "distance_ft": 63.2,
      "angular_size_deg": 14.4,
      "elevation_deg": 4.5,
      "eccentricity_deg": 10.9,
      "main_axis_pixels": 100,
      "pixel_density_per_deg": 6.9,
      "illuminance_max": 0.45,
      "weight_max": 0.67,
      "display_share": 0.31,
      "weight_rank": 1.0,
      "capability": {"level": 0.9, "color": 1.0, "motion": 1.0, "lit_area": 0.999},
      "headroom": 0.30,
      "reads_as_surface": true,
      "can_show_motion": true,
      "beta_within": 0.33
    }
  ]
}
```

The numbers above are invented to show the shape of the file.

## Method

1. **Scale.** Convert layout units to feet using the one real distance.
2. **Pixel positions.** Get every pixel's position in feet.
3. **Geometry per prop.** Center is the mean pixel position. Extent s is the largest distance between two pixels as seen from the reference position, so a deep prop seen end-on counts as small. Distance d is from the reference position to the center. For a wash fixture, center and extent come from its lit surface, not from the fixture.
4. **Angles.** Angular size, elevation, and eccentricity from the vocabulary table. The display center, used for eccentricity, is the Ω-weighted mean direction of all props. It needs one extra pass because Ω depends on step 5.
5. **Light.** E max = nodes × node output × brightness limit ÷ d², at full white. Node output is 1 for a standard pixel and the ratio of rated outputs for anything else. The standard pixel's output is read from the defaults file. A wash light's output is also multiplied by the surface reflectance from the defaults file. Fixtures found in the shipped fixture table need no entry from the user. Ψ max = E max to the power of the across-prop β. Ω = Ψ max ÷ the sum over props. Rank from Ψ max.
6. **Density.** Main axis pixels is the pixel count along the direction of largest extent. ρ = main axis pixels ÷ θ.
7. **Capabilities.** The four values in axiom O1. The level capability needs the dimmest usable drive level, from the defaults file. A single flood has no motion and no lit-area capability. A row of floods treated as a family has both, in coarse steps.
8. **Flags.** Surface if ρ is at or above the threshold in O3. Motion if main axis pixels is at or above n min.
9. **Within-prop β.** 0.33 at 5 degrees or wider, 0.5 below.
10. **Groups and families.** Sum E max over members, then repeat steps 3 to 9 on the union of their pixels.

## Likely misunderstandings

- **Props inside groups must not be counted twice.** Ω sums to 1 over props only. A group's Ω is the sum of its members' and is reported for convenience.
- **Extent is as seen, not as built.** Twelve arches in a line running away from the viewer subtend a small angle.
- **Floods are not small.** A flood is one node. Counted as one pixel it would get almost no display share while lighting a whole wall. Its share comes from its rated output, and its size from the surface it lights.
- **Pixels facing away.** The model treats every pixel as facing the viewer. Props that are seen edge-on or from behind need a facing factor below 1. It starts at 1 for everything, and the file should make it easy to override per prop.
- **The reference position is in layout coordinates.** It is usually off the edge of the layout, toward the street.

## Acceptance tests

1. Ω sums to 1 over props, to within rounding.
2. Doubling the one real distance doubles every distance in feet and leaves every Ω and every angle unchanged. The model depends on proportions, not on absolute size.
3. Doubling a prop's pixel count at the same position raises its Ω and leaves its angular size unchanged.
4. A prop moved closer gains Ω and angular size.
5. A flood whose rated output is 30 times a standard pixel's has the same E max as 30 pixels at the same distance. With its lit surface entered, its angular size is that of the surface.
6. With every flood's output left at 1, the tool warns that each flood is being counted as a single pixel.
7. The owner lists the five props that fill most of the view from the street. The model's top five by Ω agree on at least four.
8. The same inputs give the same file, byte for byte.

## Open decisions

- **Eye height and reference position for cars against people on foot.** One position for now. A second output for the nearest and farthest viewing spots is the planned check.
- **A table of fixture outputs.** Stage 1 now assumes a shipped table of common pixels and floods, so most users enter nothing. Which fixtures go in it, and from which datasheets, is open. The standard pixel's own output is still not set.
- **Lit surface.** Whether a wash fixture's surface can be estimated from its position, aim, and beam angle, so it need not be drawn.
- **Ambient light.** Street lights raise the dimmest usable level. Not modeled.
- **Families.** Whether the family list should be an input, or derived from groups plus shape.
