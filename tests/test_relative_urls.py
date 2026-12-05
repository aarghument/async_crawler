import pytest

from bs4 import BeautifulSoup


class TestRelativeURLs:
    @pytest.mark.parametrize(
        "href, expected",
        [
            (
                "/about",
                "https://example.com/about",
            ),
            (
                "products",
                "https://example.com/catalog/products",
            ),
            (
                "./products",
                "https://example.com/catalog/products",
            ),
            (
                "../contacts",
                "https://example.com/contacts",
            ),
            (
                "../../contacts",
                "https://example.com/contacts",
            ),
            (
                "//example.com/news",
                "https://example.com/news",
            ),
            (
                "?page=2",
                "https://example.com/catalog/?page=2",
            ),
            (
                "/products?id=123",
                "https://example.com/products?id=123",
            ),
            (
                "/about#section",
                "https://example.com/about#section",
            ),
            (
                "https://example.com/news",
                "https://example.com/news",
            ),
        ],
    )
    def test_relative_urls(self, parser, base_url, href, expected):
        soup = BeautifulSoup(
            f'<a href="{href}">Link</a>',
            "lxml",
        )

        assert parser.extract_links(soup, base_url) == [expected]
