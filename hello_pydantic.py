from pydantic import BaseModel, Field, field_validator


class Greeting(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    message: str = Field(default="Hello, World!")

    @field_validator("name")
    @classmethod
    def capitalize_name(cls, v: str) -> str:
        return v.strip().title()


def main() -> None:
    greeting = Greeting(name="world")
    print(f"{greeting.message} My name is {greeting.name}!")

    greeting_ru = Greeting(name="мир", message="Привет, Мир!")
    print(f"{greeting_ru.message} Меня зовут {greeting_ru.name}!")

    print("\nModel dump (JSON):")
    print(greeting.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
