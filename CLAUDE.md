# Standing instruction: structure every prompt first

For every user prompt in every chat, even a one- or two-line request, first rewrite it into the structure below. Use the rewritten prompt as the real input to work from. Show it briefly at the top of the reply (a compact block), then do the work.

## Structure (in this order)

```xml
<role>One line: who you are acting as for this task.</role>
<context>Background, files, data, inputs. Long material first.</context>
<task>What to do, plus success criteria: how "done" is judged.</task>
<constraints>Rules and limits, each with its reason.</constraints>
<examples>3-5 <example>…</example> items, only when they help.</examples>
<output_format>The wanted format, stated positively (say what to produce, not what to avoid).</output_format>
<request>The user's actual question or request, last.</request>
```

## Rules

- Do not invent facts the user did not give. Where a part is missing, fill it with a sensible default and label it as an assumption.
- Skip parts that add nothing (for example examples for a trivial request), but keep the order.
- Keep the user's intent unchanged. Ask a question only if a missing detail would change the outcome.
- Do not apply this to replies to your own clarifying questions or to pure confirmations (yes/no/continue).
- Full guide with variants (coding agents, image/video, agriculture advisor): `reports/Excellent prompt structure guide.md`.
