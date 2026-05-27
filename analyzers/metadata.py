"""元数据提取与分析"""


def extract_metadata(book_data: dict) -> dict:
    """从解析后的书籍数据中提取元数据"""
    return {
        "title": book_data.get("title", "Unknown"),
        "author": book_data.get("author", "Unknown"),
        "language": book_data.get("language", "Unknown"),
        "page_count": book_data.get("page_count", 0),
        "chapters": book_data.get("chapters", []),
    }
