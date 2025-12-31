from fastapi import FastAPI
from database.firestore import database

app = FastAPI()

@app.get("/")
def root():
    for document in database.collection("users").stream():
        print(document.to_dict())
    return {"message": "Hello World"}