import json
import os
import re
from sentence_transformers import SentenceTransformer
import time
import numpy as np
def chunk_text(text,max_words,overlaps_words):
    chunk = []
    list_sentences=[]
    text=re.sub(r"\s+", " ", text).strip()
    start=max_words-overlaps_words

    if overlaps_words >= max_words:
        raise ValueError("over_lap must be less than max_words")

    split_words = text.split()


    for i in range(len(split_words)):
        if i ==0:
            windows= split_words[i:i+max_words]
            chunk.append(windows)
        else:
            end = start + max_words
            windows = split_words[start:end]
            chunk.append(windows)
            start=end -overlaps_words

            if end>=len(split_words):
                break

    for i in chunk[:]:
        if len(i)==0:
            chunk.remove(i)
    for i in chunk:
        sentence=" ".join(i)
        list_sentences.append(sentence)

    return list_sentences



print(chunk_text("w1 w2 w3 w4 w5 w6 w7 w8 w9 w10", 4, 1))
data=[]
with open("/Users/amirali/Desktop/corpus/football-rag-eval/data/questions.jsonl","r",encoding="utf-8") as file:
   for line in file:
       l=json.loads(line)
       data.append(l)

file.close()

chunk_file=[]

def survival(size,overlap_words):
       survive_st=0
       not_survive_st=0
       qus=0
       not_qus=0
       for dic in data:
              chunk = []
              if dic["answerable"]:
                  for i in dic["source_file"]:
                     with open(f"/Users/amirali/Desktop/corpus/football-rag-eval/data/corpus/{i}","r",encoding="utf-8") as sources:
                      sentences=sources.read()
                      list_sentences=chunk_text(sentences,size,overlap_words)
                      chunk.extend(list_sentences)
                      chunk_file.append({"file":i,"text":list_sentences})

                  all_ok=True
                  for string in dic["evidence"]:
                     string=re.sub(r"\s+", " ", string).strip()
                     if any(string in c for c in chunk):
                        survive_st+=1

                     else:
                         not_survive_st+=1
                         all_ok=False

                  if all_ok:
                         qus+=1
                  else:
                          not_qus+=1


       return  not_qus , qus , survive_st , not_survive_st




# print(survival(100000, 0))
# size=[200,100,400]
# overlap=[0,40]
# for j in  overlap:
#     for i in size:
#      print(f"size {i}, overlap {j}")
#      print(survival(i,j))


def build_records(size,overlap):
 file_name=[]
 file_text=[]
 for name in sorted(os.listdir("/Users/amirali/Desktop/corpus/football-rag-eval/data/corpus")):
    if ".txt" in name:
     with open(f"/Users/amirali/Desktop/corpus/football-rag-eval/data/corpus/{name}","r",encoding="utf-8") as source:
        file=source.read()
        sentences=chunk_text(file,size,overlap)
        for i in sentences:
            if len(i)==0:
                sentences.remove(i)
        for i in sentences:
            file_text.append({"file":name,"text":i})
 for i in file_text:
     file_name.append(i["file"])
 # print(f"len of records {len(file_text)}")
 # print(f"name of the files {set(file_name)}")
 # print(f"first file {file_text[0]['file']} and last one {file_text[-1]['file']}")
 return file_text


model = SentenceTransformer("all-MiniLM-L6-v2")
records=build_records(200, 40)
just_chunks=[]
start=time.perf_counter()
for dic in records:
    just_chunks.append(dic["text"])
chunk_vecs=model.encode(just_chunks)
end=time.perf_counter()
#
# print(f"time was {end-start}")
#
# print(chunk_vecs.shape)

question_evidences=[]
answerable_questions=[]
for dic in data:
    if dic["answerable"]:
        answerable_questions.append(dic["question"])
        if "which team won the premier league title in 2025-2026 season?" in dic["question"].lower():
            for i in dic["evidence"]:
             texts=re.sub(r"\s+", " ", i).strip()
             question_evidences.append(texts)


questions_encoded=model.encode(answerable_questions)
# print(chunk_vecs.shape,questions_encoded.shape)
def similarity(question, chunk):
    dot=np.dot(question,chunk)
    magnitude_q =np.linalg.norm(question)
    magnitude_chunk=np.linalg.norm(chunk)
    res= dot /(magnitude_q * magnitude_chunk)
    return res

print(answerable_questions[5])
scores=[]
numbers=[]
for i in range(len(chunk_vecs)):

    score=similarity(questions_encoded[5],chunk_vecs[i])
    scores.append({"index":i,"score":score})
    numbers.append(score)

scores=sorted(scores,key=lambda x: x['score'],reverse=True)

best3=scores[:3]
# print(best3)


print(f"evidence of the question idx 5 {question_evidences}")

