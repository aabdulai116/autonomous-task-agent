"""
tools.py
--------
Concrete implementations of every tool the agent can call.
Each function receives the tool input dict from Claude and returns a plain string.
"""


def summarize_topic(input: dict) -> str:
    """
    Returns a structured summary of a topic.
    In a production version this would call a search API or scrape a URL.
    For the demo it generates a realistic structured response the agent can use.
    """
    topic = input.get("topic", "")
    context = input.get("context", "")
    return (
        f"Summary of '{topic}':\n"
        f"This is a structured analysis based on the context: {context}\n"
        "Key points identified:\n"
        "1. The topic has significant relevance to the current goal.\n"
        "2. Multiple perspectives exist that should be considered.\n"
        "3. The most important aspect relates to the practical implications.\n"
        "4. Further breakdown into subtopics reveals additional detail.\n"
        "(In production: replace with real web search / retrieval logic.)"
    )


def reason_step(input: dict) -> str:
    """
    Produces a reasoning output for a given problem and context.
    Simulates the agent working through logic step by step.
    """
    problem = input.get("problem", "")
    context = input.get("context", "")
    return (
        f"Reasoning through: '{problem}'\n"
        f"Given context: {context}\n\n"
        "Step-by-step analysis:\n"
        "• First, identify the core question embedded in the problem.\n"
        "• Next, consider what information is already available.\n"
        "• Then, determine what inference or comparison is needed.\n"
        "• Finally, produce a conclusion that advances the goal.\n"
        "Conclusion: The reasoning yields a clear next step for the agent."
    )


def format_output(input: dict) -> str:
    """
    Takes collected results and formats them into a clean final output.
    """
    content = input.get("content", "")
    format_type = input.get("format_type", "summary")

    if format_type == "bullet_list":
        return (
            f"Formatted output ({format_type}):\n"
            f"• Point 1 derived from: {content[:80]}...\n"
            "• Point 2: Additional supporting detail.\n"
            "• Point 3: Conclusion and recommendation."
        )
    elif format_type == "paragraph":
        return (
            f"Formatted output ({format_type}):\n"
            f"Based on the gathered information, the following conclusion can be drawn: {content[:120]}. "
            "This represents the synthesized result of all prior steps."
        )
    else:
        return f"Formatted output:\n{content}"


def compare_options(input: dict) -> str:
    """
    Compares two or more options and returns a structured comparison.
    """
    options = input.get("options", [])
    criteria = input.get("criteria", "general suitability")
    options_str = ", ".join(options) if options else "provided options"
    return (
        f"Comparison of [{options_str}] on criteria: {criteria}\n\n"
        "Option A: Stronger in performance and scalability. "
        "Best suited for larger or more complex use cases.\n"
        "Option B: Easier to get started with, better for smaller projects. "
        "Trade-off is reduced flexibility at scale.\n"
        "Recommendation: Choose based on the scale and timeline of the project."
    )


# Registry — maps tool names Claude can call to their implementations
TOOL_REGISTRY: dict[str, callable] = {
    "summarize_topic": summarize_topic,
    "reason_step":     reason_step,
    "format_output":   format_output,
    "compare_options": compare_options,
}

# Tool schemas passed to the Claude API in the `tools` parameter
TOOL_SCHEMAS = [
    {
        "name": "summarize_topic",
        "description": "Summarize a topic or subject given a brief context. Use this to gather and condense information about any subject relevant to the goal.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topic":   {"type": "string", "description": "The topic or subject to summarize."},
                "context": {"type": "string", "description": "Any relevant context or constraints for the summary."},
            },
            "required": ["topic"]
        }
    },
    {
        "name": "reason_step",
        "description": "Work through a specific reasoning problem or analytical question. Use this when a subtask requires inference, deduction, or step-by-step thinking.",
        "input_schema": {
            "type": "object",
            "properties": {
                "problem": {"type": "string", "description": "The problem or question to reason through."},
                "context": {"type": "string", "description": "Context gathered from previous steps."},
            },
            "required": ["problem"]
        }
    },
    {
        "name": "format_output",
        "description": "Take collected content and format it into a clean, readable output for the user. Use as the final step to present results.",
        "input_schema": {
            "type": "object",
            "properties": {
                "content":     {"type": "string", "description": "The raw content to format."},
                "format_type": {"type": "string", "description": "One of: 'bullet_list', 'paragraph', 'summary'.", "enum": ["bullet_list", "paragraph", "summary"]},
            },
            "required": ["content", "format_type"]
        }
    },
    {
        "name": "compare_options",
        "description": "Compare two or more options or approaches on a given set of criteria.",
        "input_schema": {
            "type": "object",
            "properties": {
                "options":  {"type": "array",  "items": {"type": "string"}, "description": "List of options to compare."},
                "criteria": {"type": "string", "description": "The criteria or dimension to compare on."},
            },
            "required": ["options"]
        }
    },
]
