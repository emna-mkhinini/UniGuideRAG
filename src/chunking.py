from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)


def create_chunks(pages, chunk_size=800,
                  chunk_overlap=150):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len
    )

    chunks = []

    for page in pages:

        texts = splitter.split_text(page["text"])

        for i, text in enumerate(texts):

            chunks.append({
                "chunk_id": len(chunks) + 1,
                "source": page["source"],
                "page": page["page"],
                "chunk_index": i + 1,
                "text": text
            })

    return chunks