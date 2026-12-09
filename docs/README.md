# Docs

This folder contains visual assets for `README.md` and the **`architecture`** directory, which includes the class diagram and dependency overview.

## architecture

1. **`dependencies.svg`** This dependency graph was generated with [pydeps](https://github.com/thebjorn/pydeps):

```bash
# Example of used command
pydeps src --only src -o dependencies.svg
```
> [!NOTE]
> Currently there is a circular import issue with `draw_pad` and `draw_tools` that has a temporary solvation. It will be fixed in future releases!

2. class_diagram.png This class diagram was made by using [drawio](https://github.com/jgraph/drawio).