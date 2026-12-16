from eval.citations import check_citations

OBSERVATIONS = [
    '<fragment source="[[Транзакція та ACID#Ключові положення]]" path="x.md" distance="0.2">\n'
    "текст\n</fragment>"
]


def test_valid_citations_are_grounded():
    answer = "Так [[Транзакція та ACID#Ключові положення]] і [[Транзакція та ACID]]."
    result = check_citations(answer, OBSERVATIONS)
    assert result["grounded"] and result["valid"] == 2


def test_invented_or_missing_citation_is_not_grounded():
    invented = check_citations("Так [[Вигадана нотатка#Розділ]].", OBSERVATIONS)
    assert not invented["grounded"] and invented["invalid"] == ["Вигадана нотатка#Розділ"]
    assert not check_citations("Відповідь без посилань.", OBSERVATIONS)["grounded"]