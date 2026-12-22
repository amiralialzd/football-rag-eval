from retrieval import chunk_text,build_records,no_loop_similarity,model,build_index
import numpy as np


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



if __name__=="__main__":
 record=retrieve("which team won the premier league title in 2025-2026 season?")
 prompt=build_prompt("which team won the premier league title in 2025-2026 season?",record)
 print(prompt)
 token_count=model.tokenizer(prompt)
 print(len(token_count["input_ids"]))

