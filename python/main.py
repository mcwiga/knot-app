from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import pyknotid
import snappy

import numpy as np

from torus_knot_flow import integrate_torus_knot, A0
from lorenz_knot import get_knot_trajectory, get_lorenz_knot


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

class KnotDiagRequest(BaseModel):
    name: str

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

    trajectory, crossing_states, snappy_info = (
        get_lorenz_knot(request.number_of_returns)
    )
    orbit = np.concatenate(trajectory, axis=1)
    return {
        "number_of_returns": request.number_of_returns,
        "trajectory": orbit.T.tolist(),
        "snappy_info": snappy_info
    }

@app.post("/api/get-knot-diagram")
def get_knot_diagram(request: KnotDiagRequest):
    try:
        file = "C:/Users/ucahmcg/Documents/ComputingCourse/KnotProject/TorusKnots/python/diagrams_knotinfo_snappy_svg/diagrams_knotinfo_snappy_svg/{}.svg".format(request.name)
        print("Attempting to retrieve knot diagram for:", file)
        return FileResponse(file, media_type="image/svg+xml")
    except:
        raise HTTPException(
            status_code=404,
            detail="Knot image not found"
        )