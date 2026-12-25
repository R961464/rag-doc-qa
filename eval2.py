import chunk

for item in questions:
    q_vec = model.encode([item["q"]], normalize_embeddings=True)[0]
    scores = vecs @ q_vec
    order = np.argsort(-scores)[:3]
    top_src = [chunks[i]["source"] for i in order]

    if item["source"] == "":
        continue

    if top_src[0] == item["source"]:
        hit1 += 1
    if item["source"] in top_src :
        hit3 += 1