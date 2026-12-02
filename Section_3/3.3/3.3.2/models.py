import re
from pydantic import BaseModel, Field, field_validator


LANGUAGE_RANGE_PATTERN = re.compile(r"^(\*|[A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})*)$")
Q_VALUE_PATTERN = re.compile(r"^(?:0(?:\.\d{0,3})?|1(?:\.0{0,3})?)$")



class CommonHeaders(BaseModel):
    user_agent: str = Field(alias="User-Agent", min_length=1)
    accept_language: str = Field(alias="Accept-Language", min_length=1)

    @field_validator("accept_language")
    @classmethod
#можно исплозовать @staticmethod, тогда никакой cls не понадобиться

    def validate_accept_language(cls, v: str) -> str:
        for part in v.split(","):
            part = part.strip()
            if not part:
                raise ValueError("Неверный формат Accept-Language")
            language, separator, params = part.partition(";")
            language = language.strip()
            if not LANGUAGE_RANGE_PATTERN.fullmatch(language):
                raise ValueError("Неверный формат Accept-Language")
            if separator:
                name, _, value = params.partition("=")
                if name.strip().lower() != "q":
                    raise ValueError("Неверный формат Accept-Language")
                value = value.strip()
                if not Q_VALUE_PATTERN.fullmatch(value):
                    raise ValueError("q-значение должно быть числом от 0 до 1")
        return v
