from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from dotenv import load_dotenv
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver

# Load API key
load_dotenv()

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash"
)


# Define State
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# Define Chat Node
def chat_node(state: ChatState):

    messages = state['messages']

    response = llm.invoke(messages)

    return {"messages": [response]}


# Memory Checkpointer
checkpointer = InMemorySaver()


# Build Graph
graph = StateGraph(ChatState)

graph.add_node('chat_node', chat_node)

graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)


# Compile Graph
chatbot = graph.compile(checkpointer=checkpointer)