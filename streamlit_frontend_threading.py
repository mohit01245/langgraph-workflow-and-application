import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage, AIMessage
import uuid

# ****************************************
# Utility Functions
# ****************************************

def generate_thread_id():
    return str(uuid.uuid4())


def reset_chat():
    thread_id = generate_thread_id()

    st.session_state['thread_id'] = thread_id
    add_thread(thread_id)
    st.session_state['message_history'] = []


def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)


def load_conversation(thread_id):
    config = {
        'configurable': {
            'thread_id': thread_id
        }
    }

    state = chatbot.get_state(config=config)

    return state.values.get('messages', [])


# ****************************************
# Session Setup
# ****************************************

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = []

add_thread(st.session_state['thread_id'])


# ****************************************
# Sidebar UI
# ****************************************

st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:

    if st.sidebar.button(thread_id):

        st.session_state['thread_id'] = thread_id

        messages = load_conversation(thread_id)

        temp_messages = []

        for msg in messages:

            if isinstance(msg, HumanMessage):
                role = 'user'

            elif isinstance(msg, AIMessage):
                role = 'assistant'

            else:
                continue

            # Only extract text content
            content = msg.content

            if isinstance(content, str):
                text_content = content

            elif isinstance(content, list):
                text_content = ''.join(
                    block.get('text', '')
                    for block in content
                    if isinstance(block, dict)
                    and block.get('type') == 'text'
                )

            else:
                text_content = ''

            if text_content:
                temp_messages.append({
                    'role': role,
                    'content': text_content
                })

        st.session_state['message_history'] = temp_messages

        st.rerun()


# ****************************************
# Main Chat UI
# ****************************************

st.title('LangGraph AI Chatbot')

# Display previous messages

for message in st.session_state['message_history']:

    with st.chat_message(message['role']):
        st.markdown(message['content'])


# User Input

user_input = st.chat_input('Type here...')

if user_input:

    # Display user message

    st.session_state['message_history'].append({
        'role': 'user',
        'content': user_input
    })

    with st.chat_message('user'):
        st.markdown(user_input)


    CONFIG = {
        'configurable': {
            'thread_id': st.session_state['thread_id']
        }
    }


    # Generate AI Response

    with st.chat_message('assistant'):

        def ai_only_stream():

            for message_chunk, metadata in chatbot.stream(
                {
                    'messages': [
                        HumanMessage(content=user_input)
                    ]
                },
                config=CONFIG,
                stream_mode='messages'
            ):

                if isinstance(message_chunk, AIMessage):

                    content = message_chunk.content

                    if isinstance(content, str) and content:
                        yield content

                    elif isinstance(content, list):

                        for block in content:

                            if (
                                isinstance(block, dict)
                                and block.get('type') == 'text'
                            ):
                                text = block.get('text', '')

                                if text:
                                    yield text


        ai_message = st.write_stream(ai_only_stream())


    # Save assistant response

    st.session_state['message_history'].append({
        'role': 'assistant',
        'content': ai_message
    })