import json
import re
from pathlib import Path
import argparse


def split_sentences(text: str):
    # Simple sentence splitter: split on end punctuation followed by space
    # Keeps abbreviations imperfectly but works well for short content.
    sentences = re.split(r'(?<=[\.!?])\s+', text.strip())
    return [s.strip() for s in sentences if s.strip()]


def rechunk_item(item: dict, max_chars: int):
    text = item.get('contenu', '')
    sentences = split_sentences(text)
    if not sentences:
        return [item]

    chunks = []
    current = []
    for s in sentences:
        if not current:
            current.append(s)
            continue
        # if adding sentence stays within limit, append, else flush
        if len(' '.join(current)) + 1 + len(s) <= max_chars:
            current.append(s)
        else:
            chunks.append(' '.join(current))
            current = [s]
    if current:
        chunks.append(' '.join(current))

    if len(chunks) == 1:
        return [item]

    new_items = []
    total = len(chunks)
    for i, chunk in enumerate(chunks, start=1):
        new_id = f"{item.get('id')}_chunk{i}"
        new_name = f"{item.get('nom')} (part {i}/{total})"
        new_item = {
            'id': new_id,
            'source_id': item.get('id'),
            'categorie': item.get('categorie'),
            'nom': new_name,
            'langue': item.get('langue'),
            'source_url': item.get('source_url'),
            'contenu': chunk,
        }
        new_items.append(new_item)
    return new_items


def rechunk_file(input_path: Path, output_path: Path, max_chars: int):
    data = json.loads(input_path.read_text(encoding='utf-8'))
    out = []
    for item in data:
        new_items = rechunk_item(item, max_chars=max_chars)
        out.extend(new_items)

    output_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')

    # Print brief stats
    orig = len(data)
    new = len(out)
    lens = [len(i.get('contenu','')) for i in out]
    avg = sum(lens) / len(lens) if lens else 0
    print(f"Orig items: {orig}, new chunks: {new}, avg chars/chunk: {int(avg)}")


def main():
    p = argparse.ArgumentParser(description='Re-chunk JSON content into shorter pieces')
    p.add_argument('--input', '-i', default='rag/royal_mansour_data_clean.json')
    p.add_argument('--output', '-o', default='rag/royal_mansour_data_rechunked.json')
    p.add_argument('--max-chars', '-m', type=int, default=600,
                   help='Maximum characters per chunk (approx)')
    args = p.parse_args()

    inp = Path(args.input)
    out = Path(args.output)
    if not inp.exists():
        print(f"Input file not found: {inp}")
        return
    rechunk_file(inp, out, args.max_chars)
    print(f"Wrote re-chunked file to: {out}")


if __name__ == '__main__':
    main()
