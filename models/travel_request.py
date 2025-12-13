from pydantic import BaseModel, model_validator
from typing import Optional

class TravelRequest(BaseModel):
    countryFrom: str
    countryTo: Optional[str] = None
    cityTo: Optional[str] = None
    iscapital: bool = True
    isweather: bool = True
    iscurrency: bool = True

    @model_validator(mode='after')
    def validate_destination(self):
        """Validate that exactly one of countryTo or cityTo is provided"""
        if self.countryTo and self.cityTo:
            raise ValueError("Only one of 'countryTo' or 'cityTo' should be provided, not both")
        if not self.countryTo and not self.cityTo:
            raise ValueError("Either 'countryTo' or 'cityTo' must be provided")
        return self
