from fastapi import HTTPException
from api_services.exchange_rate_api import getExchangeRate
from api_services.weather_api import getWeather
from models.travel_request import TravelRequest
from models.travel_response import TravelResponse
from open_ai.chat_request import chatRequest
from open_ai.system_rules import RULES
from logger import logger
from utils.functions import extractJSON


def travel_full_info(countryFrom: str, countryTo: str) -> TravelResponse:
    """Get full travel information for country to country request."""
    respDict = openAiAccess(countryFrom, countryTo, is_city=False)
    request = TravelRequest(
        countryFrom=countryFrom,
        countryTo=countryTo,
        iscapital=True,
        iscurrency=True,
        isweather=True
    )
    return getResponse(request, respDict)


def openAiAccess(countryFrom: str, destination: str, is_city: bool = False) -> dict:
    """Access OpenAI to get travel information."""
    rule, required_fields = (RULES["city"], ["country_from", "country_to", "city_to"]) if is_city \
                            else (RULES["full"], ["country_from", "country_to"])
    
    messages = [
        {"role": "system", "content": rule},
        {"role": "user", "content": f"from {countryFrom} to {destination}"}
    ]
    resp = chatRequest(messages)
    logger.debug("response from open-ai is %s", resp)
    
    respDict = extractJSON(resp, required_fields)
    if not respDict:
        raise HTTPException(status_code=500, detail=f"Wrong response from OpenAI {resp}")
    
    logger.debug("response converted to dict is %s", respDict)
    return respDict


def getResponse(travelRequest: TravelRequest, respDict: dict) -> TravelResponse:
    """
    Build TravelResponse based on the request type.
    
    If cityTo is in request:
        - response contains both countryTo and cityTo
        - weather is for cityTo
        - currency is for countryTo
    
    If countryTo is in request:
        - response contains only countryTo
        - weather is for capitalTo
    """
    is_city_request = travelRequest.cityTo is not None
    
    if is_city_request:
        weather_location = respDict.get("city_to", travelRequest.cityTo)
        city_to = respDict.get("city_to", travelRequest.cityTo)
        capital_to = None
    else:
        weather_location = respDict["capital_to"]
        city_to = None
        capital_to = respDict["capital_to"] if travelRequest.iscapital else None
    
    return TravelResponse(
        countryFrom=respDict["country_from"],
        countryTo=respDict["country_to"],
        cityTo=city_to,
        capitalTo=capital_to,
        currencyCodeFrom=respDict["currency_code_from"] if travelRequest.iscurrency else None,
        currencyCodeTo=respDict["currency_code_to"] if travelRequest.iscurrency else None,
        currencyNameFrom=respDict["currency_name_from"] if travelRequest.iscurrency else None,
        currencyNameTo=respDict["currency_name_to"] if travelRequest.iscurrency else None,
        weatherTo=getWeather(weather_location) if travelRequest.isweather else None,
        exchangeRate=getExchangeRate(respDict["currency_code_from"],
                                     respDict["currency_code_to"]) if travelRequest.iscurrency else None
    )


def travel_info(travelRequest: TravelRequest) -> TravelResponse:
    """Process travel info request with either countryTo or cityTo."""
    is_city_request = travelRequest.cityTo is not None
    destination = travelRequest.cityTo if is_city_request else travelRequest.countryTo
    respDict = openAiAccess(travelRequest.countryFrom, destination, is_city=is_city_request)
    return getResponse(travelRequest, respDict)