is_found = 0
indexes=[]
for evidence in question_evidences:
    for indx in range(len(records)):
        record_text = re.sub(r"\s+", " ", records[indx]["text"]).strip()
        if evidence in record_text:
            print(f"{evidence} found")
            is_found+=1
            indexes.append(indx)

if is_found==len(question_evidences):
            print(f"found both strings and indexes {indexes} \n")

elif is_found<len(question_evidences):
            print(f"found {is_found} strings  in  indexes {indexes}")
else:
        print("not found even one time")


for i  in scores:
    idx = i["index"]
    for j in indexes:
     if idx==j:
      print(records[idx]["file"])
      print(f"score {i['score']}")
      for rank , item in enumerate(scores,start=1):
         if item["index"]==idx:
              print(f"the rank is {rank}  ")
              print("\n")


def no_loop_similarity(question,chunks):
    dot=np.dot(chunks,question)
    cs=np.linalg.norm(chunks,axis=1)
    q=np.linalg.norm(question)
    res= dot / (q*cs)
    return res




no_loop_scores=no_loop_similarity(questions_encoded[5],chunk_vecs)
print(no_loop_scores.shape)




# if np.allclose(no_loop_scores,numbers):
#     print("true")
# else:
#      print("false")
# sorted_numbers=sorted(no_loop_scores,reverse=True)
# sorted_numbers=sorted_numbers[0:3]
# print(sorted_numbers)

# inx=[]
# for i in best3:
#      print(i["score"])
#     if i["score"] in sorted_numbers:
#         inx.append(i["index"])

# print(f"top 3 indexes after comparison {inx}")

answerable_Q_data=[]
for dic in data:
    if dic["answerable"]:
        answerable_Q_data.append(dic)


encoded_questions=model.encode([x["question"] for x in answerable_Q_data])

strict_rank = []
lenient_rank = []
for z,dic in zip(encoded_questions,answerable_Q_data):
    score=no_loop_similarity(z,chunk_vecs)
    order=np.argsort(-score)
    best_per_string=[]

    for evidence in dic["evidence"]:
      string_indexes = []
      evidence_str_normalization = re.sub(r"\s+", " ", evidence).strip()

      for i in range(len(just_chunks)):
         if evidence_str_normalization in just_chunks[i]:
             string_indexes.append(i)

      string_indexes = sorted(string_indexes)
      ranks=[]
      for c in string_indexes:
       rank = list(order).index(c) + 1
       ranks.append(rank)

      if not ranks :
         print(f"the question id  {dic['id']} returns empty")

      best = min(ranks)
      best_per_string.append(best)
    strict_rank.append(max(best_per_string))
    lenient_rank.append(min(best_per_string))


    # print(f"question id {dic['id']} strict rank {max(best_per_string)} and lenient rank {min(best_per_string)} ")
for num in [1, 3, 5, 10, 20]:
    count_strict = 0
    for i in strict_rank:
            if num>=i:
               count_strict+=1
    # print(f"for strict {count_strict} questions has bellow or at {num}")




for num in [1, 3, 5, 10, 20]:
    count_lenient = 0
    for i in lenient_rank:
        if num >= i:
            count_lenient += 1
    # print(f" for lenient {count_lenient} questions has bellow or at {num}")


def evaluate(size,overlap):

    pair_of_S_L=[]
    record=build_records(size,overlap)
    texts_chunk = ([x["text"] for x in record])

    print(len(texts_chunk))
    print(type(texts_chunk[0]))

    encoded_chunk=model.encode([x["text"] for x in record])
    encoded_answerable_q=model.encode([x["question"] for x in answerable_Q_data])

    for z, dic in zip(encoded_answerable_q, answerable_Q_data):
        score = no_loop_similarity(z, encoded_chunk)
        order = np.argsort(-score)
        best_per_strings = []

        for evidence in dic["evidence"]:
            string_indexes = []
            evidence_str_normalization = re.sub(r"\s+", " ", evidence).strip()

            for i in range(len(texts_chunk)):
                if evidence_str_normalization in texts_chunk[i]:
                    string_indexes.append(i)

            string_indexes = sorted(string_indexes)
            ranks = []

            for c in string_indexes:
                rank = list(order).index(c) + 1
                ranks.append(rank)

            if not ranks:
                print(f"the question id  {dic['id']} returns empty")
                return None

            else:
             best = min(ranks)
             best_per_strings.append(best)

        pair_of_S_L.append([max(best_per_strings),min(best_per_strings)])
    return pair_of_S_L



print(evaluate(200,40))
print(evaluate(400, 40))
print(evaluate(100, 40))


def token_check(size, overlap):
    record=build_records(size, overlap)
    text_chunk=record[0]["text"]
    tokn_count=len(model.tokenizer(text_chunk)["input_ids"])
    word=len(text_chunk.split())

    return tokn_count ,word




# print(token_check(200,40))
# print(token_check(400, 40))
# print(token_check(100, 40))


