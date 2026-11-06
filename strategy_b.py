import argparse, re, sys
sys.path.insert(0, "memory_examples")
from ch07_07_chunking_experiment import (
    load_model_tokenizer, token_count, chunk_by_tokens, load_docs, load_questions, norm)
import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

LIMIT = 256
OVERLAP = 32

ef = DefaultEmbeddingFunction()
tok = load_model_tokenizer(ef)
docs = load_docs("kb_text")
questions = load_questions("eval.json")

#I ran into trouble trying to figure out how to parse and split the text files when they dont have ##, so i have chat.mt make them have ## at the headings to mark them and to output them as .md files. I also needed help on specific syntax for digesting the document and understanding how to score the chunks. I've commented the code to the best of my ability to explain my understanding.
 
#splitting based on sections not tokens for part b
chunks = []
for name, text, in docs.items():
    #256 tokens added in to see if it helps with matching
    if "--fixed" in sys.argv:
        chunks.extend(chunk_by_tokens(tok, text, 256, 32))
        continue
    # two different ways to get headings, either via the mds or txt, the only txt i have is listenbrainz.
    pattern = r"(?m)^(?=GET /|POST /|\d+\.\d+)" if name.startswith("listenbrainz") else r"(?m)^(?=#)"
    for section in re.split(pattern, text):
        if not section.strip():
            continue
        if token_count(tok,section) <= 256: #fits within section
            chunks.append(section)
        else: #too ling
            title = section.strip().splitlines()[0][:100]
            for piece in chunk_by_tokens(tok, section, 200, 32):
                chunks.append(title+"\n"+piece)

    #insert each chunk into chroma
col = chromadb.EphemeralClient().get_or_create_collection("strategy_b", embedding_function=ef, metadata={"hnsw:space": "cosine"})
for i in range(0, len(chunks), 500):
    col.add(ids=[str(j) for j in range(i, min(i + 500, len(chunks)))], documents=chunks[i:i + 500])

#improvement: BM25 keyword search, with merged vector results
#only if the --hybrid mode is on, build the index
if "--hybrid" in sys.argv:
    #keyword searching, scores the chunk higher when it contains the words
    from rank_bm25 import BM25Okapi
    words = lambda t: re.findall(r"[a-z0-9_./-]+", t.lower())
    bm25 = BM25Okapi([words(c) for c in chunks])

hits = 0
#ask every question, if it matches with one of the top 3 chunks its a hit, adds 1 to hit.
for q in questions:
    #vecotr search, getting the 20 closest chunks (1st ranking)
    vector_ids = col.query(query_texts=[q["question"]], n_results=20)["ids"][0]
    #top best chunks that match the question
    top = [int(i) for i in vector_ids]
    #when hybrid mode is on, every chunk gets a score
    if "--hybrid" in sys.argv:
        scores = bm25.get_scores(words(q["question"]))
        #sort every chunk by keyword score, keep the top 20 of this search (2nd ranking)
        keyword_ids = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:20]
        fused = {}  
        #merging the two ranked lists, chunk that appears in both lists rises to the top and gets a better score, i realize that the 60 is from the guide, keeping a single list from being weighted better over the other.
        for ranking in (top, keyword_ids):
            for rank, cid in enumerate(ranking):
                fused[cid] = fused.get(cid, 0) + 1 / (60 + rank)

        #the new ranking sorted by their combined score
        top = sorted(fused, key=fused.get, reverse=True)
    #Looking at the top 3 chunks if any of them contains the answer, its a hit, otherwise, its a miss
    if any(norm(q["answer"]) in norm(chunks[c]) for c in top[:3]):
        hits += 1
    else:
        print("MISS:", q["question"])

#how many chunks there were and the longest one's token count
print(f"\n{len(chunks)} chunks, longest {max(token_count(tok, c) for c in chunks)} tokens")
#the hits divided by the number of questions, the percentage of correct matches
print(f"top-3 recall: {hits}/{len(questions)} = {hits / len(questions):.0%}")


