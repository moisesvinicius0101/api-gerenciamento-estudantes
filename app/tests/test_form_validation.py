import pytest
from pydantic import ValidationError

from schemas.student_schemas import StudentCreate, UpdateStudent


@pytest.mark.parametrize("name", ["Ana", "Ana Silva2", "Ana Silva!"])
def test_student_name_requires_two_alphabetic_names(name):
    with pytest.raises(ValidationError):
        StudentCreate(nome=name, idade=20, email="ana@example.com")


def test_student_name_accepts_accents_and_common_name_punctuation():
    student = StudentCreate(
        nome="  Ana-Maria  D'Ávila  ",
        idade=20,
        email="ana@example.com",
    )

    assert student.nome == "Ana-Maria D'Ávila"


def test_student_email_rejects_disposable_provider():
    with pytest.raises(ValidationError):
        StudentCreate(nome="Ana Silva", idade=20, email="ana@mailinator.com")


def test_student_update_rejects_disposable_email():
    with pytest.raises(ValidationError):
        UpdateStudent(email="ana@sub.yopmail.com")
