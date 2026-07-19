from docintel.vision_extract import _parse_json_response


def test_parses_plain_json():
    assert _parse_json_response('{"doc_type": "operator_manual"}') == {"doc_type": "operator_manual"}


def test_strips_json_markdown_fence():
    text = '```json\n{"doc_type": "operator_manual", "language": "en"}\n```'
    assert _parse_json_response(text) == {"doc_type": "operator_manual", "language": "en"}


def test_strips_bare_markdown_fence():
    text = '```\n{"model_name": "Aspen 610"}\n```'
    assert _parse_json_response(text) == {"model_name": "Aspen 610"}


def test_returns_none_on_invalid_json():
    assert _parse_json_response("not json at all") is None


def test_returns_none_on_non_dict_json():
    assert _parse_json_response("[1, 2, 3]") is None
