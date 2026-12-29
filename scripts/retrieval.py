import json
import os
import re
import numpy as np
from sentence_transformers import SentenceTransformer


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



data=[]
with open("/Users/amirali/Desktop/corpus/football-rag-eval/data/questions.jsonl","r",encoding="utf-8") as file:
    for line in file:
        l=json.loads(line)
        data.append(l)

answerable_Q_data=[]
for dic in data:
    if dic["answerable"]:
        answerable_Q_data.append(dic)

model = SentenceTransformer("all-MiniLM-L6-v2")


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


def build_records(size,overlap):
    file_text=[]
    for name in sorted(os.listdir("/Users/amirali/Desktop/corpus/football-rag-eval/data/corpus")):
        if ".txt" in name:
            with open(f"/Users/amirali/Desktop/corpus/football-rag-eval/data/corpus/{name}","r",encoding="utf-8") as source:
                file=source.read()
                sentences=chunk_text(file,size,overlap)
                for i in sentences:
                    file_text.append({"file":name,"text":i})
    return file_text


def no_loop_similarity(question,chunks):
    dot=np.dot(chunks,question)
    cs=np.linalg.norm(chunks,axis=1)
    q=np.linalg.norm(question)
    res= dot / (q*cs)
    return res


def build_index(size,overlap):

    record=build_records(size,overlap)
    encoded_chunk=model.encode([x["text"] for x in record])
    return record, encoded_chunk


def evaluate(size,overlap):
    pair_of_S_L=[]
    record, encoded_chunk = build_index(size,overlap)
    texts_chunk = ([x["text"] for x in record])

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


def token_check(size, overlap):
    record=build_records(size, overlap)
    text_chunk=record[0]["text"]
    tokn_count=len(model.tokenizer(text_chunk)["input_ids"])
    word=len(text_chunk.split())

    return tokn_count ,word


if __name__=="__main__":
    print(evaluate(200,40))
    print(evaluate(400, 40))
    print(evaluate(100, 40))



