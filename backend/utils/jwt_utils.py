import jwt
import os
import time
from typing import Annotated
from fastapi import Depends, HTTPException
from utils.jwt_bearer import JWTBearer

from models.user_models import User

def decode_user(user_type):
    def decode_user_inner(token: Annotated[str, Depends(JWTBearer())]):
        decoded_token = JWTBearer.decode_token(token)

        if decoded_token is None:
            raise HTTPException(status_code=403, detail="No user is logged in")

        user = User.model_validate(decoded_token["user"])
        if user is None:
            return None

        if isinstance(user_type, list):
            if user.user_type in list(map(lambda x: x.class_user_type(), user_type)):
                return user
            else:
                raise HTTPException(status_code=403, detail="User is not authorized")
        else:
            if user_type.class_user_type() != user.user_type:
                raise HTTPException(status_code=403, detail="User is not authorized")

            return user_type.model_validate(decoded_token["user"])

    return decode_user_inner

def encode_user(user: dict):
    payload = {
        "user": user,
        "expires": time.time() + 86400  # 24 hours (was 600 = 10 minutes)
    }

    token = jwt.encode(payload, os.environ["JWT_SECRET"], algorithm=os.environ["JWT_ALGORITHM"])

    return {
        "access_token": token
    }