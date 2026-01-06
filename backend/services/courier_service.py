from typing import List

from models.user_models import UserType
from utils.firestore import database
from models.courier_models import Courier, CourierStatus

def get_available_couriers() -> List[Courier]:
    return list(map(lambda courier: Courier.from_document(courier),
                    database.collection("users").where("user_type", "==", UserType.COURIER).where("status", "==", CourierStatus.AVAILABLE).get()))