# Frequently Asked Questions

## What is the ontology firewall?

A deterministic validation layer that checks AI agent actions against OWL ontologies and SHACL constraints before execution. It blocks "contextually insane" decisions (e.g., approving a benefit when the applicant is still in-progress).

## How does it differ from Microsoft IQ or ServiceNow AI Gateway?

Microsoft IQ provides semantic understanding of data; ServiceNow governs MCP connections. Neither validates the logical correctness of agent decisions at runtime. The ontology firewall fills that gap.

## Is validation really deterministic?

Yes. Same input always produces the same output. No LLM calls during validation.

## What's the latency impact?

Target is sub-100ms per validation. Simple shapes typically complete in < 50ms.

## Can I use my own ontologies?

Yes. Point the firewall to your OWL and SHACL files. See the examples in `ontologies/`.
