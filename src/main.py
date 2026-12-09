from fastapi import FastAPI

app = FastAPI(
    title="Payments Ledger API",
    description="API for managing payments ledger",
)


@app.get("/")
def hello_world():
    return {"message": "Hello from payments-ledger-api!"}
