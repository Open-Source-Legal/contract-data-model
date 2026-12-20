"""Annotation labels and label sets."""

from typing import Optional

from typing_extensions import TypedDict

from contract_data_model.enums import LabelType


class AnnotationLabelPythonType(TypedDict):
    id: str
    color: str
    description: str
    icon: str
    text: str
    label_type: LabelType


class LabelLookupPythonType(TypedDict):
    """Label definitions indexed by the producer's lookup key.

    Corpus exports key both maps by stringified label ID. A document's
    doc_labels list still contains label text.
    """

    text_labels: dict[str, AnnotationLabelPythonType]
    doc_labels: dict[str, AnnotationLabelPythonType]


class OpenContractsLabelSetType(TypedDict):
    id: int | str
    title: str
    description: str
    icon_data: Optional[str]
    # An export writes "" when the label set has no icon. An analyzer's
    # suggested label set carries null here beside null ``icon_data``.
    icon_name: Optional[str]
    creator: str
