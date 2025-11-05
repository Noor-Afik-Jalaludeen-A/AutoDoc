from __future__ import annotations

from typing import Iterable, List

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer  # type: ignore


_vectorizer = HashingVectorizer(n_features=4096, alternate_sign=False, norm="l2")


def embed_texts(texts: Iterable[str]) -> List[List[float]]:
    matrix = _vectorizer.transform(list(texts))  # sparse CSR
    dense = matrix.toarray().astype("float32")
    return dense.tolist()


