import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time


headers = {
    "User-Agent": "Mozilla/5.0"
}


def get_selenium_content(url):
    try:
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")

        driver = webdriver.Chrome(ChromeDriverManager().install(), options=options)
        driver.get(url)
        time.sleep(3)

        html = driver.page_source
        driver.quit()

        return html
    except Exception as e:
        print(f"Selenium failed for {url}: {e}")
        return ""


def extract_text(html):
    soup = BeautifulSoup(html, "html.parser")

    texts = []
    for tag in soup.find_all(["p", "li", "h1", "h2", "h3"]):
        txt = tag.get_text(strip=True)
        if txt:
            texts.append(txt)

    return "\n".join(texts)


def crawl_website(base_url, max_depth=2):
    visited = set()
    results = []

    def crawl(url, depth):
        if depth > max_depth or url in visited:
            return

        print(f"🌐 Crawling: {url}")
        visited.add(url)

        try:
            response = requests.get(url, headers=headers, timeout=10)
            html = response.text
        except Exception:
            html = ""

        content = extract_text(html)

       
        if len(content) < 100:
            print("⚠️ Using Selenium fallback...")
            html = get_selenium_content(url)
            content = extract_text(html)

        print(f"Content length: {len(content)}")

        if len(content.strip()) > 50:
            results.append({
                "url": url,
                "content": content
            })

        soup = BeautifulSoup(html, "html.parser")

        for link in soup.find_all("a", href=True):
            href = link["href"]

            if href.startswith("/"):
                href = urljoin(base_url, href)

            if base_url in href:
                crawl(href, depth + 1)

    crawl(base_url, 0)

    return results