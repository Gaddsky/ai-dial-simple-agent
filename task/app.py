import os

from task.client import DialClient
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role
from task.prompts import SYSTEM_PROMPT
from task.tools.users.create_user_tool import CreateUserTool
from task.tools.users.delete_user_tool import DeleteUserTool
from task.tools.users.get_user_by_id_tool import GetUserByIdTool
from task.tools.users.search_users_tool import SearchUsersTool
from task.tools.users.update_user_tool import UpdateUserTool
from task.tools.users.user_client import UserClient
from task.tools.web_search import WebSearchTool

DIAL_ENDPOINT = "https://ai-proxy.lab.epam.com"
API_KEY = os.getenv('DIAL_API_KEY')

def main():
    user_client = UserClient()
    dial_client = DialClient(
        DIAL_ENDPOINT,
        "gpt-4o",
        API_KEY,
        [
            WebSearchTool(API_KEY, DIAL_ENDPOINT),
            GetUserByIdTool(user_client),
            SearchUsersTool(user_client),
            CreateUserTool(user_client),
            UpdateUserTool(user_client),
            DeleteUserTool(user_client)
        ]
    )
    conversation = Conversation()
    conversation.add_message(Message(Role.SYSTEM, SYSTEM_PROMPT))

    while True:
        user_input = input("> ").strip()
        if user_input == "quit" or user_input == "exit":
            break
        conversation.add_message(Message(Role.USER, user_input))
        response = dial_client.get_completion(conversation.get_messages())
        conversation.add_message(response)
        print(response.content)

main()

#TODO:
# Request sample:
# Add Andrej Karpathy as a new user