from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
import database, ai_engine, logger, auth
import strawberry
from strawberry.fastapi import GraphQLRouter

app = FastAPI()
security = HTTPBearer()

# Next.js üçün icazə (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # MVP üçün hamıya icazə veririk
    allow_methods=["*"],
    allow_headers=["*"],
)

# GraphQL Types
@strawberry.type
class Startup:
    id: str
    name: str
    description: str
    owner_id: str
    status: str

@strawberry.type
class Query:
    @strawberry.field
    def startups(self) -> list[Startup]:
        result = database.get_all_startups()
        return [Startup(**item) for item in result.data]

    @strawberry.field
    def startup(self, id: str) -> Startup:
        result = database.get_startup_by_id(id)
        return Startup(**result.data)

@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_startup(self, name: str, description: str, owner_id: str) -> Startup:
        data = {"name": name, "description": description, "owner_id": owner_id, "status": "PENDING"}
        res = database.create_startup(data)
        logger.log_event(owner_id, "New Startup Submitted")
        return Startup(**res.data[0])

    @strawberry.mutation
    def analyze_startup(self, startup_id: str) -> str:
        startup = database.get_startup_by_id(startup_id).data
        result = ai_engine.analyze_startup_pitch(startup['description'])
        return result

# GraphQL Schema
schema = strawberry.Schema(query=Query, mutation=Mutation)
graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")

# REST Endpoints (kept for compatibility)
@app.get("/startups")
def list_startups():
    return database.get_all_startups()

@app.post("/startups")
def create_startup(data: dict):
    # 1. Dublikat yoxla (AI)
    # 2. Bazaya yaz
    res = database.create_startup(data)
    logger.log_event(data.get('owner_id'), "New Startup Submitted")
    return {"status": "success", "data": res.data}

@app.get("/startups/{startup_id}")
def get_startup(startup_id: str):
    return database.get_startup_by_id(startup_id)

@app.post("/startups/{startup_id}/analyze")
def analyze_startup(startup_id: str):
    startup = database.get_startup_by_id(startup_id).data
    result = ai_engine.analyze_startup_pitch(startup["description"])
    return {"analysis": result}


class LoginRequest(BaseModel):
    email: str
    password: str


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    token = credentials.credentials
    payload = auth.decode_access_token(token)
    return payload


@app.post("/api/login")
def login(request: LoginRequest):
    result = database.get_user_by_email(request.email)
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email və ya şifrə yanlışdır",
        )

    user = result.data
    stored_password = user.get("password_hash")
    if not stored_password or stored_password != request.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email və ya şifrə yanlışdır",
        )

    role_raw = user.get("role") or "USER"
    role = str(role_raw).strip().upper() if role_raw else "USER"
    token = auth.create_access_token(
        {"user_id": user.get("id"), "email": user.get("email"), "role": role}
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": role,
    }


@app.get("/api/me")
def get_current_user_info(current_user=Depends(get_current_user)):
    return {
        "email": current_user.get("email"),
        "user_id": current_user.get("user_id"),
        "role": current_user.get("role"),
    }


@app.get("/api/admin/pending-startups")
def get_pending_startups_admin(current_user=Depends(get_current_user)):
    if current_user.get("role") != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="İcazə yoxdur",
        )
    return database.get_pending_startups()


class StatusUpdateBody(BaseModel):
    status: str  # "APPROVED" | "REJECTED"


@app.post("/api/admin/startups/{startup_id}/status")
def admin_update_startup_status(
    startup_id: str,
    body: StatusUpdateBody,
    current_user=Depends(get_current_user),
):
    if current_user.get("role") != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="İcazə yoxdur",
        )
    if body.status not in ("APPROVED", "REJECTED"):
        raise HTTPException(status_code=400, detail="status must be APPROVED or REJECTED")
    return database.update_startup_status(startup_id, body.status)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
