from typing import List

from models.optimizer_models import Route
from models.user_models import UserType
from utils.firestore import database
from models.courier_models import Courier, CourierStatus

def get_available_couriers() -> List[Courier]:
    return list(map(lambda courier: Courier.from_document(courier),
                    database.collection("users").where("user_type", "==", UserType.COURIER).where("status", "==", CourierStatus.AVAILABLE).get()))

def get_courier_route(courier_id: str) -> Route:
    document = database.collection("routes").where("courier_id", "==", courier_id).limit(1).get()

    if len(document) == 0:
        raise Exception("No route found for this courier")

    return Route.from_document(document[0])