from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup


def extract_value(tag):
    if tag is None:
        return None

    if tag.name == 'meta':
        return tag.get('content')

    return tag.get_text(strip=True)


class HTMLParser:
    async def parse_html(self, html: str, url: str) -> dict:
        soup = BeautifulSoup(html, 'html.parser')
        metadata = self.extract_metadata(soup)

        return {
            'url': url,
            'title': metadata.get('title'),
            'text': self.extract_text(soup),
            'links': self.extract_links(soup, url),
            'metadata': metadata
        }

    def extract_links(
        self,
        soup: BeautifulSoup,
        base_url: str,
        internal_only: bool = True
    ) -> list[str]:
        links = []
        base_domain = urlparse(base_url).netloc

        for tag in soup.find_all('a', href=True):
            href = tag.get('href', '').strip()

            if not href or href.startswith('#'):
                continue

            absolute_url = urljoin(base_url, href)
            parsed_url = urlparse(absolute_url)

            if parsed_url.scheme not in ('http', 'https'):
                continue

            if internal_only and parsed_url.netloc != base_domain:
                continue

            links.append(absolute_url)

        return list(dict.fromkeys(links))


    def extract_text(self, soup: BeautifulSoup, selector: str | None = None) -> str:
        if selector is None:
            return soup.get_text(separator=' ', strip=True)
        return " ".join(
            tag.get_text(separator=' ', strip=True)
            for tag in soup.select(selector)
        )

    def extract_metadata(self, soup: BeautifulSoup) -> dict:
        title = (
                soup.find('meta', attrs={'property': 'og:title'})
                or soup.find('title')
        )
        description = (
                soup.find('meta', attrs={'name': 'og:description'})
                or soup.find('meta', attrs={'property': 'description'})
                or soup.find('meta', attrs={'name': 'description'})
        )
        keywords = (
            soup.find('meta', attrs={'name': 'og:keywords'})
            or soup.find('meta', attrs={'property': 'og:keywords'})
            or soup.find('meta', attrs={'name': 'keywords'})
        )

        return {
            'title': extract_value(title),
            'description': extract_value(description),
            'keywords': extract_value(keywords),
        }
