import pytest

from bs4 import BeautifulSoup


class TestExtractLinks:

    @pytest.mark.parametrize(
        "href, expected",
        [
            (
                "https://example.com/about",
                ["https://example.com/about"],
            ),
            (
                "http://example.com/about",
                ["http://example.com/about"],
            ),
            ("https://google.com", []),
            ("mailto:test@example.com", []),
            ("javascript:void(0)", []),
            ("tel:+123456789", []),
            ("ftp://example.com/file", []),
            ("#section", []),
            ("#", []),
            ("", []),
            (" ", []),
        ],
    )
    def test_extract_links(self, parser, base_url, href, expected):
        soup = BeautifulSoup(
            f'<a href="{href}">Link</a>',
            "lxml",
        )

        assert parser.extract_links(soup, base_url) == expected

    @pytest.mark.parametrize(
        "internal_only, expected",
        [
            (
                True,
                ["https://example.com/about"],
            ),
            (
                False,
                [
                    "https://example.com/about",
                    "https://google.com",
                ],
            ),
        ],
    )
    def test_external_links(self, parser, base_url, internal_only, expected):
        html = """
        <a href="/about">About</a>
        <a href="https://google.com">Google</a>
        """

        soup = BeautifulSoup(html, "lxml")

        assert (
            parser.extract_links(soup, base_url, internal_only=internal_only)
            == expected
        )

    def test_duplicate_links(self, parser, base_url):
        html = """
        <a href="/about">About</a>
        <a href="/about">About again</a>
        <a href="https://example.com/about">About</a>
        """

        soup = BeautifulSoup(html, "lxml")

        assert parser.extract_links(soup, base_url) == [
            "https://example.com/about"
        ]

    def test_no_links(self, parser, base_url):
        soup = BeautifulSoup("<p>No links</p>", "lxml")

        assert parser.extract_links(soup, base_url) == []

    def test_missing_href(self, parser, base_url):
        soup = BeautifulSoup("<a>Link</a>", "lxml")

        assert parser.extract_links(soup, base_url) == []
