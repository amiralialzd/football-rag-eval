from http.client import responses

import openai
import os
from dotenv import load_dotenv

load_dotenv()
client=openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"),base_url="https://api.openai.com/v1")

# for model in client.models.list():
#     print(model)

message=[{'role':'system','content' :'you are a system for helping'},
         {'role':'user', 'content':'say hello in five words only '}]
answer=client.chat.completions.create(model='gpt-5.4-mini-2026-03-17',messages=message)
print(answer.choices[0].message.content)
# print(answer.usage)
# print(answer.model)
