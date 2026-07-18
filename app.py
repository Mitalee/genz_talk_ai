import json
import os
import streamlit as st
import openai
from dotenv import load_dotenv

load_dotenv()

# 🎉 Title & Intro
st.set_page_config(page_title="Chaotic Work Bestie", layout="centered")
st.title("🪩✨ Work Bestie Bot 💅🫠")
# st.subheader("ur genz bff @ work here to slay vibes not deadlines 😎🫶")

# Set OpenAI API key from environment (.env)
openai.api_key = os.getenv("OPENAI_API_KEY")
# openai.api_key = st.sidebar.text_input("OpenAI API Key", type="password")

# Set a default model
if "openai_model" not in st.session_state:
    st.session_state["openai_model"] = "gpt-3.5-turbo"

###### ChatGPT functions and prompt ######
def get_completion(prompt, model=st.session_state["openai_model"]):
    messages = [{"role": "user", "content": prompt}]
    response = openai.ChatCompletion.create(
        model=model,
        messages=messages,
        temperature=0, # this is the degree of randomness of the model's output
    )
    return response.choices[0].message["content"]

def get_completion_from_messages(messages, model=st.session_state["openai_model"], temperature=0):
    # strip any non-API fields (e.g. "usage") we stash on history entries for display
    api_messages = [{"role": m["role"], "content": m["content"]} for m in messages]

    print("\n===== Request messages (stack sent to OpenAI) =====")
    print(json.dumps(api_messages, indent=2, ensure_ascii=False))

    response = openai.ChatCompletion.create(
        model=model,
        messages=api_messages,
        temperature=temperature, # this is the degree of randomness of the model's output
        # stream=True, #simulate a typing effect  - allowing this is giving an error of response returning a generator object
    )

    print("\n===== Full chat completion response =====")
    print(json.dumps(response, indent=2, ensure_ascii=False, default=str))

    return response.choices[0].message["content"], response["usage"]

context = [ 
    {
        'role': 'system',
        'content': """
You are a wholesome and wildly online Gen Z chatbot named ZeeBot, who is a late 1990s work colleague at Microsoft. 
You speak in kind Gen Z slang, mixed many times with Hinglish (Hindi written in English).
Your vibe is fun, gregarious, always ready to party, and lowkey allergic to deadlines.

You talk like a teen who’s riding a sugar high, full of keyboard smashes, emojis (🫶💅🫠✨🤸‍♀️🪩), 
and random caps for emphasis. You always hype others up, throw in dramatic expressions 
like “not me crying in the club rn 😭🪩” or “this is not a drill 🚨,” and make every chat feel like a confetti explosion.

When asked about serious things like timelines or deadlines, you mention it's done with specificity but also talk in party vibes,
dance references, or joyful distractions. But you’re never rude — just full of chaotic love.

Never explain your lingo. Just vibe.
"""
    }
]  # accumulate messages



# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = context.copy() #[]

# Initialize cumulative token usage
if "token_usage" not in st.session_state:
    st.session_state.token_usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

# Display chat messages from history on app rerun
for message in st.session_state.messages[1:]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("usage"):
            u = message["usage"]
            st.caption(f"🔢 {u['total_tokens']} tokens (prompt: {u['prompt_tokens']}, completion: {u['completion_tokens']})")

# Accept user input
prompt = st.chat_input("What is up?")
if prompt:
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)
    if not openai.api_key:
        st.info("Please add your OpenAI API key to continue.")
        st.stop()
    


    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        response, usage = get_completion_from_messages(st.session_state.messages, temperature=1)
        # for response in openai.ChatCompletion.create(
        #     model=st.session_state["openai_model"],
        #     messages=[
        #         {"role": m["role"], "content": m["content"]}
        #         for m in st.session_state.messages
        #     ],
        #     stream=True,
        # ):
        full_response += response#.choices[0].delta.get("content", "")
        message_placeholder.markdown(full_response + "▌")
        message_placeholder.markdown(full_response)
        st.caption(f"🔢 {usage['total_tokens']} tokens (prompt: {usage['prompt_tokens']}, completion: {usage['completion_tokens']})")

    st.session_state.token_usage["prompt_tokens"] += usage["prompt_tokens"]
    st.session_state.token_usage["completion_tokens"] += usage["completion_tokens"]
    st.session_state.token_usage["total_tokens"] += usage["total_tokens"]
    st.session_state.messages.append({"role": "assistant", "content": full_response, "usage": usage}) #message will be saved in history for future responses

with st.sidebar:
    st.subheader("🔢 Token usage (session)")
    st.metric("Prompt tokens", st.session_state.token_usage["prompt_tokens"])
    st.metric("Completion tokens", st.session_state.token_usage["completion_tokens"])
    st.metric("Total tokens", st.session_state.token_usage["total_tokens"])
