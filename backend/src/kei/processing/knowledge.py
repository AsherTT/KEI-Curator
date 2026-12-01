"""Extract quotable ranges from the existing text and PDF release formats."""

import json
import re
import unicodedata
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, FiniteFloat, NonNegativeInt, PositiveInt

from kei.contracts.knowledge import CitationLocation

INDEXER_VERSION = "document-keywords-1"
EXCERPT_CHARS = 1200
OVERLAP_CHARS = 160
PARAGRAPH_BREAK = re.compile(r"(?:\r?\n[^\S\r\n]*){2,}")
NO_NUL = re.compile(r"[^\x00]+")


@dataclass(frozen=True)
class Fragment:
    location: CitationLocation
    excerpt: str


class PdfLocator(BaseModel):
    page: PositiveInt
    bbox: tuple[FiniteFloat, FiniteFloat, FiniteFloat, FiniteFloat]
    charspan: tuple[NonNegativeInt, NonNegativeInt]


class PdfBlock(BaseModel):
    ref: str
    locations: list[PdfLocator]


class PdfSourceMap(BaseModel):
    schema_version: Literal["m3-pdf-source-map-1"]
    items: list[PdfBlock]


class DoclingText(BaseModel):
    self_ref: str
    text: str


class DoclingDocument(BaseModel):
    texts: list[DoclingText]


def normalize(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def grams(value: str, sizes: tuple[int, ...] = (1, 2, 3)) -> set[str]:
    return {
        value[start : start + size]
        for size in sizes
        for start in range(len(value) - size + 1)
    }


def _fragments(
    source: str, start: int, end: int, anchor: CitationLocation
) -> Iterator[Fragment]:
    for span in NO_NUL.finditer(source, start, end):
        for offset in range(span.start(), span.end(), EXCERPT_CHARS - OVERLAP_CHARS):
            stop = min(offset + EXCERPT_CHARS, span.end())
            excerpt = source[offset:stop]
            if excerpt.strip():
                yield Fragment(
                    anchor.model_copy(update={"char_start": offset, "char_end": stop}),
                    excerpt,
                )
            if stop == span.end():
                break


def text_fragments(path: Path) -> Iterator[Fragment]:
    paragraphs = (
        part
        for part in PARAGRAPH_BREAK.split(path.read_text(encoding="utf-8-sig"))
        if part.strip()
    )
    for number, value in enumerate(paragraphs, start=1):
        anchor = CitationLocation(paragraph=number, char_start=0, char_end=len(value))
        yield from _fragments(value, 0, len(value), anchor)


def pdf_fragments(path: Path) -> Iterator[Fragment]:
    with zipfile.ZipFile(path) as archive:
        native = DoclingDocument.model_validate(
            json.loads(archive.read("artifacts/docling-document.json"))
        )
        mapping = PdfSourceMap.model_validate(
            json.loads(archive.read("artifacts/source-map.json"))
        )
    texts = {item.self_ref: item.text for item in native.texts}
    for number, block in enumerate(mapping.items, start=1):
        value = texts.get(block.ref)
        if not value:
            continue
        for locator in block.locations:
            start, end = locator.charspan
            if not 0 <= start < end <= len(value):
                continue
            anchor = CitationLocation(
                text_ref=block.ref,
                page=locator.page,
                block=number,
                bbox=locator.bbox,
                char_start=start,
                char_end=end,
            )
            yield from _fragments(value, start, end, anchor)
