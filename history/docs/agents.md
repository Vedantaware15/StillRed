# Archived interfaces

This page accompanies a historical experiment. For the supported CLI,
Python and MCP interfaces, see the [current guide](../../docs/agents.md).
Use the [offline replay](../README.md) to inspect the original measurements.

## Choose what to share

The old JSON comparison assumed a trusted operator had selected a CI task
and approved access to every report. The archived task filter tried to infer
relevance from the question. It could miss a restriction or add names that
had no place in an answer. Its code is preserved to reproduce those results.

## Keep ordinary tasks unchanged

Do not register the old filter with a host. Disconnect legacy pipes before
upgrading. Keep reports out of general chat sessions and configure
permissions for the agent itself independently.
