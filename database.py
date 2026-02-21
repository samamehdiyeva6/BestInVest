# Static data for startups
startups = [
    {
        "id": "1",
        "name": "TechNova",
        "category": "Technology",
        "pitch": "Innovating the future of AI.",
        "status": "APPROVED",
        "upvotes": 120,
        "hasPatent": True,
        "patentNumber": "US1234567",
    },
    {
        "id": "2",
        "name": "GreenGrow",
        "category": "Agriculture",
        "pitch": "Sustainable farming solutions.",
        "status": "APPROVED",
        "upvotes": 95,
        "hasPatent": False,
        "patentNumber": None,
    },
    {
        "id": "3",
        "name": "Healthify",
        "category": "Healthcare",
        "pitch": "Revolutionizing telemedicine.",
        "status": "PENDING",
        "upvotes": 150,
        "hasPatent": True,
        "patentNumber": "US7654321",
    },
]

# Static data for users
users = [
    {
        "id": "1",
        "email": "admin@example.com",
        "role": "ADMIN",
    },
    {
        "id": "2",
        "email": "user@example.com",
        "role": "USER",
    },
]

def get_all_startups():
    # Return all approved startups
    return [startup for startup in startups if startup["status"] == "APPROVED"]

def create_startup(data):
    # Add a new startup to the static list
    new_startup = {**data, "id": str(len(startups) + 1)}
    startups.append(new_startup)
    return new_startup

def get_startup_by_id(s_id):
    # Get a startup by its ID
    for startup in startups:
        if startup["id"] == s_id:
            return startup
    return None

def get_pending_startups():
    # Return all pending startups
    return [startup for startup in startups if startup["status"] == "PENDING"]

def update_startup_status(startup_id: str, new_status: str):
    # Update the status of a startup
    for startup in startups:
        if startup["id"] == startup_id:
            startup["status"] = new_status
            return startup
    return None

def get_user_by_email(email: str):
    # Get a user by their email
    for user in users:
        if user["email"] == email:
            return user
    return None