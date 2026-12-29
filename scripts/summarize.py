import json
def print_summerize_r1():
    answerable=0
    unanswerable=0

    supported_a=0
    supported_un=0

    unsupported_a=0
    unsupported_un=0

    correct_un=0
    correct_a=0

    incorrect_un=0
    incorrect_a=0

    refused_a=0
    refused_un=0

    not_refused_a=0
    not_refused_un=0


    with open("/Users/amirali/Desktop/corpus/football-rag-eval/results/labels_run1.json","r",encoding="utf-8") as f :
        doc=json.load(f)
        for line in doc:
            if line["answerable"]:
                answerable+=1
                if line["supported"]:
                    supported_a+=1
                else:
                    unsupported_a+=1
                if line["correct"]:
                        correct_a+=1
                else:
                    incorrect_a += 1
                if line ["refused"]:
                         refused_a+=1
                else:
                        not_refused_a+=1



            elif not line["answerable"]:
                unanswerable+=1
                if line["supported"]:
                    supported_un+=1
                else:
                    unsupported_un += 1
                if line["correct"]:
                        correct_un+=1
                else:
                        incorrect_un += 1

                if line ["refused"]:
                        refused_un+=1
                else:
                        not_refused_un+=1



    print(f" for run 1 : answerable  category : number of answerable:  {answerable}  supported {supported_a} correct {correct_a} refused {refused_a} not refused {not_refused_a} not support {unsupported_a} incorrect {incorrect_a}  ")

    print(f" for run 1 : unanswerable  category : number of answerable:  {unanswerable}  supported {supported_un} correct {correct_un} refused {refused_un} not refused {not_refused_un} not support {unsupported_un} incorrect {incorrect_un}  ")




print_summerize_r1()


def print_summerize_r2():
    answerable = 0
    unanswerable = 0

    supported_a = 0
    supported_un = 0

    unsupported_a = 0
    unsupported_un = 0

    correct_un = 0
    correct_a = 0

    incorrect_un = 0
    incorrect_a = 0

    refused_a = 0
    refused_un = 0

    not_refused_a = 0
    not_refused_un = 0

    with open("/Users/amirali/Desktop/corpus/football-rag-eval/results/labels_run2.json", "r", encoding="utf-8") as f:
        doc = json.load(f)
        for line in doc:
            if line["answerable"]:
                answerable += 1
                if line["supported"]:
                    supported_a += 1
                else:
                    unsupported_a += 1
                if line["correct"]:
                    correct_a += 1
                else:
                    incorrect_a += 1
                if line["refused"]:
                    refused_a += 1
                else:
                    not_refused_a += 1



            elif not line["answerable"]:
                unanswerable += 1
                if line["supported"]:
                    supported_un += 1
                else:
                    unsupported_un += 1
                if line["correct"]:
                    correct_un += 1
                else:
                    incorrect_un += 1

                if line["refused"]:
                    refused_un += 1
                else:
                    not_refused_un += 1

    print(
        f" for run 2 : answerable  category : number of answerable:  {answerable}  supported {supported_a} correct {correct_a} refused {refused_a} not refused {not_refused_a} not support {unsupported_a} incorrect {incorrect_a}  ")

    print(
        f" for run 2 : unanswerable  category : number of answerable:  {unanswerable}  supported {supported_un} correct {correct_un} refused {refused_un} not refused {not_refused_un} not support {unsupported_un} incorrect {incorrect_un}  ")


print_summerize_r2()

