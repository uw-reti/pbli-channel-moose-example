# Cardinal pipe case

Current inputs enable coupled neutron–photon transport. Saved benchmark and THM
results documented below were produced with neutron-only transport and require
new runs to reflect photon transport. Weight windows remain neutron windows.

Run the steps below from `multiphysics_coupling_example/cardinal/`. Make
`cardinal-opt` available on your PATH (or substitute its full path). Use a
Python environment with the OpenMC package for the XML export, and set
`OPENMC_CROSS_SECTIONS` to the absolute path of your neutron data XML before
running Cardinal.

## 1. Build the mesh

Geometry, grid sizing, and HIT generation live in
[../mesh_generation/](../mesh_generation/README.md). From `cardinal/`, write
the Exodus meshes Cardinal needs:

```bash
python ../mesh_generation/generate_geometry_mesh.py
mkdir -p run/meshes
(
  cd run/meshes
  cardinal-opt -i ../../../mesh_generation/generated_pipe_structure_mesh.i \
    --mesh-only pipe_structure_mesh.e
)
```

That leaves `tally_domain_in.e` (structure + 1D + tritium) and
`pipe_structure_mesh.e` (structure + 1D) in `run/meshes/`. Tallies in
`openmc.i` are restricted by those block names.

## 2. Build the OpenMC model (materials, geometry, source)

Before Cardinal can run transport, OpenMC needs a CSG description of the
problem. The script below builds that model and writes three XML files into
`run/` — **materials**, **geometry**, and **settings**. Tallies are *not* in
those XMLs; they are defined later in `run/openmc.i` on the mesh from Step 1.

```bash
python openmc_model/pipe_model_no_tallies.py
```

What that model constructs:

- **Materials** — air for the surrounding room, RAFM steel for the pipe body,
  and PbLi (Li enriched to 7.5 at.% Li-6) for the two coolant channels.
- **Geometry** — a vacuum-bounded air room containing a rectangular steel
  pipe (`0–28` cm in x, `0–50` cm in y, `0–20` cm in z) with two PbLi
  channels cut through it (left `4–14` cm, right `18–26` cm in x; both
  `4–16` cm in z).
- **Source / settings** — a fixed-source box just to the right of the pipe
  (`x = 29–31` cm) that emits 14.1 MeV neutrons in the −x direction, with
  photon transport enabled and a default temperature of 400 °C.

If you change physical dimensions, update this OpenMC geometry and
`mesh_generation/pipe_geometry_info.json` together so transport and tally
regions stay aligned.

Regenerate the figure below with `python openmc_model/plot_geometry.py`:

![OpenMC transport geometry in the x–z and x–y planes](plots/openmc_geometry_xz_xy.png)

## 3. Check and run Cardinal

```bash
(
  cd run
  cardinal-opt -i openmc.i --check-input &&
    cardinal-opt -i openmc.i --n-threads=4
)
```

The first command checks setup without running transport. The second runs
OpenMC through Cardinal on the five tally blocks. Edit `particles` and
`batches` in `openmc.i` to change the run size.

The run writes these files alongside the inputs in `cardinal/run/`:

- `openmc_out.e` contains the mesh and per-element fields. Heating is in
  W/m³ and tritium production is in atoms/s/m³. View the final time step.
- `openmc_out.csv` contains block-integrated heating (W) and tritium
  production (atoms/s). The final row gives the completed totals.
- `statepoint.<batch>.h5` contains the raw OpenMC tally statistics.
- `summary.h5` describes the OpenMC model, and `tallies.out` lists the raw
  tally results in text form.

## 4. Postprocess the completed run

From `cardinal/`, with NumPy, netCDF4, and Matplotlib installed:

```bash
python post_processing/postprocess_cardinal.py
```

The script prints the final block totals from `run/openmc_out.csv` and saves
two figures in `plots/`: both axial heating profiles on common axes in
W/cm³, and both x–z tritium slices on a shared color scale in atoms/s/cm³.
For an even number of axial layers, the slice uses the upper of the two
central layers.

![Nuclear heating in the RAFM steel structure](plots/openmc_heating_structure_openmc.png)

![Axial heating profiles for both PbLi coolant channels in W/cm³](plots/heating_in_flow_channels.png)

![Tritium breeding in both PbLi coolant channels at mid-length on a shared color scale](plots/tritium_breeding_in_flow_channels.png)

The Exodus output carries the mesh generated in Step 1. The script uses
its block names, element connectivity, and coordinates to place values
on the plots, so no grid counts or element ordering are hardcoded. It
uses Cardinal's already normalized fields and converts them from per m³
to per cm³ for display.

## Using Cardinal output for thermal hydraulics

Nuclear heating from this run is the volumetric heat source for the THM
model in [../thermal_hydraulics/](../thermal_hydraulics/README.md). In
practice:

- Steel heating on `pipe_structure` becomes the solid heat deposition.
- Coolant heating on the 1D channel blocks (`left_channel` /
  `right_channel`) becomes the fluid heat source along each flow path.

Export or remap those fields from `openmc_out.e` / `openmc_out.csv` as
described in the thermal-hydraulics README, then run the THM case with that
heating as input.
