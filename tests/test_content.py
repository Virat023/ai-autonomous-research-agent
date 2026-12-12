from research_agent import content


def test_extract_page_text_removes_non_content_sections(monkeypatch):
    class FakeResponse:
        text = """
        <html>
            <header>Site header</header>
            <main><h1>Research result</h1><p>Useful information.</p></main>
            <script>ignore this</script>
            <footer>Site footer</footer>
        </html>
        """

        def raise_for_status(self):
            pass

    def fake_get(url, timeout, follow_redirects, headers):
        assert url == "https://example.com"
        assert timeout == 10.0
        assert follow_redirects is True
        assert "User-Agent" in headers
        return FakeResponse()

    monkeypatch.setattr(content.httpx, "get", fake_get)

    text = content.extract_page_text("https://example.com")

    assert text == "Research result Useful information."


def test_extract_page_text_prefers_article_paragraphs_over_banners(monkeypatch):
    class FakeResponse:
        text = """
        <html>
            <body>
                <div class="banner">Skip to main content. Official government website.</div>
                <article>
                    <h1>Quantum Computing</h1>
                    <p>Quantum computing uses quantum mechanical phenomena such as superposition and entanglement to perform calculations.</p>
                    <p>Unlike classical bits, qubits can represent multiple states at once and enable specialized algorithms.</p>
                </article>
            </body>
        </html>
        """

        def raise_for_status(self):
            pass

    monkeypatch.setattr(content.httpx, "get", lambda *args, **kwargs: FakeResponse())

    text = content.extract_page_text("https://example.com/quantum")

    assert "Skip to main content" not in text
    assert text.startswith("Quantum Computing Quantum computing uses quantum mechanical phenomena")
