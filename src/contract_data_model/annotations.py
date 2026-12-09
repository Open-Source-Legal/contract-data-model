"""Annotations, the positions they cover, and the relationships between them."""

from typing import Any, Literal, Optional, Union

from typing_extensions import NotRequired, TypedDict


class BoundingBoxPythonType(TypedDict):
    """
    Bounding box for pdf box on a pdf page
    """

    top: int | float
    bottom: int | float
    left: int | float
    right: int | float


class TokenIdPythonType(TypedDict):
    """
    Reference to a token (text or image) within the PAWLs data structure.
    Used in annotations to reference specific tokens on a page.

    Since images are now stored as tokens with is_image=True in the unified
    tokens[] array, both text and image tokens are referenced using this
    same type.
    """

    pageIndex: int
    tokenIndex: int


class OpenContractsSinglePageAnnotationType(TypedDict):
    """
    This is the data shape for our actual annotations on a given page of a pdf.
    In practice, annotations are always assumed to be multi-page, and this means
    our annotation jsons are stored as a dict map of page #s to the annotation data:

    Dict[int, OpenContractsSinglePageAnnotationType]

    The tokensJsons array can reference both text tokens and image tokens,
    as images are now stored in the unified tokens[] array with is_image=True.
    """

    bounds: BoundingBoxPythonType
    tokensJsons: list[TokenIdPythonType]
    rawText: str


class CompactPageAnnotationType(TypedDict):
    """
    Compact v2 per-page annotation data. Replaces
    :class:`OpenContractsSinglePageAnnotationType` in the v2 format.

    - ``b``: Bounds as ``[top, left, right, bottom]`` array.
    - ``t``: Token indices as range-encoded string (e.g. ``"35-37,40"``).
    """

    b: list[float | int]
    t: str


class CompactAnnotationJsonType(TypedDict):
    """
    Compact v2 multipage annotation JSON.

    Stored in ``Annotation.json`` when the compact format is used.
    Detected by ``"v": 2`` marker.
    """

    v: Literal[2]
    p: dict[str, CompactPageAnnotationType]


class TextSpanData(TypedDict):
    """
    Stores start and end indices of a span
    """

    start: int
    end: int
    text: str


class TextSpan(TextSpanData):
    """
    Stores start and end indices of a span
    """

    id: str


class PageAwareTextSpan(TypedDict):
    """
    Given an arbitrary start and end index in a doc, want to be able to split it
    across pages, and we'll need page index information in additional to just
    start and end indices.
    """

    original_span_id: NotRequired[str | None]
    page: int
    start: int
    end: int
    text: str


class OpenContractsAnnotationPythonType(TypedDict):
    """
    Data type for individual Open Contract annotation data type converted
    into JSON. Note the models have a number of additional fields that are not
    relevant for import/export purposes.

    The content_modalities field indicates what types of content are referenced
    by this annotation's tokens. Possible values: "TEXT", "IMAGE".
    """

    id: Optional[Union[str, int]]
    annotationLabel: str
    rawText: str
    page: int
    annotation_json: Union[
        dict[Union[int, str], OpenContractsSinglePageAnnotationType],
        CompactAnnotationJsonType,
        TextSpanData,
    ]
    parent_id: Optional[Union[str, int]]
    annotation_type: Optional[str]
    structural: bool
    content_modalities: NotRequired[list[str]]  # ["TEXT"], ["IMAGE"], or ["TEXT", "IMAGE"]
    long_description: NotRequired[Optional[str]]
    # Target URL for OC_URL clickable hyperlink annotations. Persisted on
    # round-trip so a corpus full of link annotations doesn't silently lose
    # all its targets through fork / V2-export / V2-import.
    link_url: NotRequired[Optional[str]]
    # Free-form structured sidecar persisted to ``Annotation.data``. Carries
    # label-specific state that lives nowhere else in the annotation shape —
    # most notably the geocoded ``{canonical_name, lat, lng, admin_codes,
    # geocoded}`` payload that OC_COUNTRY / OC_STATE / OC_CITY spans write so
    # the map UI can aggregate pins without re-running the geocoder. Optional;
    # absent / null leaves the column NULL.
    data: NotRequired[Optional[dict[str, Any]]]


class OpenContractsRelationshipPythonType(TypedDict):
    """
    Data type for individual Open Contract relationship data type converted
    into JSON for import/export.

    Note that typically any 'old' ID is not the actual DB ID, so you'll need a map
    from these old ids to the new database IDs for any related objects (i.e. Annotations).
    """

    id: Optional[Union[str, int]]
    relationshipLabel: str
    source_annotation_ids: list[Union[str, int]]
    target_annotation_ids: list[Union[str, int]]
    structural: bool


class SpanAnnotation(TypedDict):
    span: TextSpan
    annotation_label: str


class AnnotationGroup(TypedDict):
    labelled_spans: list[SpanAnnotation]
    doc_labels: list[str]


class AnnotatedDocumentData(AnnotationGroup):
    doc_id: int
