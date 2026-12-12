warning: in the working copy of 'src/research_agent/content.py', LF will be replaced by CRLF the next time Git touches it
[1mdiff --git a/src/research_agent/content.py b/src/research_agent/content.py[m
[1mindex 53ad0e7..4088f97 100644[m
[1m--- a/src/research_agent/content.py[m
[1m+++ b/src/research_agent/content.py[m
[36m@@ -10,8 +10,6 @@[m [mDEFAULT_HEADERS = {[m
         "(https://github.com/Virat023/ai-autonomous-research-agent)"[m
     ),[m
 }[m
[31m-[m
[31m-[m
 def extract_page_text(url: str) -> str:[m
     """Download a web page and return its readable text."""[m
     timeout = load_settings().page_fetch_timeout_seconds[m
[36m@@ -24,7 +22,10 @@[m [mdef extract_page_text(url: str) -> str:[m
     response.raise_for_status()[m
 [m
     soup = BeautifulSoup(response.text, "html.parser")[m
[31m-    for element in soup(["script", "style", "nav", "footer", "header", "noscript"]):[m
[32m+[m[32m    for element in soup([m
[32m+[m[32m        ["script", "style", "nav", "footer", "header", "noscript", "aside", "form"][m
[32m+[m[32m    ):[m
         element.decompose()[m
 [m
[31m-    return soup.get_text(" ", strip=True)[m
[32m+[m[32m    target = soup.find("main") or soup.find("article") or soup[m
[32m+[m[32m    return target.get_text(" ", strip=True)[m
\ No newline at end of file[m
