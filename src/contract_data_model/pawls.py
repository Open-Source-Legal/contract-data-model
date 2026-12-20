"""The PAWLS token layer: a document's pages and the tokens placed on them."""

from typing import Literal

from typing_extensions import NotRequired, TypedDict


class PawlsPageBoundaryPythonType(TypedDict):
    """
    This is what a PAWLS Page Boundary obj looks like
    """

    width: float
    height: float
    index: int


class PawlsTokenPythonType(TypedDict):
    """
    Unified token type for PAWLs data. Represents either a text token or an
    image token within a PDF page.

    Text tokens have:
    - x, y, width, height: Position and dimensions in PDF points
    - text: The text content

    Image tokens have:
    - x, y, width, height: Position and dimensions in PDF points
    - text: Empty string for images
    - is_image: True to indicate this is an image token
    - image_path: Storage path reference to the image file
    - format: Image format ("jpeg" or "png")
    - content_hash: SHA-256 hash for deduplication
    - original_width, original_height: Original pixel dimensions
    - image_type: "embedded" (extracted from PDF) or "cropped" (region crop)

    This unified approach allows images to be referenced using the same
    TokenIdPythonType as text tokens, simplifying annotation handling.
    """

    # Position and dimensions (in PDF points)
    x: float
    y: float
    width: float
    height: float
    text: str

    # Image-specific fields (only present when is_image=True)
    is_image: NotRequired[bool]  # True for image tokens
    image_path: NotRequired[str]  # Storage path to image file
    base64_data: NotRequired[str]  # Base64-encoded image data (fallback if storage fails)
    format: NotRequired[str]  # Image format: "jpeg" or "png"
    content_hash: NotRequired[str]  # SHA-256 hash for deduplication
    original_width: NotRequired[int]  # Original image width in pixels
    original_height: NotRequired[int]  # Original image height in pixels
    image_type: NotRequired[str]  # "embedded" or "cropped"

    # Character offsets of a text token into the document's ``content``.
    # Written by parsers that track them (Doc Chipper's ``token_offsets``
    # option); readers that do not need them ignore them.
    char_start: NotRequired[int]
    char_end: NotRequired[int]


class PawlsPagePythonType(TypedDict):
    """
    Pawls files are comprised of lists of jsons that correspond to the
    necessary tokens and page information for a given page. This describes
    the data shape for each of those page objs.

    The tokens array contains both text tokens and image tokens. Image tokens
    are identified by having is_image=True and can be referenced using the
    same TokenIdPythonType as text tokens.
    """

    page: PawlsPageBoundaryPythonType
    tokens: list[PawlsTokenPythonType]


class CompactPawlsImageType(TypedDict, total=False):
    """Image metadata in the sixth slot of a compact PAWLS token."""

    p: str  # image_path
    b64: str  # base64_data
    f: str  # format
    ch: str  # content_hash
    ow: int  # original_width
    oh: int  # original_height
    it: str  # image_type


class CompactPawlsPageType(TypedDict):
    """Page size and tokens [x, y, width, height, text, optional image metadata].

    If present, o holds one character start per token, null where unknown.
    """

    w: float
    h: float
    t: list[
        tuple[float, float, float, float, str]
        | tuple[float, float, float, float, Literal[""], CompactPawlsImageType]
    ]
    o: NotRequired[list[int | None]]


class CompactPawlsType(TypedDict):
    """Compact PAWLS v2. A page's position in p is its zero-based page index."""

    v: Literal[2]
    p: list[CompactPawlsPageType]
