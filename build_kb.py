#the winner of my chunking run now is going to be implemented as my semantic memory
import sys
sys.path.insert(0, "memory_examples")
from ch07_07_chunking_experiment import load_model_tokenizer, token_count, chunk_by_tokens, load_docs
import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

#each chunk contains at most 256 tokens
CHUNK_TOKENS = 256
#chuncks share 32 tokens of overlap
OVERLAP = 32
#for converting the text into vectors
EMBED_MODEL = "all-MiniLM-L6-v2"
 
ef = DefaultEmbeddingFunction()
tok = load_model_tokenizer(ef)
#save database file to the memory folder
client = chromadb.PersistentClient(path="./memory")      
 
# start clean and remove old chunks so theres no mixing
if "semantic" in [c.name for c in client.list_collections()]:
    client.delete_collection("semantic")
#creating the semantic database memory collection
semantic = client.create_collection("semantic", embedding_function=ef, metadata={"hnsw:space": "cosine", "embedding_model": EMBED_MODEL})

 
ids = [] # chunk id's
texts = [] #actual text in a chunk
metas = [] #metadeta for each chunk
#get the chunks from the documents fore each document
for name, text in load_docs("kb_text").items():
    #for each chunk get, the id, text and metadeta
    #chunking based on variables (256 tk chunks and 32 overlap)
    for i, chunk in enumerate(chunk_by_tokens(tok, text, CHUNK_TOKENS, OVERLAP)):
        ids.append(f"{name}-{i}")
        texts.append(chunk)
        #dictionary so we can understand what the chunk is, so the agent can use it
        metas.append({"source": name, "chunk": i, "embed_model": EMBED_MODEL}) 


#looping through every chunk and making sure that the largest is no more than 256
assert max(token_count(tok, t) for t in texts) <= CHUNK_TOKENS, "a chunk is over the model limit"


#adding chunks to the database
for start in range(0, len(ids), 500):                    # add in waves of 500
    semantic.add(ids=ids[start:start + 500], documents=texts[start:start + 500], metadatas=metas[start:start + 500])

#prints the number of records and loops through all metadata dictionaries and gets the file name through source (what we did in the first for loop)
print(f"semantic: {semantic.count()} chunks from {len(set(m['source'] for m in metas))} files")


#the file takes the files, chunks them into 256 token chinks with 32 overlap, embeds them into the vector database
