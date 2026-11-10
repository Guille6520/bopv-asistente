import numpy as np

from bopv_assistant import retrieval_eval as r
from bopv_assistant.chunking import Chunk


def chunk(i, act):
    return Chunk(f"{act}#{i}", act, "t", "", "x", {})


def test_tokenizers_leave_basque_suffixes_alone_or_split_them_into_ngrams():
    assert r.plain_tokens("Epearen ÁLABA, 2026ko") == ["epearen", "alaba", "2026ko"]
    assert r.ngram_tokens("epearen") == ["epea", "pear", "eare", "aren"]
    assert r.ngram_tokens("da") == ["da"]                                 # una palabra corta se deja entera


def test_the_ngrams_of_two_declined_forms_share_most_of_their_pieces():
    assert len(set(r.ngram_tokens("epeak")) & set(r.ngram_tokens("epearen"))) >= 1   # «epea» en las dos


def test_fuse_rewards_documents_ranked_well_by_both_branches():
    first = np.array([[0, 1, 2, -1]])
    second = np.array([[1, 2, 0, -1]])
    assert r.fuse([first], 0, 3) == [0, 1, 2]                              # una sola rama: su orden
    assert r.fuse([first, second], 0, 3)[0] == 1                           # el fragmento 1 es de los dos primeros en ambas ramas y gana


def test_metrics_count_a_hit_when_any_chunk_of_the_right_document_is_in_the_top_k():
    chunks = [chunk(0, "A"), chunk(1, "B"), chunk(2, "B"), chunk(3, "C")]
    ranking = np.array([[3, 0, 1, 2], [0, 3, 1, 2]])                       # consulta 0 -> B queda en el puesto 3; consulta 1 -> C en el 2
    result = r.metrics([ranking], chunks, ["B", "C"])
    assert result["recall@1"] == 0.0 and result["recall@5"] == 1.0
    assert abs(result["mrr@10"] - (1 / 3 + 1 / 2) / 2) < 1e-9
