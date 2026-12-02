class CountryNotFoundError(Exception):
    def __init__(self, identifier: str, suggestions: list[str] | None = None):
        self.identifier = identifier
        self.suggestions = suggestions or []
        super().__init__(f"Country not found: {identifier}")
