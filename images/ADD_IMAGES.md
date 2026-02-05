# Adding Flow Diagrams

## How to Add Images

1. **Create or export your flow diagrams** as PNG or SVG files
2. **Save them in this `images/` directory** with these names:
   - `flow-diagram.png` - Main flow diagram showing the complete workflow
   - `crew-structure.png` - Diagram showing the crew structure and parallel execution

3. **The README will automatically display them** using the image references already added

## Suggested Tools

- **Mermaid** - Create diagrams with code: https://mermaid.live/
- **Draw.io** - Free diagramming tool: https://app.diagrams.net/
- **Excalidraw** - Hand-drawn style diagrams: https://excalidraw.com/
- **CrewAI Flow Plot** - Generate from your flow: `crewai flow plot` (creates HTML)

## Example: Using Mermaid

Create a `flow-diagram.mmd` file:

```mermaid
graph TD
    A[Read PR File] --> B[Analyze Changes]
    B -->|SIMPLE| C[Simple Review]
    B -->|COMPLEX| D[Full Crew Review]
    B -->|ERROR| E[Error Handler]
    C --> F[Make Final Decision]
    D --> F
    F --> G[Print Result]
    E --> G
```

Then export as PNG and save as `flow-diagram.png`

## Current Status

The README is ready to display images. Just add your diagram files to this directory!
