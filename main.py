from fastapi import FastAPI, Depends
from typing import Annotated

from exceptions.handlers import registerExceptionHandlers
from middleware.validation import validation_middleware
from middleware.auth import require_user, require_admin, get_statistics
from models.travel_request import TravelRequest
from models.travel_response import TravelResponse
from service.travel_info_service import travel_full_info, travel_info

app = FastAPI()
app.middleware("http")(validation_middleware)
registerExceptionHandlers(app)


@app.get("/travel/info", response_model=TravelResponse)
async def travelInfoGetHandler(
    countryFrom: str, 
    countryTo: str,
    user: Annotated[dict, Depends(require_user)]
):
    """Get travel info - requires 'user' role."""
    return travel_full_info(countryFrom, countryTo)


@app.post("/travel/info", response_model=TravelResponse)
async def travelInfoPostHandler(
    travelRequest: TravelRequest,
    user: Annotated[dict, Depends(require_user)]
):
    """Post travel info - requires 'user' role."""
    return travel_info(travelRequest)


@app.get("/users/statistics")
async def getUserStatistics(
    user: Annotated[dict, Depends(require_admin)]
) -> dict[str, int]:
    """
    Get request statistics for all users.
    Returns a dictionary with username as key and request count as value.
    Requires 'admin' role.
    """
    return get_statistics()
