"""cropdss: shared library for experiments and serving.

Design rule (ADR-004): every number in a paper comes from a ``metrics.json`` written by
``cropdss.runlog.write_run``; plotting/report code must not contain numeric data literals
(enforced by ``cropdss.lint_numbers``).
"""

__version__ = "0.1.0"
