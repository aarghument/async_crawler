import logging

import pytest


class TestHTMLParser:

    @pytest.mark.asyncio
    async def test_valid_html(self, parser, valid_html, base_url):
        result = await parser.parse_html(valid_html, base_url)

        assert result["url"] == base_url
        assert result["title"] == "Example Page"
        assert "Hello world" in result["text"]

        assert result["metadata"] == {
            "title": "Example Page",
            "description": "Example description",
            "keywords": "python, html",
        }

        assert result["links"] == [
            "https://example.com/about",
            "https://example.com/catalog/products",
        ]

        assert result["headers"] == [
            {"tag": "h1", "text": "Main title"},
            {"tag": "h2", "text": "Subtitle"},
        ]

        assert result["images"] == [
            {"src": "/logo.png", "alt": "Logo"},
        ]

        assert result["warnings"] == []

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "html, expected_text",
        [
            ("<div><p>Hello world", "Hello world"),
            ("<html><body><h1>Title", "Title"),
            ("<ul><li>Python<li>Java", "Python Java"),
            ("<div><span>Content</div>", "Content"),
        ],
    )
    async def test_broken_html(
        self, parser, base_url, html, expected_text
    ):
        result = await parser.parse_html(html, base_url)

        assert result["url"] == base_url
        assert expected_text in result["text"]

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "html",
        ["", " ", "\n", None, 123, []],
    )
    async def test_invalid_html(
        self, parser, base_url, html, caplog
    ):
        with caplog.at_level(logging.WARNING):
            result = await parser.parse_html(html, base_url)

        assert result["url"] == base_url
        assert result["title"] is None
        assert result["text"] == ""
        assert result["links"] == []
        assert result["images"] == []
        assert result["warnings"]

        assert "Пустой либо невалидный HTML" in caplog.text