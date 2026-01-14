import json
from typing import Any

import requests

from task.models.message import Message
from task.models.role import Role
from task.tools.base import BaseTool


class DialClient:

    def __init__(
            self,
            endpoint: str,
            deployment_name: str,
            api_key: str,
            tools: list[BaseTool] | None = None
    ):
        if not api_key:
            raise Exception('API key is required')
        self._endpoint = f"{endpoint}/openai/deployments/{deployment_name}/chat/completions"
        self._api_key = api_key
        self._tools_dict: dict[str, BaseTool] = {tool.name: tool for tool in tools} or {}
        self._tools = [tool.schema for tool in tools]


    def get_completion(self, messages: list[Message], print_request: bool = True) -> Message:
        headers = {"api-key": self._api_key, "Content-Type": "application/json"}
        request_data = {
            "messages": [msg.to_dict() for msg in messages],
            "tools": self._tools
        }
        response = requests.post(self._endpoint, json=request_data, headers=headers)
        if response.status_code != 200:
            raise Exception(f"Request failed: {response.status_code} {response.json()}")
        choice = response.json()["choices"][0]
        message_data = choice["message"]
        content = message_data["content"]
        tool_calls = message_data.get("tool_calls")
        ai_response = Message(Role.AI, content, tool_calls=tool_calls)
        if choice.get("finish_reason") == "tool_calls":
            messages.append(ai_response)
            tool_messages = self._process_tool_calls(tool_calls)
            messages.extend(tool_messages)
            return self.get_completion(messages, print_request)
        else:
            return ai_response

    def _process_tool_calls(self, tool_calls: list[dict[str, Any]]) -> list[Message]:
        """Process tool calls and add results to messages."""
        tool_messages = []
        for tool_call in tool_calls:
            tool_call_id = tool_call["id"]
            function = tool_call["function"]
            function_name = function["name"]
            arguments = json.loads(function["arguments"])
            tool_execution_result = self._call_tool(function_name, arguments)
            tool_messages.append(Message(Role.TOOL, name=function_name, tool_call_id=tool_call_id, content=tool_execution_result))
            # print(f"FUNCTION '{function_name}'\n{tool_execution_result}\n{'-' * 50}")
        return tool_messages

    def _call_tool(self, function_name: str, arguments: dict[str, Any]) -> str:
        tool = self._tools_dict.get(function_name)
        if tool is None:
            return f"Unknown function: {function_name}"
        return tool.execute(arguments)
