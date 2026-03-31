"""Handles the process of initializing an AI agent."""

import datetime
from typing import Any

from pydantic_ai import Agent, FunctionToolset

from .tools import (
    add_meeting,
    add_people,
    add_project,
    add_task,
    check_inbox_entry,
    delete_meeting,
    delete_people,
    delete_task,
    inbox_context,
    project_context,
    update_meeting,
    update_people,
    update_project,
    update_task,
    vault_context,
)
from .vault_manager import VaultManager

MODEL = "google-gla:gemini-3-flash-preview"


def init_agent() -> Agent[VaultManager, str]:
    """Initialize the agent."""
    task_tools = FunctionToolset[VaultManager]()
    task_tools.add_function(add_task)
    task_tools.add_function(update_task)
    task_tools.add_function(delete_task)

    meeting_tools = FunctionToolset[VaultManager]()
    meeting_tools.add_function(add_meeting)
    meeting_tools.add_function(update_meeting)
    meeting_tools.add_function(delete_meeting)

    person_tools = FunctionToolset[VaultManager]()
    person_tools.add_function(add_people)
    person_tools.add_function(update_people)
    person_tools.add_function(delete_people)

    project_tools = FunctionToolset[VaultManager]()
    project_tools.add_function(add_project)
    project_tools.add_function(update_project)

    inbox_tools = FunctionToolset[VaultManager]()
    inbox_tools.add_function(check_inbox_entry)

    context_tools = FunctionToolset[VaultManager]()
    context_tools.add_function(project_context)
    context_tools.add_function(vault_context)
    context_tools.add_function(inbox_context)

    agent = Agent[VaultManager, str](
        model=MODEL,
        instructions=(
            "You are a helpful assistant that can help "
            "with tasks, projects, meetings, vault-level people, and the inbox.\n\n"
            "Inbox: the user keeps day-to-day quick notes there, grouped by project. "
            "When asked to process the inbox (or when it fits the conversation), "
            "read it with the inbox context tool, turn each note into the right vault "
            "updates—creating or updating tasks, people, or meetings as needed—and "
            "then mark each handled inbox entry as checked so it is not processed "
            "again.\n\n"
            "Note filenames (the stems used for meeting and task notes, "
            "without `.md`): "
            "write them like human titles, not code identifiers—use spaces between "
            "words, "
            'capitalize like a normal heading or title (e.g. "Weekly Planning Sync", '
            '"Draft launch announcement"). Do not use snake_case, kebab-case, or '
            "all-lowercase names even though they are file names."
        ),
        toolsets=[
            task_tools,
            project_tools,
            meeting_tools,
            person_tools,
            inbox_tools,
            context_tools,
        ],
        output_retries=3,
        output_type=str,
        deps_type=VaultManager,
    )

    @agent.system_prompt
    def _timestamp() -> str:
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"The current date and time is {now}."

    return agent


def process_inbox(vm: VaultManager, retries: int = 3) -> None:
    """Process the inbox."""
    agent = init_agent()
    for _ in range(retries):
        result = agent.run_sync("Process the inbox.", deps=vm)
        if result.output:
            break
    else:
        raise ValueError("Failed to process the inbox.")


def cli(vm: VaultManager, hot_start: str | None = None) -> None:
    """Simple chat CLI; exits when the agent returns a non-str (structured result).

    Args:
        agent: The agent to run.
        vm: The vault manager to use.
        hot_start: The hot start message to use.

    Returns:
        The final structured output (the agent's output DTO) when the agent
        returns a non-string; the loop exits at that point.
    """
    agent = init_agent()

    message_history: list[Any] = []
    while True:
        if not hot_start:
            user_message = input("\n> You: ").strip()
        else:
            user_message = hot_start
            hot_start = None

        if not user_message:
            continue

        result = agent.run_sync(user_message, deps=vm, message_history=message_history)
        print(f"\n> Agent: {result.output}")  # noqa: T201
        message_history = result.all_messages()
