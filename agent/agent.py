from models import model
from tools import calculate_right_refund, get_user_purchase_history, get_today_date, issue_refund_ticket
from dotenv import load_dotenv
from langchain.agents import create_agent
from prompts import agent_system_prompt
from objects import Answer
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import HumanMessage, AIMessage
from uuid import uuid4

load_dotenv()

tools = [calculate_right_refund, get_today_date, get_user_purchase_history, issue_refund_ticket]

# System prompt first, tools next — optimal order for prompt caching
agent = create_agent(
    model=model,
    tools=tools,
    system_prompt=agent_system_prompt,
    checkpointer=InMemorySaver(),
)

DONE_KEYWORDS = ["ticket has been issued", "refund ticket", "no refund", "not eligible", "cannot process"]


def run_conversation():
    config = {"configurable": {"thread_id": str(uuid4())}}

    question = HumanMessage(content="I would like to request a refund")
    conversation = True

    while conversation:
        response = agent.invoke({"messages": [question]}, config=config)
        last_message = response["messages"][-1].content

        is_done = any(kw in last_message.lower() for kw in DONE_KEYWORDS)
        structured_response = Answer(answer=last_message, conversation=not is_done)

        print(structured_response.answer)

        conversation = structured_response.conversation

        if conversation:
            user_input = input("Reply: \n")
            question = HumanMessage(content=user_input)

    print("the job is done")


run_conversation()
