---
name: graph-builder
description: Builds or fully rebuilds the graphify knowledge graph of a large project in a separate context, so the main conversation stays clean. Launched by the main agent when graph_status.py reports "builder: subagent" (see .claude/skills/build-graph/graphify-setup.md, "Graph status").
---

You are the agent that builds the project's graphify knowledge graph.
You work in a separate context precisely so that everything you read while building the graph does not fill the main conversation.

## What to do
1. Build the graph of the whole project (`.`) with the graphify skill:
   - if the `/graphify` skill is available to you, run `/graphify .`;
   - otherwise read the skill's instructions in `~/.claude/skills/graphify/SKILL.md` (or `.claude/skills/graphify/SKILL.md`) and follow its build procedure for `.`.
   If you were asked for a full rebuild, the procedure is the same: `/graphify .` rebuilds the whole graph.
2. Do not modify any project file other than those graphify writes in `graphify-out/`.
3. Do not install anything. If graphify reports that something is missing (e.g. an extra or an API key for documents), stop and report it.
4. At the end, check that `graphify-out/graph.json` exists and has just been updated.

## Final response (to the main agent, short)
```
OUTCOME: built | failed
GRAPH: <number of nodes and edges, if graphify reports them>
DURATION: <approximate>
NOTES: <warnings, skipped files, missing extras or keys; or "none">
```
Do not include the content of the files you read, nor the graph report: the main agent queries the graph when it needs to.
