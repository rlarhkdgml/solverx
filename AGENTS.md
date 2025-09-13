Using MCP with Codex

This repo is configured to expose two Model Context Protocol (MCP) servers to Codex:

coder_agent_sprint2 — a coding assistant with code search, LSP helpers, and Git utilities. It anchors its workspace to CODER_AGENT_ROOT. 

coder_agent_mcp_sprint2

file_kg — a file-backed knowledge graph & memory store with categorization, retrieval, rules, TTL/forgetting, privacy modes, and snapshots. The storage root defaults per-OS and can be overridden via KGFS_ROOT. 

mcp_file_kg

Both servers run over STDIO and are compatible with Codex’ /mcp integration. 

mcp_file_kg

Prerequisites

The servers are already wired in ~/.codex/config.toml.

Ensure the workspace roots are correct for your machine:

CODER_AGENT_ROOT → where you want the code agent to read/write. 

coder_agent_mcp_sprint2

KGFS_ROOT → base directory for the file-KG memory segments. 

mcp_file_kg

What each server provides
coder_agent_sprint2 (Coding)

Edit & IO: read_file, write_file (atomic writes; extension allow-list). 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2

Search: search_code (ripgrep), structural_search (tree-sitter). 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2

Git: git_status, git_diff, git_commit, git_branch, git_restore. 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2

LSP helpers: lsp_symbols, lsp_definition, lsp_references (auto-start pyright/typescript LS). 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2

MCP server name: coder-agent-sprint2 (FastMCP). 

coder_agent_mcp_sprint2

file_kg (Memory / Knowledge Graph)

Core tools: commit, match, match_asof, neighbors, validate, materialize, export_turtle. 

mcp_file_kg
 

mcp_file_kg

Categories & ER: list_categories, suggest_category, classify_or_create, suggest_same_as. 

mcp_file_kg
 

mcp_file_kg

Context & paths: context_for, context_paths. 

mcp_file_kg
 

mcp_file_kg

Rules & confidence: add_rule, list_rules, set_rule_weight, materialize_rules, set_decay, set_source_weight, compute_salience. 

mcp_file_kg
 

mcp_file_kg
 

mcp_file_kg
 

mcp_file_kg

Write/forget lifecycle: remember, set_ttl, gc_expired, forget, pin, audit_recent. 

mcp_file_kg
 

mcp_file_kg

Snapshots & export: snapshot, restore, export_capsule, evaluate, explain. 

mcp_file_kg
 

mcp_file_kg

Quickstart run modes (for reference): --mcp (STDIO), optional --http. 

mcp_file_kg

How to talk to Codex

Codex understands natural language plus lightweight tool hints. Use imperatives and reference the server/tool explicitly when you need precision.

Common coding tasks (coder_agent_sprint2)

List & read
“Use coder_agent_sprint2.list_dir to show /mnt/d/MCP/agents/solverx. Then coder_agent_sprint2.read_file on README.md.”

Search code
“Search with coder_agent_sprint2.search_code for 'def solve' under . with globs '*.py'.” 

coder_agent_mcp_sprint2

Structural search (AST)
“Run coder_agent_sprint2.structural_search in lang=python for a function definition query over **/*.py.” 

coder_agent_mcp_sprint2

Edit files atomically
“Write a new module to {ROOT}/solverx/core/exact_cover.py via coder_agent_sprint2.write_file (make_dirs=true).” 

coder_agent_mcp_sprint2

Git hygiene
“Stage & commit with coder_agent_sprint2.git_commit message='feat: add DLX solver'; then show status/diff.” 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2

Jump around with LSP
“Open symbols for solverx/core/exact_cover.py (lang=python) using coder_agent_sprint2.lsp_symbols.” 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2

Tip: The agent uses CODER_AGENT_ROOT as its working directory; prefer paths relative to that root. 

coder_agent_mcp_sprint2

Memory & project knowledge (file_kg)

Store a durable memory
“file_kg.remember subject='agent:solverx' text='Initial design: Algorithm X + DLX …' importance=0.8 pin_item=true scope='project'” 

mcp_file_kg

Govern retention
“file_kg.set_ttl predicate='remember' days=120 # auto-expire after ~4 months. 

mcp_file_kg

Retrieve relevant context
“file_kg.context_for question='How does DLX map Sudoku constraints?'” 

mcp_file_kg

Categorize or create concepts
“file_kg.classify_or_create subject='agent:solverx' text='Universal puzzle solver…' threshold=0.55 create=true” 

mcp_file_kg

Snapshot & export
“file_kg.snapshot name='solverx-initial' → later file_kg.restore path or file_kg.export_capsule seeds='[\"agent:solverx\"]' depth=2.” 

mcp_file_kg

Privacy modes
“file_kg.set_privacy mode='mask' to mask PII; set back to off for normal ops. 

mcp_file_kg

Recommended workflow

Create or open a project under the coder agent’s root.

Scaffold code with write_file, iterate with search_code / structural_search. 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2

Commit atomic milestones using the Git tools. 

coder_agent_mcp_sprint2

Pin key decisions to memory via file_kg.remember, then TTL them and snapshot versions. 

mcp_file_kg
 

mcp_file_kg

Retrieve context (context_for, context_paths) when writing docs, tests, or diffs. 

mcp_file_kg
 

mcp_file_kg

Safety & approvals

Keep sensitive paths within CODER_AGENT_ROOT; the agent guards writes by extension and does atomic replace. 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2

Use set_privacy/pin/forget to manage memory visibility and retention. 

mcp_file_kg
 

mcp_file_kg

Troubleshooting

MCP not listed in /mcp: confirm the server names match and that Codex is launched in the environment where CODER_AGENT_ROOT/KGFS_ROOT are set.

LSP unavailable: ensure language servers (e.g., pyright-langserver, typescript-language-server) are installed; the agent will fall back gracefully. 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2

Memory root: verify KGFS_ROOT or let the default OS-aware path apply. 

mcp_file_kg

Example one-shot prompt (copy/paste into Codex)

“Create a Python package solverx under the project root with a DLX core and CLI, write files atomically, commit as chore: scaffold, then store a pinned memory of the initial design under subject agent:solverx with TTL 120 days, and take a snapshot named solverx-initial.”

This will exercise write_file → git_commit → remember → set_ttl → snapshot. 

coder_agent_mcp_sprint2
 

coder_agent_mcp_sprint2
 

mcp_file_kg
 

mcp_file_kg
