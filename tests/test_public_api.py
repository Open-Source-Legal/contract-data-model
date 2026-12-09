"""The package exports every type from one place."""

import enum
import importlib
import pkgutil
from importlib.metadata import version

from typing_extensions import is_typeddict

import contract_data_model
from contract_data_model import ContentModality, LabelType
from contract_data_model.schema import exported_types

TOOLING_MODULES = {"schema", "validation", "compat"}


def _declared_types() -> dict[str, type]:
    """Each TypedDict and enum declared in a type module, by name."""
    declared: dict[str, type] = {}
    for module_info in pkgutil.iter_modules(contract_data_model.__path__):
        if module_info.name in TOOLING_MODULES:
            continue
        module = importlib.import_module(f"contract_data_model.{module_info.name}")
        for name, value in vars(module).items():
            if getattr(value, "__module__", None) != module.__name__:
                continue
            if is_typeddict(value) or (isinstance(value, type) and issubclass(value, enum.Enum)):
                assert name not in declared, f"{name} is declared in two modules"
                declared[name] = value
    return declared


def test_every_declared_type_is_exported_from_the_package() -> None:
    declared = _declared_types()

    assert exported_types() == declared
    assert len(declared) == 57


def test_all_is_sorted_and_has_no_duplicates() -> None:
    names = contract_data_model.__all__

    assert names == sorted(names)
    assert len(names) == len(set(names))


def test_version_is_the_installed_distribution_version() -> None:
    assert contract_data_model.__version__ == version("contract-data-model")


def test_label_type_members_equal_their_wire_values() -> None:
    assert LabelType.TOKEN_LABEL == "TOKEN_LABEL"
    assert [member.value for member in LabelType] == [
        "DOC_TYPE_LABEL",
        "TOKEN_LABEL",
        "RELATIONSHIP_LABEL",
        "SPAN_LABEL",
    ]


def test_content_modality_round_trips_through_strings() -> None:
    modalities = ContentModality.from_strings(["text", "IMAGE"])

    assert modalities == {ContentModality.TEXT, ContentModality.IMAGE}
    assert sorted(ContentModality.to_strings(modalities)) == ["IMAGE", "TEXT"]
    assert ("TEXT", "TEXT") in ContentModality.choices()


def test_content_modality_rejects_an_unknown_string_and_keeps_the_cause() -> None:
    try:
        ContentModality.from_string("smell")
    except ValueError as error:
        assert "Unknown modality: smell" in str(error)
        assert "TEXT" in str(error)
        assert isinstance(error.__cause__, ValueError)
    else:
        raise AssertionError("an unknown modality was accepted")
