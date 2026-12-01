"""WorkerGuild engine: the walking skeleton of a task-priced AI worker marketplace.

Mainline (v0): submit -> escrow -> route -> run -> deterministic verify -> settle/refund -> stats.
See protocol/ and docs/PROJECT_FRAMEWORK.md for the full design.
"""

__version__ = "0.3.0"
