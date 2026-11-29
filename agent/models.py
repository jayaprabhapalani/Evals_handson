from dotenv import load_dotenv
from langchain.chat_models import init_chat_model


load_dotenv()

#model initilization
model=init_chat_model(model="gemini-3.5-flash-lite", model_provider="google_genai")

#testing model
response=model.invoke("Hello, how are you?")
print(response.content)