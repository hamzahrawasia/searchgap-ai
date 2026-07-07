from app.providers.beautifulsoup_crawler import extract_page_content


def test_extract_page_content_headings_and_paragraphs() -> None:
    html = """
    <html>
      <head><title>Test Page</title></head>
      <body>
        <h1>Main Title</h1>
        <p>This is a long enough paragraph for extraction testing.</p>
        <h2>Subheading</h2>
        <p>Another paragraph with sufficient length for the crawler.</p>
        <script>ignore me</script>
      </body>
    </html>
    """
    page = extract_page_content(html, url="https://example.com")
    assert page.title == "Test Page"
    assert "Main Title" in page.headings
    assert "Subheading" in page.headings
    assert len(page.paragraphs) == 2
    assert page.word_count > 0
    assert page.error is None
