import json

from retrieval import chunk_text,build_records,no_loop_similarity,model,build_index,answerable_Q_data
import numpy as np
from llm_test import client

refusal="I could not find the answer from my database please check other available sources to get the desired answer"

records, encoded_chunks = build_index(200, 40)
def retrieve(question,k=10):

    lis=[]
    encoded_q=model.encode(question)
    score=no_loop_similarity(encoded_q,encoded_chunks)
    order=np.argsort(-score)
    best_k=order[:k]

    for z in best_k:
        lis.append({"file":records[z]["file"],"text":records[z]["text"],"score":float(score[z])})
    return lis






def build_prompt(question,records):
    passage=[]
    for indx,rec in enumerate(records,start=1):
        txt=f"[{indx}] {rec['file']}\n{rec['text']}"
        passage.append(txt)
    formatted_passages = "\n\n".join(passage)

    str=f"""Instructions:
- Answer only from the numbered passages below.
- Cite the passages you used like, [2].
- If the passages do not contain the answer, reply with: {refusal}

Passages:
{formatted_passages}

Question: {question}"""

    return str



# if __name__=="__main__":
 # record=retrieve("what teams salah has ever played in ")
 # pro=build_prompt("what teams salah has ever played in ",record)



def call_client(prompt):
    responses=client.chat.completions.create(model="gpt-5.4-mini-2026-03-17",messages=[{"role":"user","content":prompt}])
    # print(f"token usage:  {responses.usage.prompt_tokens} token completion: {responses.usage.completion_tokens}")
    # print(f"response model {responses.model}")
    # print(f"answer is : {responses.choices[0].message.content}")
    return {"answer":responses.choices[0].message.content,"prompt_tokens":responses.usage.prompt_tokens,"completion_tokens": responses.usage.completion_tokens ,"model":responses.model}


# call_client()
def data_leak():
 count = 0
 cnt=0
 for data in answerable_Q_data:
    evi=data["evidence"]
    rec=retrieve(data["question"])
    print(rec)
    pro=build_prompt(data["question"],rec)
    print(pro)
    for i in evi:
     if i  in pro :
        if any(i in x["text"]  for x in rec):
          cnt+=1
        else:
            count+=1
 print(f" legit {cnt} ")
 print(f" {count} leak found ")


# data_leak()
def store_info():
 with open("/Users/amirali/Desktop/corpus/football-rag-eval/data/questions.jsonl","r",encoding="utf-8") as f :
    for line in f:
     q = json.loads(line)

     # print(q)
     ret=retrieve(q["question"])
     # print(ret)
     pro=build_prompt(q["question"],ret)
     # print(pro)
     answers=call_client(pro)
     # print(answers)
     dic={"id":q["id"],"question":q["question"],"answerable":q["answerable"],"prompt":pro,"prompt_tokens":answers["prompt_tokens"],"completion_tokens":answers["completion_tokens"],"model":answers["model"],"answer":answers["answer"]}
     with open("/Users/amirali/Desktop/corpus/football-rag-eval/results/rag_answers.jsonl", "a", encoding="utf-8") as fl:
         fl.write(json.dumps(dic, ensure_ascii=False) + "\n")


if __name__=="__main__":
 store_info()



