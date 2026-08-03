from src.chunking import ChunkingStrategyComparator, HeadingChunker
import os

text = ''
for f in os.listdir('data/k3_university'):
    if f.endswith('.md'):
        with open(os.path.join('data/k3_university', f), encoding='utf-8') as file:
            text += file.read() + '\n'

res = ChunkingStrategyComparator().compare(text, chunk_size=200)
for k, v in res.items():
    print(f"{k}: count={v['count']}, avg_length={v['avg_length']:.2f}")

hc = HeadingChunker(max_chunk_size=1000).chunk(text)
print(f"HeadingChunker: count={len(hc)}, avg_length={sum(len(c) for c in hc)/len(hc):.2f}")
