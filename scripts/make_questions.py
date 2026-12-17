import json
from pathlib import Path

OUT = Path(__file__).parent.parent / "data" / "questions.jsonl"
questions=[{"id": 1,
  "question": "How many years did Arsenal play at Highbury before moving to the Emirates Stadium?",
  "answer": "93 years",
  "source_file": ["Arsenal_F_C.txt"],
  "evidence": ["In July 2006, they moved into the Emirates Stadium, after 93 years at Highbury."],
  "answerable": True},
  {
    "id": 2,
    "question": "who was the coach when Arsenal won the league title without losing? ",
    "answer": "Arsène Wenger",
    "source_file": ["Arsenal_F_C.txt"],
    "evidence": ["The club metamorphosed during the tenure of French manager Arsène Wenger, who was appointed in October 1996." ,"won the Premier League in 2003–04 without losing a single match, an achievement which earned the side the nickname \"The Invincibles\". "],
    "answerable": True

  },
{
  "id": 3,
  "question": "In what year was Anfield built? ",
  "answer": "1884",
  "source_file": ["Liverpool_F_C.txt"],
  "evidence": ["Liverpool's home stadium is Anfield, which was built in 1884 on land adjacent to Stanley Park."],
  "answerable": True

},
  {
  "id": 4,
    "question": "How much does an Arsenal season ticket cost?",
    "answer": "not in corpus",
    "source_file": [],
    "evidence": [],
    "answerable": False
},
  {
  "id": 5,
  "question": "how many followers does Liverpool  have in Instagram? ",
  "answer": "not in corpus",
  "source_file": [],
  "evidence": [],
  "answerable": False,
    "note": "near-miss: corpus has 10M YouTube subscribers, no Instagram figure"

},
{
  "id": 6,
  "question": "which company is the kit supplier for manchester city",
  "answer": "not in corpus",
  "source_file": [],
  "evidence": [],
  "answerable": False,
  "note": "heading exists but table was dropped; model may answer Puma from memory"

},
{
  "id": 7,
  "question": "when the deal between Borussia Dortmund and Manchester city has announced ?",
  "answer": "10 may 2022",
  "source_file": ["Erling_Haaland.txt"],
  "evidence": ["On 10 May, Dortmund announced that Haaland would be leaving at the end of the season to sign for Premier League club Manchester City.",
  "On 10 May 2022, Premier League club Manchester City announced they had reached a deal to sign Haaland after activating his €60 million (£51.2 million) release clause"],
  "answerable": True

},
{
  "id": 8,
  "question": "when was the last time Liverpool became european champion?  ",
  "answer": "2019",
  "source_file": ["Mohamed_Salah.txt","Liverpool_F_C.txt"],
  "evidence": [" Salah scored Liverpool's first goal in a 2–0 win over Tottenham in the 2019 Champions League final from a penalty.","Liverpool won two further European Cups in 2005 and 2019 under the management of Rafael Benítez and Jürgen Klopp, respectively;"],
  "answerable": True

},
{
  "id": 9,
  "question": "which team won the premier league title in 2025-2026 season? ",
  "answer": "Arsenal",
  "source_file": ["2025_26_Premier_League.txt","Arsenal_F_C.txt"],
  "evidence": ["On 24 May, Arsenal were crowned champions after being presented with the Premier League trophy after a 2–1 away win against Crystal Palace on the final day of the season.",
    "On 19 May 2026, in the 2025–26 season, Arsenal secured its 14th league title and its first since the 2003–04 season with one game to spare, by virtue of AFC Bournemouth's 1–1 draw against Manchester City."],
  "answerable": True

},
{
  "id": 10,
  "question": "how many teams compete in 2026-27 premier league? ",
  "answer": "twenty teams",
  "source_file": ["2026_27_Premier_League.txt"],
  "evidence": ["Twenty teams are competing in the league – the top seventeen teams from the previous season and the three teams promoted from the Championship."],
  "answerable": True

},
  {
  "id": 11,
  "question": "how many titles did Manchester city win from 2017-18 to 2023-24?",
  "answer": "six titles",
  "source_file": ["Manchester_City_F_C.txt"],
  "evidence": ["Between the 2017–18 and 2023–24 Premier League seasons, City won six out of possible seven league titles, only finishing second behind Liverpool in the 2019–20 season."],
  "answerable": True

},
{
  "id": 12,
  "question": "What nickname is Mohamed Salah known by?",
  "answer": "Egyptian King",
  "source_file": ["Mohamed_Salah.txt"],
  "evidence": ["He is widely regarded as one of the best players of his generation and one of the greatest African players of all time.",
    "Dubbed the \"Egyptian King\", he is the all-time top foreign goalscorer in the Premier League, the all-time top African goalscorer in the UEFA Champions League, and the all-time top scorer of the Egypt national team."],
  "answerable": True

},
{
  "id": 13,
  "question": "when west ham sacked Julen Lopetegui? ",
  "answer": "8 january 2025",
  "source_file": ["2024_25_Premier_League.txt"],
  "evidence": ["On 8 January 2025, West Ham United sacked Julen Lopetegui with the club sitting in 14th place.",
  "His final match in charge was a 4–1 away defeat to Manchester City."],
  "answerable": True

},
{
  "id": 14,
  "question": "which team has scored the most points in a season?  ",
  "answer": "Manchester City",
  "source_file": ["Premier_League_records_and_statistics.txt"],
  "evidence": ["Most points in a season: 100, Manchester City (2017–18)"],
  "answerable": True

},

{"id": 15,
 "question": "How long had Manchester United waited for a league title before winning the first Premier League season?",
 "answer": "twenty-six years",
 "source_file": ["Premier_League.txt"],
 "evidence": ["Manchester United won the inaugural edition of the new league, ending a twenty-six year wait to be crowned champions of England."],
 "answerable": True}

]

with open(OUT,"w",encoding="utf-8") as f:
    for item in questions:
        string=json.dumps(item,ensure_ascii=False)
        f.write(string+"\n")



for i, line in enumerate(open(OUT, encoding="utf-8"), 1):
    json.loads(line)
    print("ok", i)


