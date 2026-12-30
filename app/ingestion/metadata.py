
def source_label(metadata: dict) -> str:
    """Generate readable source references for retrieved documents."""

    source = metadata.get("source", "unknown")

    section = metadata.get("section")
    if section:
        return f"{source} — {section}"

    page = metadata.get("page")
    if isinstance(page, int):
        return f"{source} — Page {page + 1}"

    row = metadata.get("row")
    if isinstance(row, int):
        return f"{source} — Row {row}"

    return source
