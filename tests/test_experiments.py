from experiments import questions


def test_tables_in_the_docs_match_the_code():
    page = questions.PAGE.read_text(encoding="utf-8")
    assert questions.fill(page) == page, "run: python experiments/questions.py --write"


def test_picture_in_the_docs_matches_the_code():
    assert questions.PICTURE.read_text(encoding="utf-8") == questions.draw_places()
