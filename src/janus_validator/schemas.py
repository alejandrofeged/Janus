"""Normative JSON Schemas, transcribed verbatim from JANUS Appendix B.

These are kept faithful to the published paper so that running the validator
against the paper's own Appendix C artefacts surfaces any real conformance
gaps rather than silently relaxing the spec.
"""

CODED_SEGMENT_SCHEMA = {
    "$id": "coded_segment_schema",
    "type": "object",
    "required": ["segment_id", "doc_id", "start", "end", "quote", "codes", "coder", "confidence"],
    "properties": {
        "segment_id": {"type": "string"},
        "doc_id": {"type": "string"},
        "start": {"type": "integer", "minimum": 0},
        "end": {"type": "integer", "minimum": 0},
        "quote": {"type": "string"},
        "codes": {"type": "array", "items": {"type": "string"}},
        "coder": {"type": "string", "enum": ["human", "llm", "hybrid"]},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "rationale": {"type": "string"},
    },
}

THEME_SCHEMA = {
    "$id": "theme_schema",
    "type": "object",
    "required": ["theme_id", "label", "member_codes", "supporting_segments", "method", "parameters"],
    "properties": {
        "theme_id": {"type": "string"},
        "label": {"type": "string"},
        "member_codes": {"type": "array", "items": {"type": "string"}},
        "supporting_segments": {"type": "array", "items": {"type": "string"}},
        "method": {"type": "string", "enum": ["cluster_llm", "cluster_stat", "manual"]},
        "parameters": {"type": "object"},
    },
}

ARCHETYPE_SCHEMA = {
    "$id": "archetype_schema",
    "type": "object",
    "required": ["archetype_id", "label", "defining_features", "supporting_evidence", "limits"],
    "properties": {
        "archetype_id": {"type": "string"},
        "label": {"type": "string"},
        "defining_features": {"type": "array", "items": {"type": "string"}},
        "supporting_evidence": {"type": "array", "items": {"type": "string", "description": "segment_id"}},
        "metaphor_candidates": {"type": "array", "items": {"type": "string"}},
        "limits": {"type": "string"},
    },
}

REFERENCE_REPORT_SCHEMA = {
    "$id": "reference_report_schema",
    "type": "object",
    "required": ["report_id", "style", "items", "status"],
    "properties": {
        "report_id": {"type": "string"},
        "style": {"type": "string", "enum": ["APA", "Chicago", "Vancouver", "Harvard", "Other"]},
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["in_text_citation", "claimed_source", "found", "match_quality", "action"],
                "properties": {
                    "in_text_citation": {"type": "string"},
                    "claimed_source": {"type": "string"},
                    "found": {"type": "boolean"},
                    "match_quality": {"type": "number", "minimum": 0, "maximum": 1},
                    "action": {"type": "string", "enum": ["accept", "replace", "remove", "manual_review"]},
                    "notes": {"type": "string"},
                },
            },
        },
        "status": {"type": "string", "enum": ["pending", "complete", "blocked"]},
    },
}

PROMPT_LOG_SCHEMA = {
    "$id": "prompt_log_schema",
    "type": "object",
    "required": ["prompt_id", "timestamp", "llm_model", "system", "user", "constraints", "input_hash"],
    "properties": {
        "prompt_id": {"type": "string"},
        "timestamp": {"type": "string"},
        "llm_model": {"type": "string"},
        "system": {"type": "string"},
        "user": {"type": "string"},
        "constraints": {"type": "array", "items": {"type": "string"}},
        "temperature": {"type": "number"},
        "top_p": {"type": "number"},
        "max_tokens": {"type": "integer"},
        "frequency_penalty": {"type": "number"},
        "presence_penalty": {"type": "number"},
        "seed": {"type": "integer"},
        "context_strategy": {"type": "string", "enum": ["none", "sliding_window", "RAG"]},
        "input_hash": {"type": "string"},
        "output_hash": {"type": "string"},
        "token_counts": {
            "type": "object",
            "properties": {"prompt": {"type": "integer"}, "completion": {"type": "integer"}},
        },
        "linked_artefacts": {"type": "array", "items": {"type": "string"}},
    },
}

PII_REDACTION_REPORT_SCHEMA = {
    "$id": "pii_redaction_report_schema",
    "type": "object",
    "required": ["run_id", "docs_scanned", "pii_hits", "actions"],
    "properties": {
        "run_id": {"type": "string"},
        "docs_scanned": {"type": "integer"},
        "pii_hits": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "doc_id": {"type": "string"},
                    "type": {"type": "string"},
                    "count": {"type": "integer"},
                },
            },
        },
        "actions": {"type": "array", "items": {"type": "string"}},
    },
}

# Codebook schema is given in Appendix A (main JSON prompt), reproduced here.
CODEBOOK_SCHEMA = {
    "$id": "codebook_schema",
    "type": "object",
    "required": ["version", "codes"],
    "properties": {
        "version": {"type": "string"},
        "philosophy": {"type": "string", "enum": ["inductive", "deductive", "hybrid"]},
        "codes": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["code_id", "label", "definition"],
                "properties": {
                    "code_id": {"type": "string"},
                    "label": {"type": "string"},
                    "definition": {"type": "string"},
                    "inclusion_criteria": {"type": "string"},
                    "exclusion_criteria": {"type": "string"},
                    "examples": {"type": "array", "items": {"type": "string"}},
                    "parents": {"type": "array", "items": {"type": "string"}},
                    "notes": {"type": "string"},
                },
            },
        },
    },
}

REVIEW_REPORT_SCHEMA = {
    "$id": "review_report_schema",
    "type": "object",
    "required": ["review_id", "reviewer_role", "checklist", "issues", "severity", "actions", "status"],
    "properties": {
        "review_id": {"type": "string"},
        "reviewer_role": {"type": "string", "enum": ["human_red_team", "domain_expert", "ethics_reviewer"]},
        "checklist": {"type": "array", "items": {"type": "string"}},
        "issues": {"type": "array", "items": {"type": "string"}},
        "severity": {"type": "string", "enum": ["low", "medium", "high", "critical"]},
        "actions": {"type": "array", "items": {"type": "string"}},
        "status": {"type": "string", "enum": ["open", "resolved", "deferred"]},
    },
}

SCHEMA_REGISTRY = {
    "codebook": CODEBOOK_SCHEMA,
    "coded_segment": CODED_SEGMENT_SCHEMA,
    "theme": THEME_SCHEMA,
    "archetype": ARCHETYPE_SCHEMA,
    "reference_report": REFERENCE_REPORT_SCHEMA,
    "prompt_log": PROMPT_LOG_SCHEMA,
    "pii_redaction_report": PII_REDACTION_REPORT_SCHEMA,
    "review_report": REVIEW_REPORT_SCHEMA,
}
