from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from torus_knot_flow import integrate_torus_knot, A0

app = FastAPI(title="Torus Knot Dynamics API")

# Allow requests from our local Three.js frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this when deploying.
    allow_methods=["*"],
    allow_headers=["*"],
)


class KnotRequest(BaseModel):
    p: int = Field(gt=0)
    q: int = Field(gt=0)


@app.get("/")
def home():
    return {"message": "Torus Knot Dynamics API is running"}


@app.post("/api/trajectory")
def get_trajectory(request: KnotRequest):

    p, q, initial_state, times, trajectory = (
        integrate_torus_knot(request.p, request.q)
    )

    return {
        "p": p,
        "q": q,
        "initial_condition": initial_state.tolist(),
        "times": times.tolist(),
        "trajectory": trajectory.tolist(),
        "torus": {
            "major_radius": A0,
            "minor_radius": 2 * p / (5 * q)
        }
    }

@app.post("/api/lorenz")
def get_lorenz_trajectory(request: KnotRequest):

    p, q, initial_state, times, trajectory = (
        integrate_torus_knot(request.p, request.q)
    )

    return {
        "p": p,
        "q": q,
        "initial_condition": initial_state.tolist(),
        "times": times.tolist(),
        "trajectory": trajectory.tolist(),
        "torus": {
            "major_radius": A0,
            "minor_radius": 2 * p / (5 * q)
        }
    }