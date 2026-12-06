from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import numpy as np

from torus_knot_flow import integrate_torus_knot, A0
from lorenz_knot import get_knot_trajectory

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

class LorenzRequest(BaseModel):
    number_of_returns: int = Field(gt=0)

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
def get_lorenz_trajectory(request: LorenzRequest):

    trajectory, crossing_states = (
        get_knot_trajectory(request.number_of_returns)
    )
    orbit = np.concatenate(trajectory, axis=1)
    return {
        "number_of_returns": request.number_of_returns,
        "trajectory": orbit.T.tolist(),
    }