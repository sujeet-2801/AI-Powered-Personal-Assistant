from __future__ import annotations

import webbrowser


class WebCommands:
    def search(self, command: str) -> str:
        query = command.split(maxsplit=1)[1].strip() if " " in command else ""
        if not query:
            return "What would you like to search for?"
        webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")
        return f"Searching Google for {query}."

    def open_website(self, command: str) -> str:
        site = command.replace("open website", "", 1).strip()
        if not site:
            return "Which website should I open?"
        if not site.startswith("http"):
            site = "https://" + site
        webbrowser.open(site)
        return f"Opening {site}."
