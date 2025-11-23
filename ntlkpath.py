from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

descriptions = [
    "copy a file",
    "delete a file",
    "move a file",
]
commands = ["copy", "delete", "move"]

desc_embeddings = model.encode(descriptions)

def find_command(user_input):
    user_embedding = model.encode([user_input])
    similarities = cosine_similarity(user_embedding, desc_embeddings)
    best_match = np.argmax(similarities)
    return commands[best_match]

print(find_command("I need to duplicate my document"))  # "copy"
