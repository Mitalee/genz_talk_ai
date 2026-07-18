import json
import os
import random
import streamlit as st
import openai
import requests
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

###### Tools ######
def get_meme():
    try:
        resp = requests.get("https://api.imgflip.com/get_memes", timeout=5)
        resp.raise_for_status()
        memes = resp.json()["data"]["memes"]
        meme = random.choice(memes)
        return {"name": meme["name"], "url": meme["url"]}
    except Exception as e:
        return {"error": str(e)}

TOOL_SCHEMAS = [
    {
        "name": "get_meme",
        "description": "Fetch a random popular meme template (name + image URL) to post in the chat.",
        "parameters": {"type": "object", "properties": {}},
    }
]

TOOL_FUNCTIONS = {"get_meme": get_meme}

def get_completion_from_messages(messages, model=st.session_state["openai_model"], temperature=0):
    # strip any non-API fields (e.g. "usage", "tool") we stash on history entries for display
    api_messages = [{"role": m["role"], "content": m["content"]} for m in messages]

    print("\n===== Round 1 request (model deciding whether to call a tool) =====")
    print(json.dumps(api_messages, indent=2, ensure_ascii=False))

    response = openai.ChatCompletion.create(
        model=model,
        messages=api_messages,
        temperature=temperature, # this is the degree of randomness of the model's output
        functions=TOOL_SCHEMAS,
        function_call="auto",
    )

    print("\n===== Round 1 response (model deciding whether to call a tool) =====")
    print(json.dumps(response, indent=2, ensure_ascii=False, default=str))

    usage = dict(response["usage"])
    message = response.choices[0].message
    function_call = message.get("function_call")

    if not function_call:
        return message["content"], usage, None

    tool_name = function_call["name"]
    print(f"\n===== Tool call detected: {tool_name} =====")

    tool_result = TOOL_FUNCTIONS[tool_name]()
    print("\n===== Tool result =====")
    print(json.dumps(tool_result, indent=2, ensure_ascii=False))

    api_messages.append({"role": "assistant", "content": None, "function_call": dict(function_call)})
    api_messages.append({"role": "function", "name": tool_name, "content": json.dumps(tool_result)})

    print("\n===== Round 2 request (with tool result) =====")
    print(json.dumps(api_messages, indent=2, ensure_ascii=False))

    response_2 = openai.ChatCompletion.create(
        model=model,
        messages=api_messages,
        temperature=temperature,
    )

    print("\n===== Round 2 response (final Gen-Z-voiced reply) =====")
    print(json.dumps(response_2, indent=2, ensure_ascii=False, default=str))

    for key in ("prompt_tokens", "completion_tokens", "total_tokens"):
        usage[key] += response_2["usage"][key]

    tool_info = {"name": tool_name, "result": tool_result}
    return response_2.choices[0].message["content"], usage, tool_info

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
        if message.get("tool"):
            t = message["tool"]
            st.image(t["result"]["url"], caption=t["result"].get("name"))
            st.caption(f"🛠️ used tool: {t['name']} (imgflip.com)")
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
        response, usage, tool_info = get_completion_from_messages(st.session_state.messages, temperature=1)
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
        if tool_info:
            st.image(tool_info["result"]["url"], caption=tool_info["result"].get("name"))
            st.caption(f"🛠️ used tool: {tool_info['name']} (imgflip.com)")
        st.caption(f"🔢 {usage['total_tokens']} tokens (prompt: {usage['prompt_tokens']}, completion: {usage['completion_tokens']})")

    st.session_state.token_usage["prompt_tokens"] += usage["prompt_tokens"]
    st.session_state.token_usage["completion_tokens"] += usage["completion_tokens"]
    st.session_state.token_usage["total_tokens"] += usage["total_tokens"]
    st.session_state.messages.append({"role": "assistant", "content": full_response, "usage": usage, "tool": tool_info}) #message will be saved in history for future responses

with st.sidebar:
    st.subheader("🔢 Token usage (session)")
    st.metric("Prompt tokens", st.session_state.token_usage["prompt_tokens"])
    st.metric("Completion tokens", st.session_state.token_usage["completion_tokens"])
    st.metric("Total tokens", st.session_state.token_usage["total_tokens"])
