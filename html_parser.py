from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup, Tag


def extract_value(tag):
    if tag is None:
        return None

    if tag.name == "meta":
        return tag.get("content")

    return tag.get_text(strip=True)


class HTMLParser:
    async def parse_html(self, html: str, url: str) -> dict:
        soup = BeautifulSoup(html, "lxml")
        metadata = self.extract_metadata(soup)

        return {
            "url": url,
            "title": metadata.get("title"),
            "text": self.extract_text(soup),
            "links": self.extract_links(soup, url),
            "metadata": metadata,
        }

    def extract_links(
        self, soup: BeautifulSoup, base_url: str, internal_only: bool = True
    ) -> list[str]:
        links = []
        base_domain = urlparse(base_url).netloc

        for tag in soup.find_all("a", href=True):
            href = tag.get("href", "").strip()

            if not href or href.startswith("#"):
                continue

            absolute_url = urljoin(base_url, href)
            parsed_url = urlparse(absolute_url)

            if parsed_url.scheme not in ("http", "https"):
                continue

            if internal_only and parsed_url.netloc != base_domain:
                continue

            links.append(absolute_url)

        return list(dict.fromkeys(links))

    def extract_text(
        self, soup: BeautifulSoup, selector: str | None = None
    ) -> str:
        if selector is None:
            return soup.get_text(separator=" ", strip=True)
        return " ".join(
            tag.get_text(separator=" ", strip=True)
            for tag in soup.select(selector)
        )

    def extract_metadata(self, soup: BeautifulSoup) -> dict:
        title = soup.find("meta", attrs={"property": "og:title"}) or soup.find(
            "title"
        )
        description = (
            soup.find("meta", attrs={"name": "og:description"})
            or soup.find("meta", attrs={"property": "description"})
            or soup.find("meta", attrs={"name": "description"})
        )
        keywords = (
            soup.find("meta", attrs={"name": "og:keywords"})
            or soup.find("meta", attrs={"property": "og:keywords"})
            or soup.find("meta", attrs={"name": "keywords"})
        )

        return {
            "title": extract_value(title),
            "description": extract_value(description),
            "keywords": extract_value(keywords),
        }

    def extract_images(self, soup: BeautifulSoup) -> list[dict]:
        images = []
        for img in soup.find_all("img", src=True):
            images.append({"src": img.get("src"), "alt": img.get("alt")})

        return images

    def extract_headers(self, soup: BeautifulSoup) -> list[dict]:
        headers = []

        for tag in soup.find_all(["h1", "h2", "h3"]):
            headers.append(
                {
                    "tag": tag.name,
                    "text": tag.get_text(separator=" ", strip=True),
                }
            )

        return headers

    def extract_tables(self, soup: BeautifulSoup) -> list[dict]:
        tables = []

        for table in soup.find_all("table"):
            headings = []
            datasets = []

            for row in table.find_all("tr"):
                th = row.find_all("th")
                td = row.find_all("td")

                if th and not td:
                    headings.extend(
                        cell.get_text(separator=" ", strip=True) for cell in th
                    )
                elif th or td:
                    datasets.append(
                        [
                            cell.get_text(separator=" ", strip=True)
                            for cell in row.find_all(["th", "td"])
                        ]
                    )

            tables.append({"headers": headings, "rows": datasets})

        return tables

    def _parse_list(self, list_tag: Tag):
        items = []
        for li in list_tag.find_all('li', recursive=False):
            text = ' '.join(
                node.strip()
                for node in li.find_all(string=True)
                if node.find_parent(['ul', 'ol']) is list_tag
                and node.strip()
            )

            nested_lists = [
                self._parse_list(nested)
                for nested in li.find_all(
                    ['ul', 'ol'], recursive=False
                )
            ]

            items.append({
                'text': text,
                'children': nested_lists
            })

        return {
            'type': list_tag.name,
            'items': items
        }

    def extract_lists(self, soup: BeautifulSoup) -> list[dict]:
        return [
            self._parse_list(tag)
            for tag in soup.find_all(['ul', 'ol'])
            if tag.find_parent(['ul', 'ol']) is None
        ]
