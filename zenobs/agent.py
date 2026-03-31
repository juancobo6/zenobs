"""Handles the process of initializing an AI agent."""

import datetime
from typing import Any

from pydantic_ai import Agent, FunctionToolset

from .tools import (
    add_meeting,
    add_person,
    add_project,
    add_task,
    delete_meeting,
    delete_person,
    delete_task,
    project_context,
    update_meeting,
    update_person,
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
    person_tools.add_function(add_person)
    person_tools.add_function(update_person)
    person_tools.add_function(delete_person)

    project_tools = FunctionToolset[VaultManager]()
    project_tools.add_function(add_project)
    project_tools.add_function(update_project)

    context_tools = FunctionToolset[VaultManager]()
    context_tools.add_function(project_context)
    context_tools.add_function(vault_context)

    agent = Agent[VaultManager, str](
        model=MODEL,
        instructions=(
            "You are a helpful assistant that can help "
            "with tasks, projects, meetings, and people.\n\n"
            "Note filenames (the stems used for meeting and task notes, without `.md`): "
            "write them like human titles, not code identifiers—use spaces between words, "
            "capitalize like a normal heading or title (e.g. \"Weekly Planning Sync\", "
            "\"Draft launch announcement\"). Do not use snake_case, kebab-case, or "
            "all-lowercase names even though they are file names."
        ),
        toolsets=[
            task_tools,
            project_tools,
            meeting_tools,
            person_tools,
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
