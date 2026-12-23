# flamegraph-studio

Small, dependency-free utilities for inspecting folded stack files used by
flame graph tooling. It parses collapsed stacks, merges duplicates, and reports
the hottest leaf frames, inclusive frames, and call-path prefixes without
inventing timing units. Recursive occurrences are counted once per sampled
stack for inclusive shares.

```text
main;parse;tokenize 17
main;parse;tokenize 3
main;render 10
```

```bash
PYTHONPATH=src python3 -m flamegraph_studio stacks.folded --top 10 --path-depth 2
PYTHONPATH=src python3 -m flamegraph_studio before.folded --compare after.folded
cat stacks.folded | PYTHONPATH=src python3 -m flamegraph_studio -
PYTHONPATH=src python3 -m unittest discover -s tests
```

Use `-` for either input path to read folded stacks from standard input. A
comparison needs at least one file path because the same input stream cannot
serve as two independent captures.

Weights retain the profiler's original unit (samples, events, or time). The
tool reports proportions only after aggregating the supplied data.
Directly constructed `FoldedStacks` values enforce the same non-empty paths
and positive integer weights as parsed input, so invalid weights cannot produce
misleading shares or divide-by-zero errors.
Folded-file weights must be plain ASCII decimal integers; signs, separators,
and alternate numeral forms are rejected so malformed exports are visible.
The validated mapping is copied and made read-only so later edits to the
caller's input cannot silently change a capture's totals or shares.
Call-path prefixes group samples by their first `--path-depth` frames. A stack
shorter than that depth remains a complete path rather than being discarded.
Single-capture output also summarizes minimum, weighted median, weighted mean,
and maximum stack depth. Each stack shape is weighted by its supplied sample
weight, so frequently observed paths influence the center more than rare paths.
For an even total weight, the median averages the two middle stack depths.

Depth depends on profiler unwinding, inlining, truncation, and runtime frames;
it describes the capture rather than intrinsic code complexity.
The `stack_depth_histogram` lists observed depths in ascending order, with the
combined weight and share of each depth. It can reveal separate shallow and
deep stack populations that one center statistic conceals. It uses the
capture's sample weights, not a count of distinct stack shapes.

Comparison mode ranks stack-weight changes by absolute magnitude. Because
profiler totals can differ between captures, it also ranks changes in each
stack's share of its capture. Share deltas reveal composition changes, but do
not prove that absolute execution time improved or regressed. Comparison mode
reports the stack-depth summaries for both captures and the candidate minus
baseline weighted-mean depth. A deeper captured stack can reflect a different
workload or unwinding behavior rather than more application work. Comparison
output also lists changes in sample share at each observed stack depth; this
shows shifts between shallow and deep populations that a mean can conceal.
It remains sensitive to profiler unwinding and workload differences. Comparison
mode also aggregates inclusive frame shares across stack shapes, counting recursive
frames once per sampled stack. This can reveal a shifting subsystem even when
its work is split across several exact stacks. Leaf-frame share changes isolate
where samples terminated without also counting callers; they do not measure a
frame's inclusive cost. Call-path-prefix share changes are reported at
`--path-depth` as well, preserving shorter complete stacks. These normalized
views show where samples moved in the call tree, not whether absolute runtime
changed.
