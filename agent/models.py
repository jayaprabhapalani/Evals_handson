from dotenv import load_dotenv
from langchain.chat_models import init_chat_model


load_dotenv()

#model initilization
model=init_chat_model(model="openai/gpt-oss-120b", model_provider="groq")

#testing model
#response=model.invoke("Hello, how are you?")
#print(response.content)