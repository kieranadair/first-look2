# Few-based data sensemaking

The app supports an initial investigation of an unfamiliar, prepared dataset using Few’s framework. Its interactions serve distinct purposes while preserving useful context.

## Language

**Dataset properties**:
Established characteristics of observations, entities, values, categories, time, space and relationships that determine which analytical operations and investigations are meaningful.

**Meaning of absence**:
Whether a missing record represents zero activity or leaves the value unknown. For example, a day without sales transactions can mean zero sales, while a day without a water sample leaves water quality unknown.

**Investigation binding**:
A prepared investigation assigned to particular fields, calculations, populations and observation grains. The same chart design can have several meaningful bindings within one dataset.

**Build flag**:
The outcome of a metadata-based criterion for an **Investigation binding**. All required criteria passing means that binding is included in the investigation.

**Filtering**:
Removing data from view when removal helps visual clarity and inspection of what remains. It is not a general-purpose substitute for comparisons supplied elsewhere in the framework.

**Drill-down**:
Exposing a selected category’s finer detail while retaining the original category bars as context. In contribution views, original and added bars remain percentages of the same **Whole total**.

**Whole total**:
The reference total used to express contributions in a prepared part-to-whole investigation. Categorical **Drill-down** preserves this reference rather than rebasing children to their parent.

**Brushing**:
Highlighting selected observations or profiles while retaining the surrounding observations or profiles as comparison context.
