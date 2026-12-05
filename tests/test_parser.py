import logging

import pytest


class TestParserErrors:

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "method, field, default",
        [
            ("extract_links", "links", []),
            ("extract_images", "images", []),
            ("extract_headers", "headers", []),
            ("extract_tables", "tables", []),
            ("extract_lists", "lists", []),
            ("extract_text", "text", ""),
            ("extract_metadata", "metadata", {}),
        ],
    )
    async def test_partial_results(
        self,
        parser,
        valid_html,
        base_url,
        monkeypatch,
        caplog,
        method,
        field,
        default,
    ):
        def raise_error(*args, **kwargs):
            raise ValueError("Test parsing error")

        monkeypatch.setattr(parser, method, raise_error)

        with caplog.at_level(logging.WARNING):
            result = await parser.parse_html(valid_html, base_url)

        assert result["url"] == base_url
        assert result[field] == default
        assert result["warnings"]

        assert f"Не удалось извлечь {field}" in caplog.text
        assert "Test parsing error" in caplog.text

        if field != "metadata":
            assert result["title"] == "Example Page"

        if field != "text":
            assert "Hello world" in result["text"]

        if field != "links":
            assert len(result["links"]) == 2

    @pytest.mark.asyncio
    async def test_parser_exception(
        self,
        parser,
        valid_html,
        base_url,
        monkeypatch,
        caplog,
    ):
        def raise_error(*args, **kwargs):
            raise ValueError("Invalid HTML")

        monkeypatch.setattr(
            "html_parser.BeautifulSoup",
            raise_error,
        )

        with caplog.at_level(logging.WARNING):
            result = await parser.parse_html(valid_html, base_url)

        assert result["url"] == base_url
        assert result["title"] is None
        assert result["text"] == ""
        assert result["links"] == []
        assert result["warnings"]

        assert "Не удалось извлечь HTML" in caplog.text