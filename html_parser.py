import asyncio
import logging
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup, Tag

logger = logging.getLogger(__name__)


def extract_value(tag):
    if tag is None:
        return None

    if tag.name == "meta":
        return tag.get("content")

    return tag.get_text(strip=True)


class HTMLParser:

    async def parse_html(self, html: str, url: str) -> dict:
        return await asyncio.to_thread(self._parse_html, html, url)

    def _parse_html(self, html: str, url: str) -> dict:
        result = {
            "url": url,
            "title": None,
            "text": "",
            "links": [],
            "metadata": {},
            "images": [],
            "headers": [],
            "tables": [],
            "lists": [],
            "warnings": [],
        }

        if not isinstance(html, str) or not html.strip():
            message = f"Пустой либо невалидный HTML: {url}"
            logger.warning(message)
            result["warnings"].append(message)
            return result

        try:
            soup = BeautifulSoup(html, "lxml")

        except Exception as exc:
            message = f"Не удалось извлечь HTML: {url}: {exc}"
            logger.warning(message)
            result["warnings"].append(message)
            return result

        extractors = {
            "metadata": (self.extract_metadata, (soup,)),
            "text": (self.extract_text, (soup,)),
            "links": (self.extract_links, (soup, url)),
            "images": (self.extract_images, (soup,)),
            "headers": (self.extract_headers, (soup,)),
            "tables": (self.extract_tables, (soup,)),
            "lists": (self.extract_lists, (soup,)),
        }

        for field, (extractor, args) in extractors.items():
            try:
                result[field] = extractor(*args)

            except Exception as exc:
                message = f"Не удалось извлечь {field}: {url}: {exc}"
                logger.warning(message)
                result["warnings"].append(message)

        result["title"] = result["metadata"].get("title")

        return result

    def extract_links(
        self,
        soup: BeautifulSoup,
        base_url: str,
        internal_only: bool = True,
    ) -> list[str]:
        links = []
        base_domain = urlparse(base_url).netloc

        for tag in soup.find_all("a", href=True):
            href = tag.get("href", "").strip()

            if not href or href.startswith("#"):
                continue

            try:
                absolute_url = urljoin(base_url, href)
                parsed_url = urlparse(absolute_url)

                if parsed_url.scheme not in ("http", "https"):
                    continue

                if internal_only and parsed_url.netloc != base_domain:
                    continue

                links.append(absolute_url)

            except ValueError as exc:
                logger.warning("Неверная ссылка %r: %s", href, exc)

        return list(dict.fromkeys(links))

    def extract_text(
        self,
        soup: BeautifulSoup,
        selector: str | None = None,
    ) -> str:
        if selector is None:
            return soup.get_text(separator=" ", strip=True)

        return " ".join(
            tag.get_text(separator=" ", strip=True)
            for tag in soup.select(selector)
        )

    def extract_metadata(self, soup: BeautifulSoup) -> dict:
        title = (
            soup.find("meta", attrs={"property": "og:title"})
            or soup.find("meta", attrs={"name": "og:title"})
            or soup.find("title")
        )

        description = (
            soup.find("meta", attrs={"property": "og:description"})
            or soup.find("meta", attrs={"name": "og:description"})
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
            images.append(
                {
                    "src": img.get("src"),
                    "alt": img.get("alt"),
                }
            )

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

            try:
                for row in table.find_all("tr"):
                    th = row.find_all("th")
                    td = row.find_all("td")

                    if th and not td:
                        headings.extend(
                            cell.get_text(separator=" ", strip=True)
                            for cell in th
                        )

                    elif th or td:
                        datasets.append(
                            [
                                cell.get_text(separator=" ", strip=True)
                                for cell in row.find_all(["th", "td"])
                            ]
                        )

            except Exception as exc:
                logger.warning("Не удалось извлечь таблицу: %s", exc)

            tables.append(
                {
                    "headers": headings,
                    "rows": datasets,
                }
            )

        return tables

    def _parse_list(self, list_tag: Tag) -> dict:
        items = []

        for li in list_tag.find_all("li", recursive=False):
            text = " ".join(
                node.strip()
                for node in li.find_all(string=True)
                if node.find_parent(["ul", "ol"]) is list_tag and node.strip()
            )

            nested_lists = [
                self._parse_list(nested)
                for nested in li.find_all(["ul", "ol"], recursive=False)
            ]

            items.append(
                {
                    "text": text,
                    "children": nested_lists,
                }
            )

        return {
            "type": list_tag.name,
            "items": items,
        }

    def extract_lists(self, soup: BeautifulSoup) -> list[dict]:
        lists = []

        for tag in soup.find_all(["ul", "ol"]):
            if tag.find_parent(["ul", "ol"]) is not None:
                continue

            try:
                lists.append(self._parse_list(tag))

            except Exception as exc:
                logger.warning("Не удалось извлечь список: %s", exc)

        return lists
