import requests
from collections import deque
from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from crawler.models import Domain, Page, Insight
from playwright.sync_api import sync_playwright
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

nltk.download("punkt")
nltk.download("stopwords")

class Command(BaseCommand):
    help = "Crawl a domain and extract SEO insights"

    def add_arguments(self, parser):
        parser.add_argument("domain", type=str)

    def handle(self, *args, **options):
        domain_name = options["domain"]
        domain, _ = Domain.objects.get_or_create(domain_name=domain_name)

        visited = set()
        queue = deque([f"https://{domain_name}"])

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            while queue:
                url = queue.popleft()
                if url in visited:
                    continue
                visited.add(url)

                try:
                    page.goto(url, timeout=60000)
                    html = page.content()
                    soup = BeautifulSoup(html, "html.parser")

                    status_code = page.response().status
                    page_obj = Page.objects.create(domain=domain, url=url, status_code=status_code)

                    # Extract SEO data
                    title = soup.title.string if soup.title else None
                    meta_desc = soup.find("meta", attrs={"name": "description"})
                    meta_desc = meta_desc["content"] if meta_desc else None

                    h1 = [tag.get_text() for tag in soup.find_all("h1")]
                    h2 = [tag.get_text() for tag in soup.find_all("h2")]
                    h3 = [tag.get_text() for tag in soup.find_all("h3")]
                    p_count = len(soup.find_all("p"))
                    image_count = len(soup.find_all("img"))

                    internal_links, external_links = 0, 0
                    for a in soup.find_all("a", href=True):
                        if domain_name in a["href"]:
                            internal_links += 1
                            queue.append(a["href"])
                        else:
                            external_links += 1

                    # Keyword extraction
                    text = soup.get_text()
                    words = word_tokenize(text.lower())
                    words = [w for w in words if w.isalpha() and w not in stopwords.words("english")]
                    total = len(words)
                    freq = {}
                    for w in words:
                        freq[w] = freq.get(w, 0) + 1
                    keywords = [{"keyword": k, "density": (v / total) * 100} for k, v in sorted(freq.items(), key=lambda x: x[1], reverse=True)[:10]]

                    Insight.objects.create(
                        page=page_obj,
                        title=title,
                        meta_description=meta_desc,
                        h1=h1,
                        h2=h2,
                        h3=h3,
                        p_count=p_count,
                        image_count=image_count,
                        internal_links=internal_links,
                        external_links=external_links,
                        keywords=keywords,
                    )

                    self.stdout.write(self.style.SUCCESS(f"Crawled {url}"))

                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"Failed {url}: {e}"))

            browser.close()
