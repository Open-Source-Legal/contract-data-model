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
    """
    We need to inject these objs into our pipeline so tha tasks can
    look up text or doc label pks by their *name* without needing to
    hit the database across some unknown number N tasks later in the
    pipeline. We preload the lookups as this lets us look them up only
    once with only a very small memory cost.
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
