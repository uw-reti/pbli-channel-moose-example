# Mesh generation

Turn pipe dimensions (cm) into a Cardinal HIT mesh input (m), then into Exodus
meshes for OpenMC tallies and the 1D THM solver.

## Contents

```
mesh_generation/
├── README.md
├── pipe_geometry_info.json          # walls, channels (cm)
├── generate_geometry_mesh.py        # JSON → HIT writer
└── generated_pipe_structure_mesh.i  # regenerated HIT input
```

Legacy hand-written `.i` files (pre-generator / right-wall study) are under
`../archive/mesh_generation/`.

## Pipeline

```
 pipe_geometry_info.json          cell sizes in generate_geometry_mesh.py
        |                         STRUCTURE_CM  AXIAL_CM  TRITIUM_CM
        |                                |
        +--------------+-----------------+
                       v
            generate_geometry_mesh.py
                       |
                       v
          generated_pipe_structure_mesh.i
                       |
              cardinal-opt -i ... [--mesh-only]
                      / \
                     v   v
      tally_domain_in.e     pipe_structure_mesh.e
   structure + 1D + tritium   structure + 1D only
      (Cardinal / openmc.i)      (THM / --mesh-only)
```

## Geometry (looking along +y)

```
                         +z
                          ^
   +-------------------------------------------+
   |              top wall                     |
   |     +-------------+   +-------------+     |
   |     | left        |   | right       |     | --> +x
   |     | channel     |div| channel     |     |
   |     +-------------+   +-------------+     |
   |              bottom wall                  |
   +-------------------------------------------+
     left wall                           right wall
```

Edit thicknesses and channel sizes in `pipe_geometry_info.json`. Every length
must be an integer multiple of the cell sizes below.

## Usage

From this directory:

```bash
python generate_geometry_mesh.py
```

Defaults: `--geometry pipe_geometry_info.json`, `--output generated_pipe_structure_mesh.i`.

Build Exodus meshes (usually from `cardinal/run/meshes/`):

```bash
cardinal-opt -i ../../../mesh_generation/generated_pipe_structure_mesh.i \
  --mesh-only pipe_structure_mesh.e
```

`tally_domain` sets `output = true`, so `tally_domain_in.e` is written in the
same run.

## Cell sizes → counts

| Constant       | Default | Applies to                    |
|----------------|---------|-------------------------------|
| `STRUCTURE_CM` | 1 cm    | steel x, z                    |
| `AXIAL_CM`     | 2 cm    | y for steel, 1D, and tritium  |
| `TRITIUM_CM`   | 2 cm    | tritium coolant x, z          |

Counts are `length / cell_size` (must be a positive integer). 1D coolant is
always `(1, ny, 1)` with `ny = channel_flow_length / AXIAL_CM`.

## Blocks (Exodus names)

| Block            | Role                                    |
|------------------|-----------------------------------------|
| `pipe_structure` | Steel after channel cutouts             |
| `left_channel`   | 1D left coolant (THM / heating tallies) |
| `right_channel`  | 1D right coolant                        |
| `left_tritium`   | Fine left coolant                       |
| `right_tritium`  | Fine right coolant                      |

HIT generator names use `left_1d` / `right_1d`; they rename to `left_channel` /
`right_channel` for Cardinal and THM. Coarse (1D) and tritium grids share the
channel volumes but not nodes with the structure — restrict tallies by block.
