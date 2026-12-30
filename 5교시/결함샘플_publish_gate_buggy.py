"""5교시 PR 코드 리뷰 훈련용 의도적 결함 샘플 (Harbor Publish Gate)."""



def check_public_leak_buggy(doc_text: str | None, internal_keywords: list[str]) -> list[str]:
    if not doc_text:
        return []

    keywords = tuple(dict.fromkeys(internal_keywords))
    leaked = []
    leaked_set = set()

    for line in doc_text.splitlines():
        for keyword in keywords:
            if keyword in line and keyword not in leaked_set:
                leaked.append(keyword)
                leaked_set.add(keyword)
    return leaked
