export interface TrajectoryResponse {
  p: number;
  q: number;
  trajectory: number[][];
  torus: {
    major_radius: number;
    minor_radius: number;
  };
  closure_error: number;
}

export interface LorenzTrajectoryResponse {
  number_of_returns: number;
  trajectory: number[][];
  crossing_states: number[][];
}

export interface KnotNumbers {
  p: number;
  q: number;
}