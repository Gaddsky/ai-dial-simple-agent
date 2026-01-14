from typing import Any

from task.tools.users.base import BaseUserServiceTool


class SearchUsersTool(BaseUserServiceTool):

    @property
    def name(self) -> str:
        return "search_users"

    @property
    def description(self) -> str:
        return "Tool for searching users"

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Name of a user"
                },
                "surname": {
                    "type": "string",
                    "description": "Surname of a user"
                },
                "email": {
                    "type": "string",
                    "description": "Email of a user"
                },
                "gender": {
                    "type": "string",
                    "description": "Gender of a user"
                },
            },
            "required": []
        }

    def execute(self, arguments: dict[str, Any]) -> str:
        try:
            return self._user_client.search_users(**arguments)
        except Exception as ex:
            return f"User search failed: {ex}"
