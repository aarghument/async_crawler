import pytest

from html_parser import HTMLParser


@pytest.fixture
def parser():
    return HTMLParser()


@pytest.fixture
def base_url():
    return "https://example.com/catalog/"


@pytest.fixture
def valid_html():
    return """
    <!DOCTYPE html>
    <html>
        <head>
            <title>Example Page</title>
            <meta name="description" content="Example description">
            <meta name="keywords" content="python, html">
        </head>
        <body>
            <h1>Main title</h1>
            <h2>Subtitle</h2>
            <p>Hello world</p>
            <a href="/about">About</a>
            <a href="products">Products</a>
            <img src="/logo.png" alt="Logo">
        </body>
    </html>
    """
